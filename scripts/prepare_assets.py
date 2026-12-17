"""Rebuild SMR web assets from the paper checkout. Requires PyMuPDF, FFmpeg and ffprobe."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "docs/static"
FIGURES = {
    "teaser": 1800, "pipeline": 2400, "figure3-robot-aware-semantics": 2400,
    "scaling": 1440, "controller-training-curves": 1440,
    "figure6-sequences": 2200,
}


def render_figures(paper):
    for name, width in FIGURES.items():
        with pymupdf.open(paper / "images" / (name + ".pdf")) as doc:
            page = doc[0]
            scale = width / page.rect.width
            pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale))
            pix.save(STATIC / "images" / (name + ".jpg"), jpg_quality=94)


def probe(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
        "stream=width,height,avg_frame_rate,nb_frames,duration", "-of", "json", str(path)
    ])
    return json.loads(result)["streams"][0]


# Poster timestamps in seconds, relative to each selected excerpt.
COMPARISONS = {"crawl": 2.0, "high-reach": 1.6, "squat-turn": 2.1, "floor-sit": 3.56}
# Average bitrates in kb/s for two-pass encoding of the hardware recordings.
HARDWARE_RATES = {"pillow": 650, "bag": 620, "washer": 520, "arms-smr": 650, "kneeling-smr": 605}
CHALLENGES = {"lafan-getup", "spin-kick", "tiger-roll", "webster-flip"}
DECK_CLIPS = set(HARDWARE_RATES) | CHALLENGES


def encode(src, source, slug):
    dest = STATIC / "videos" / (slug + ".mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)
    info = probe(src)
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    if slug in HARDWARE_RATES:
        size = "960:540"
    elif slug in COMPARISONS:
        size = "1280:-2"
    else:
        size = "880:528"
    args = ffmpeg + [
        "-threads", "2", "-i", str(src), "-map", "0:v:0", "-an",
        "-vf", f"scale={size}:flags=lanczos", "-c:v", "libx264", "-threads", "4",
        "-preset", "slow", "-pix_fmt", "yuv420p", "-fps_mode", "passthrough"
    ]
    output = ["-movflags", "+faststart", str(dest)]
    if slug in HARDWARE_RATES:
        rate = HARDWARE_RATES[slug]
        with tempfile.TemporaryDirectory() as tmp:
            args += ["-b:v", f"{rate}k", "-maxrate", f"{round(rate * 1.35)}k",
                     "-bufsize", f"{rate * 2}k", "-passlogfile", str(Path(tmp) / slug)]
            subprocess.run(args + ["-pass", "1", "-f", "null", "-"], check=True)
            subprocess.run(args + ["-pass", "2"] + output, check=True)
    else:
        crf = "23" if slug in COMPARISONS else "22"
        subprocess.run(args + ["-crf", crf] + output, check=True)
    out = probe(dest)
    for key in ("avg_frame_rate", "nb_frames", "duration"):
        if info[key] != out[key]:
            raise ValueError(f"{slug}: {key} changed from {info[key]} to {out[key]}")
    poster_time = COMPARISONS.get(slug, float(out["duration"]) * 0.44)
    subprocess.run(ffmpeg + [
        "-ss", str(poster_time), "-i", str(dest), "-frames:v", "1", "-q:v", "3",
        "-update", "1", str(dest.with_suffix(".jpg"))
    ], check=True)
    print(slug, src.stat().st_size, dest.stat().st_size, flush=True)
    return dict(file=dest.name, source=source, sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                source_bytes=src.stat().st_size, web_bytes=dest.stat().st_size,
                source_video=info, web_video=out)


def comparisons(masters):
    if masters is None:
        folder = STATIC / "videos"
        existing = {item["file"]: item for item in json.loads((folder / "manifest.json").read_text())}
        for slug in COMPARISONS:
            item = existing[slug + ".mp4"]
            path = folder / item["file"]
            if path.stat().st_size != item["web_bytes"] or not path.with_suffix(".jpg").is_file():
                raise ValueError(f"Missing or changed comparison asset for {path}")
            yield item
        return
    for slug in COMPARISONS:
        src = masters / (slug + ".mp4")
        source = "comparisons/" + src.name
        yield encode(src, source, slug)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--paper-root", type=Path, required=True)
    parser.add_argument("--comparisons", type=Path, help="Directory of four synchronized video masters")
    args = parser.parse_args()
    paper = args.paper_root
    decks = list((paper / "ppts").glob("SMR*_supplementary_demo_v12.pptx"))
    if len(decks) != 1:
        parser.error("Expected one SMR v12 supplementary deck under ppts/")
    videos = []
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(decks[0]) as deck:
        for member in sorted(deck.namelist()):
            if member.startswith("ppt/media/smr-") and member.endswith(".mp4"):
                slug = Path(member).stem.removeprefix("smr-").replace("_", "-")
                if slug not in DECK_CLIPS:
                    continue
                videos.append(encode(Path(deck.extract(member, tmp)), member, slug))
    if {Path(item["file"]).stem for item in videos} != DECK_CLIPS:
        parser.error("Incomplete set of supplementary videos")
    videos.extend(comparisons(args.comparisons))
    (STATIC / "videos/manifest.json").write_text(json.dumps(videos, indent=2) + "\n")
    render_figures(paper)


if __name__ == "__main__":
    main()
