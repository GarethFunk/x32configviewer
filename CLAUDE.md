# X32 Config Viewer

A single-page tool that opens a Behringer X32 scene file (`.scn`) and draws the desk's routing as an
interactive diagram: inputs, channels, buses, effects, main, matrices, physical outputs. Built for
volunteers at a church (Eden Baptist, Cambridge) to understand how the system hangs together.
Live at https://x32configviewer.com/ . Repository: https://github.com/GarethFunk/x32configviewer . Issues are logged on GitHub. Owner is a teacher and part-time live sound engineer, not a
professional developer: keep explanations plain and changes small and reviewable. UK English in UI text.

## Repository layout

```
index.html        the whole app: HTML, CSS and JS in one file
labels.json       optional shared descriptions of what is plugged in (see Labels)
scenes/*.scn      scene files; names are dates (2026-12-15.scn), newest sorts last alphabetically
scenes/scenes.json  list of scene file names (GitHub Pages cannot list folders)
serve.py          local test server that refuses folder listings, like GitHub Pages
.github/workflows/pages.yml   builds scenes.json on push. NOT currently used; scenes.json is
                  maintained by hand. The owner may adopt the workflow later.
```

Hosting is GitHub Pages (static). There is no server code and nothing is uploaded anywhere.
"Upload" in this project only ever means opening a file in the browser.

## Versioning

Semantic versions (major.minor.patch). The version lives in one place: `const VERSION` in the script,
which fills the About popup. When releasing: change `VERSION`, add an entry to `CHANGELOG.md`, commit, then
tag `vX.Y.Z` and make a GitHub release with the same number. Bug reports ask for the version, so keep the
three in step. Issue templates are in `.github/ISSUE_TEMPLATE/`.

## Hard constraints

- **One file, no dependencies.** No build step, no frameworks, no CDN links. `index.html` must keep
  working if someone is just sent the file. Use only relative URLs (`scenes/`, `labels.json`).
- **Graceful degradation.** If `scenes/` or `labels.json` are unreachable (opened as `file://`,
  or hosted without them) the scene menus grey out with an explanatory title and the built-in label
  defaults are used. Never throw or show errors for this.
- **Never put scene content into `innerHTML`.** Scene names, labels and file names are user data: use
  `textContent` / DOM APIs. `innerHTML` is only for static strings.
- Must work on phones (touch): anything that relies on hover (tooltips) needs a tap equivalent. The
  bottom details panel (`showDet`) is the tap equivalent of the chip and wire tooltips.
- Settings and labels persist in `localStorage` (keys `x32settings`, `x32labels3`), wrapped in try/catch.
  If the label format changes incompatibly, bump the key suffix so stale saved copies are ignored.

## How the code is organised (inside `index.html`)

Data flow: `.scn` text -> `parse()` -> `build()` -> model (`N` nodes, `E` edges) -> renderers.

- `parse(txt)` returns `{name, d}` where `d` maps each `/path` to the rest of its line.
- `build()` reads `D.d` and fills globals `N` (nodes by id) and `E` (edge list). It also reads the
  current threshold `TH` (hide sends below this dB) and the label table `LAB`.
- Renderers: `drawFlow()`/`lines()`/`trace()`/`clear()` (main diagram, three SVG layers: `#svg` lines under
  the cards, `#svg2` highlighted lines over inactive cards, `#svg3` dots and wire labels on top),
  `drawOut()`/`showTree()` (By output), `drawFx()` (Effects tab), `diff()`/`snap()`/`cmpRun()` (Compare),
  `showDet()` (bottom panel), search (`qsearch()`/`pick()`), library (`initLib()`/`initLabels()`).
- `snap(txt)` builds a model for any scene text and restores the live one afterwards; Compare uses it
  with `TH=-90` so even quiet sends are compared.

### Node ids and columns

