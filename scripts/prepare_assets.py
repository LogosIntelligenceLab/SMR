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


def encode(src, source, slug):
    dest = STATIC / "videos" / (slug + ".mp4")
    info = probe(src)
    # Narrow line work in the reference panels needs less quantization.
    crf = "19" if info["height"] in (512, 960) else "24"
    ffmpeg = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    limits = []
    if info["height"] == 810:
        crf = "26"
        limits = ["-maxrate", "1150k", "-bufsize", "2300k"]
    subprocess.run(ffmpeg + [
        "-i", str(src), "-map", "0:v:0", "-an", "-vf",
        "scale=w='min(iw,1280)':h='min(ih,720)':force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-crf", crf, *limits,
        "-fps_mode", "passthrough", "-movflags", "+faststart", str(dest)
    ], check=True)
    out = probe(dest)
    for key in ("avg_frame_rate", "nb_frames", "duration"):
        if info[key] != out[key]:
            raise ValueError(f"{slug}: {key} changed from {info[key]} to {out[key]}")
    poster_time = float(out["duration"]) * 0.44
    subprocess.run(ffmpeg + [
        "-ss", str(poster_time), "-i", str(dest), "-frames:v", "1", "-q:v", "3",
        "-update", "1", str(dest.with_suffix(".jpg"))
    ], check=True)
    print(slug, src.stat().st_size, dest.stat().st_size, flush=True)
    return dict(file=dest.name, source=source, sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                source_bytes=src.stat().st_size, web_bytes=dest.stat().st_size,
                source_video=info, web_video=out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--paper-root", type=Path, required=True)
    paper = parser.parse_args().paper_root
    decks = list((paper / "ppts").glob("SMR*_supplementary_demo_v12.pptx"))
    if len(decks) != 1:
        parser.error("Expected one SMR v12 supplementary deck under ppts/")
    videos = []
    with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(decks[0]) as deck:
        for member in sorted(deck.namelist()):
            if member.startswith("ppt/media/smr-") and member.endswith(".mp4"):
                slug = Path(member).stem.removeprefix("smr-").replace("_", "-")
                if slug.endswith("-gmr"):
                    continue
                videos.append(encode(Path(deck.extract(member, tmp)), member, slug))
    (STATIC / "videos/manifest.json").write_text(json.dumps(videos, indent=2) + "\n")
    render_figures(paper)


if __name__ == "__main__":
    main()
