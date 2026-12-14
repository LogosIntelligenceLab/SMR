# Maintaining the SMR page

Open `docs/index.html` in Chrome or run `python3 -m http.server 8765 --bind 127.0.0.1 --directory docs` from this checkout and visit [the local page](http://127.0.0.1:8765/). No build is required.

## Paper and results

The page follows [arXiv v3, 25 November 2026](https://arxiv.org/abs/2610.29169v3). The public links in the page and README point to the unversioned abstract. The legacy `docs/paper.pdf` path contains the public v3 PDF.

- Figures 1–3 and 6–8 come from the paper's `images/` directory. Figure 8 uses the source filename `figure6-sequences.pdf`.
- Tables 2 and 3 use Student-Final. The 4,658-motion reference test and 400-motion frozen MimicLite test have different metrics.
- The reference section uses videos for the motions in Figures 4 and 5. The paper uses the 50,000-step checkpoint for those figures. Figure 7 shows the first 3,000 iterations of separate controller runs. Figure 8 documents the hardware comparison. The teleoperation section shows the tasks from Figure S1 as videos.

## Assets and checks

Run `python3 scripts/prepare_assets.py --paper-root /path/to/paper` with PyMuPDF, FFmpeg and ffprobe to rebuild the figures, posters, videos and `docs/static/videos/manifest.json`. The script reads 13 clips from the v12 supplementary deck. The five SMR hardware videos populate the opening selector. The eight reference videos stay in the qualitative results section. The manifest records the original SHA-256 digests, byte counts and stream metadata. The public PDF is maintained separately.

Check `node --check docs/static/js/index.js` and `git diff --check`. Test both desktop and mobile widths. The first load should request only the featured MP4. Test all five teleoperation choices, playback of all 13 clips, the six figure dialogs, and the arXiv link. Compare the copied BibTeX with README verbatim.

## Repository metadata

- Description — [arXiv 2026] SMR: Learning Streaming Motion Retargeting from Human Motion Semantics
- Website — https://logosintelligencelab.github.io/SMR/
- Pages source — `main`, `/docs`