| id | meaning | column |
|----|---------|--------|
| `d1`-`d8` | DCA groups (only if they have members) | 0 |
| `c1`-`c32` | input channels | 1 |
| `c33`-`c40` | aux inputs 1-8 | 1 |
| `r1`-`r8` | FX returns (FX 1-4, L/R) | 1 |
| `b1`-`b16` | mix buses | 2 |
| `f1`-`f8` | effect slots | 3 |
| `LR`, `M` | main stereo, mono/centre | 4 |
| `x1`-`x6` | matrices | 5 |
| `ox1`-`ox16` | X32 rear XLR outputs | 6 |
| `os1`-`os8` | S16 stage box outputs | 6 |
| `oa1`-`oa6` | X32 aux outputs | 6 |
| `P16` | Ultranet personal monitoring | 6 |

Node fields: `title`, `sub`, `tip`, `chips` (processing indicators), `link` (stereo partner),
`fxt`/`par` (effects). Edge fields: `a`, `b` (node ids), `l` (level in dB or null), `t` (tap point
label), `fd` (source fader in dB, for post-fader sends), `ctl` (DCA control link, drawn purple dotted),
`fx` (effects link, drawn teal), `hid` (relationship only: used for highlighting, never drawn).

## X32 scene file facts (worked out from real files; verify against new firmware)

- First line `#4.0# "Scene name" ...`; then one parameter per line: `/ch/01/mix ON  -0.5 ON +0 OFF -oo`.
  Tokens are whitespace separated, names are quoted. Levels are dB or `-oo` (minus infinity).
- `/ch/NN/mix`: on, fader, LR assign, pan, mono assign, mono level. Same layout for `/bus/NN/mix`,
  `/auxin`, `/fxrtn`, `/mtx`, `/main/st`, `/main/m` (fields beyond fader vary).
- Bus sends: `/ch/NN/mix/MM` (MM = bus 01-16): on, level, pan, tap. Even-numbered buses have only
  `on level`; the tap belongs to the odd partner of the pair. Bus-to-matrix sends: `/bus/NN/mix/MM`
  (MM = matrix 01-06). Main-to-matrix: `/main/st/mix/MM`, `/main/m/mix/MM`.
- **Send tap tokens:** `IN` input, `<-EQ` pre-EQ, `EQ->` post-EQ, `PRE` pre-fader, `POST` post-fader,
  `GRP` sub-group. Only `POST` sends are affected by the source fader.
- **Output source enum** (`/outputs/main/NN`, `/outputs/aux/NN`, `/outputs/p16/NN`): `0` off, `1`-`2` Main L/R,
  `3` Main M/C, `4`-`19` mix buses 1-16, `20`-`25` matrices 1-6, `26`-`57` direct outs of channels 1-32,
  `58`-`65` aux ins. The second token is the tap (same tokens as sends). (An early version of this tool
  had the bus numbering off by three; buses are 4-19, not 1-16.)
- **Physical routing:** `/config/routing/IN` gives eight-input blocks (`A1-8` = S16 via AES50 A, `AN17-24`
  = X32 rear inputs, `B...` AES50 B, `CARD...` USB card) feeding input slots 1-32. Channel `config`
  fourth field is the slot (1-32), 33-38 aux in, 39-40 USB. `/config/routing/OUT` blocks of four map X32 XLR
  outputs to `OUTa-b` signals; `/config/routing/AES50A` first block (`OUT1-8`) feeds S16 outputs 1-8.
  **The X32 XLR out N and S16 out N carry the same signal; they are not mutually exclusive.** Which are
  really in use is physical knowledge, held in the labels (`unused`), not in the scene.
- **Preamp gain** is in `/headamp/NNN` (`gain phantom`): index 000-031 local inputs, 032-079 AES50 A
  (S16), 080-127 AES50 B. `/ch/NN/preamp`: trim, invert, low-cut on (token 3), ...
