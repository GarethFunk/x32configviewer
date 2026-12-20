# Changelog

All notable changes to X32 Config Viewer. Versions follow major.minor.patch:
small fixes raise the last number, new features the middle one.

## 1.0.0 - 2026-12-20

First public release.

- Opens an X32 scene file and draws the routing from inputs to physical outputs.
- Cards for DCA groups, channels and FX returns, mix buses, effects, main, matrices and outputs, with
  stereo-linked pairs shown joined.
- Click or tap to highlight a path, with send levels, tap points and fader levels, and processing chips
  (gain, low cut, gate, compressor, EQ, inserts). A details panel explains the selected card.
- By output view, Effects view, Compare view (changes between two scenes), Labels editor.
- Search, Settings (remembered between visits) and Help.
- Optional scene library and shared `labels.json` when hosted with a `scenes/` folder; works as a single
  standalone file otherwise.
- About page with a link to report issues on GitHub.
