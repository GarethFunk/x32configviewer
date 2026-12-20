# X32 Config Viewer

Open a Behringer X32 scene file (`.scn`) and see how the desk is set up: where each input goes, through
which buses, effects and matrices, to the physical outputs. Made to help volunteers understand a church
sound system.

Live: https://x32configviewer.com/

## What it does

- Draws the whole signal flow, left to right: DCA groups, channels and FX returns, mix buses, effects,
  main, matrices and physical outputs.
- Click or tap any card to light up everything that feeds it and everything it feeds, with send levels,
  tap points (pre/post fader) and processing (gain, low cut, gate, compressor, EQ, inserts).
- **By output** view lists everything feeding one output. **Effects** lists the effect slots.
- **Compare** lists what changed between two scenes.
- **Labels** describe what is physically plugged in; shared labels can live in `labels.json`.
- Search, Settings, and a built-in Help legend.

Everything runs in the browser. Scene files are never uploaded anywhere.

## Using it

Open the site and use **Open .scn**, or drop a scene file onto the page. If the site has a `scenes/` folder
(see `scenes/scenes.json`), a **Scenes** menu lists them too.

## Running it yourself

It is a single static file with no dependencies. Put `index.html` (and optionally `labels.json` and a
`scenes/` folder with a `scenes/scenes.json` list) on any static host, such as GitHub Pages. To test locally:

```
python3 serve.py
```

then open http://localhost:8000/ .

## Reporting problems and ideas

Please open an issue: https://github.com/GarethFunk/x32configviewer/issues

Say what you did, what you expected and what happened. A scene file helps a lot, but issues are public and a
scene contains channel names, so check it first.

## Credits

Made by Gareth Funk and Claude (Anthropic). Not affiliated with Behringer or Music Tribe.