- Processing blocks: `/ch/NN/gate`, `/dyn` (tokens, zero-based: `[0]` on, `[4]` threshold, `[5]` ratio), `/eq`, `/insert` (on, position, selection e.g. `FX8L`).
- **DCA membership:** `/ch/NN/grp` first token is `%` plus eight bits. **Order is reversed:** the first
  bit is DCA 8, the last is DCA 1. Buses and aux ins have `grp` too. `/dca/N` is `on fader` (`OFF` means muted).
- **Stereo links:** `/config/chlink` (16 pairs), `auxlink` (4), `fxlink` (4), `buslink` (8), `mtxlink` (3);
  each value `ON`/`OFF`, pair i covers items 2i-1 and 2i.
- **Effects:** `/fx/N` type code (`HALL`, `VRM`, `GEQ2`, `TEQ`, ...), `/fx/N/source` (`MIX13 MIX13` for a
  send effect fed by a bus, else insert), `/fx/N/par` all parameters on one line of raw numbers.
  Slots 1-4 may be send effects; 5-8 are insert-only. Returns are `/fxrtn/01`-`08` (FX1L, FX1R, ...).
  Parameter names are not in the file, so Compare reports raw parameter numbers.
- Scenes are often saved with faders pulled down. The diagram shows routing and patching, not what is
  audible. Dashed lines mean fader at minus infinity or below the threshold.
- Type-code names in `FXN` for the less common effects are from memory and unchecked; unknown codes fall back
  to the raw code, which is safe.

## Labels (what is physically plugged in)

Keys: `in:S16:4`, `in:X32:21`, `in:AUX:3`, `out:s16:8`, `out:xlr:15`, `out:aux:1`, `out:p16`.
Keys are case-insensitive on input and normalised by `normLab()`. The value `unused` marks an input or
output as unused (shown as such, and hidden by the Settings option "Hide unused cards").
Priority: saved in this browser > `labels.json` next to the page > defaults baked into `let LAB=` in the
script. The baked-in defaults are the church's real rig; keep them in step with `labels.json`.

## Testing

There are no automated tests yet. What has worked so far:

- `python3 serve.py` and open http://localhost:8000/ (checks the library menu the same way GitHub Pages will).
- Dry runs in Node: extract the `<script>` content, stub `$`/`document`/`localStorage`, `eval` it,
  then `D=parse(sceneText); build();` and inspect `N`/`E`, or `diff(snap(a),snap(b))` for Compare.
  A jsdom run (load the page, wait, inspect the DOM) caught problems the stubbed run could not.
- Scenes in `scenes/` are good test inputs: `2024-02-20.scn` is a very old scene, useful for checking
  that nothing assumes newer fields; `2026-12-15.scn` is the current default. A good first task is to turn the
  Node dry runs into a small script under `tests/`.

## Gotchas learned the hard way

- Dots and lines: any code that looks up cards must use `.n[data-id=...]`; SVG dots also carry `data-id` and
  were once picked up instead of cards.
- `lines()` redraws everything; `clear()` and `lines()` call each other with flags (`clear(true)` /
  `lines(true)`) to avoid loops. Hiding cards (`.gone`) requires a `lines(true)` redraw.
- CSS order matters for the line styles: `.ctl` and `.fx` rules must come after `path.hl`/`path.dim`.
- Rules for string escapes: the JS contains `\u00b7`, `\u2192` etc. inside strings; keep using escapes in
  new strings so the file stays plain ASCII-safe.
- The Compare tab ignores `hid` edges and reports FX links under "Effects".

## Ideas not yet built

- "Why is there no sound?" check for a selected output (muted channels or DCAs, faders at minus infinity,
  off sends, muted buses): all of it is in the scene file.
- Printable input list (channel, source, plugged in, gain, 48V).
- Mute groups shown like DCAs; channel colours and icons from the scene.
- Compare: mark changed cards on the diagram, "ignore fader moves" toggle, copy-as-text button.
- Real effect parameter names per effect type.
- Automatic `scenes.json` via the GitHub Actions workflow already in the repo.
