# Maintaining the SMR page

Open `docs/index.html` in Chrome or run `python3 -m http.server 8765 --bind 127.0.0.1 --directory docs` from this checkout and visit [the local page](http://127.0.0.1:8765/). No build is required.

## Paper and results

The page follows [arXiv v3, 25 November 2026](https://arxiv.org/abs/2610.29169v3). The public links in the page and README point to the unversioned abstract. The legacy `docs/paper.pdf` path contains the public v3 PDF.

- Figures 1–3 and 6–8 come from the paper's `images/` directory. Figure 8 uses the source filename `figure6-sequences.pdf`.
- Tables 2 and 3 use Student-Final. The 4,658-motion reference test and 400-motion frozen MimicLite test have different metrics.
- The reference section shows the Figure 4 challenges and four separately selected comparison clips. These use the same 50,000-step SMR checkpoint as Figures 4 and 5. The comparisons show synchronized references before controller execution. Figure 7 shows the first 3,000 iterations of separate controller runs. Figure 8 documents the hardware comparison. The teleoperation section shows the tasks from Figure S1 as videos.

## Assets and checks

Run `python3 scripts/prepare_assets.py --paper-root /path/to/paper` with PyMuPDF, FFmpeg and ffprobe to rebuild the figures, posters, videos and `docs/static/videos/manifest.json`. The script reads five SMR hardware clips and four challenge clips from the v12 supplementary deck. It retains the four comparison clips already in the checkout. The opening selector uses only the hardware clips. The manifest records the original SHA-256 digests, byte counts and stream metadata. The public PDF is maintained separately.

To regenerate the four comparisons, add `--comparisons /path/to/masters`. Supply synchronized, unlabeled 50 fps MP4 files named `crawl.mp4`, `high-reach.mp4`, `squat-turn.mp4` and `floor-sit.mp4` with equal-width panels in SMPL-H, GMR, NMR, SMR order. The crawl uses 16∶9 panels and the others use square panels.

Check `node --check docs/static/js/index.js` and `git diff --check`. Test both desktop and mobile widths. At the top of the page, the first load should request only the featured MP4. Scroll through all 13 gallery clips and check that videos autoplay muted and loop while visible, pause out of view, and keep native controls. Test all five teleoperation choices, playback of all 13 clips, the six figure dialogs, and the arXiv link. Compare the copied BibTeX with README verbatim.

## Repository metadata

- Description — [arXiv 2026] SMR: Learning Streaming Motion Retargeting from Human Motion Semantics
- Website — https://logosintelligencelab.github.io/SMR/
- Pages source — `main`, `/docs`
