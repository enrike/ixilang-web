# ixi lang (Web)

**ixi lang** is a live coding environment by [ixi audio](https://www.ixi-audio.net), originally developed by Thor Magnusson in SuperCollider (2009–2011). Musical events are arranged in a spatial layout: the text is both the code and the score. Named agents play rhythms, melodies or recorded sounds, and transformations of their scores appear in the editor as they happen.

This is a new web version of ixi lang v3 (November 2011), written in HTML, CSS and JavaScript with Web Audio. It uses no frameworks, server-side code or external runtime dependencies. The original factory samples and keyboard mappings are retained.

**[Play ixi lang online](https://www.ixi-audio.net/ixilang/ixi-lang-web.html)** — experimental version 0.1.

## How it works

Start audio, then place the cursor on a line and press **Alt + Right** or **Ctrl/Cmd + Enter** to evaluate it. Spaces are part of the score.

```text
dr -> |o   x   o   x   |
mel -> wood[1   5   3   2   ]
con -> rotatingIron{0 2 8 4 1 0}
shake dr
mel >> delay >> reverbS
future 2b:4 >> shake mel
snapshot -> one
```

- **Rhythm:** letters in `|...|` trigger sounds; spaces are rests.
- **Melody:** numbers in `[...]` are scale degrees, played by a named instrument.
- **Musique concrète:** numbers in `{...}` control the amplitude of a recorded sound.
- **Transformations:** reshape scores live, change scales, group agents, pause and resume them, and schedule future actions. The text changes to reflect the score.
- **Project:** import samples or folders, remap keyboard characters and export/import self-contained JSON projects.
- **Rec:** record the stereo output to WAV.
- **Demo:** load the original demonstration session and evaluate it line by line. **Help** describes the language and shortcuts. Esc stops all agents.

## Download and run

The standalone build is a single HTML file with the 13 original samples and the ixi logo embedded. Download it, open it in a current desktop browser and start audio. No installation, SuperCollider or network connection is required. Chromium is the tested browser; Firefox, Safari and mobile compatibility need further testing. Web MIDI support depends on the browser and permissions.

The web version on the ixi website is distributed independently of this development repository.

## Building

Python 3 is the only build requirement.

```bash
python3 build.py
```

The standalone application is written to `dist/ixi-lang-web.html`.

To develop against the modular source:

```bash
python3 -m http.server 8000
```

Open http://localhost:8000. Serving the modular version over HTTP avoids browser restrictions on fetching local samples.

## Tests

The tests use Python Playwright and headless Chromium (development only):

```bash
python3 -m pip install -r tests/requirements.txt
python3 -m playwright install chromium
python3 build.py
python3 tests/browser_test.py
python3 tests/functional_test.py
```

Set `CHROMIUM_PATH` to use an installed Chromium executable. Tests cover factory samples, score syntax, agents, transformations, FFT modes, recording, project export/import, replay and offline operation.

## Building on GitHub

The **Actions** tab runs the Chromium tests and builds the standalone HTML on code pushes, pull requests and manual runs. The HTML, README and GPL license are available in the `ixi-lang-web` artifact of each successful run. Documentation-only changes do not trigger builds.

To publish a release, tag a tested commit:

```bash
git tag v0.1.0
git push origin v0.1.0
```

The workflow creates the release and attaches the single HTML file after the tests pass.

To host the development build on GitHub Pages, first select **Settings → Pages → Source → GitHub Actions**, then run the **Build and test** workflow manually with `deploy_pages` selected. This is separate from the official ixi audio website.

## Code structure

| File | Contents |
|------|----------|
| `index.html`, `css/main.css` | Editor, controls, agent panel and dialogs |
| `js/assets.js` | Factory keyboard mapping, sample paths and original demo |
| `js/parser.js` | Score grammar, postfixes, scale and tuning data, transformations |
| `js/engine.js` | Beat clock, lookahead scheduler, evaluation, agents, groups, snapshots and replay |
| `js/audio.js` | Web Audio instruments, sample playback, effects, MIDI and WAV recording |
| `js/spectral.js` | Native 2048-point FFT/IFFT and spectral transitions |
| `js/ui.js` | Reactive editor, projects, help, matrix and coder |
| `samples/` | 13 original factory recordings converted to PCM WAV |
| `images/` | Original ixi logo |
| `reference/` | Original demonstration score |
| `tests/` | Chromium smoke and functional tests |
| `build.py` | Dependency-free standalone HTML build |

## Differences from the original

This is an experimental port, not a fully verified reproduction of the SuperCollider engine. Native Web Audio approximations replace SC-specific synthesis and effects (including STK and MdaPiano). The spectral modes are based on FFT processing but are not identical UGen implementations. The matrix is a partial implementation. Arbitrary SuperCollider code, custom SC SynthDefs and legacy serialized .ils/.scr files are not supported. The original plain .scd demo is included.

The interface retains the dark-blue monospace editor and reactive text, adding browser controls, a small agent panel, JSON projects and WAV export. Timing and sound require further comparison against the original. MIDI has not been tested with hardware.

## License

Original ixi lang copyright (C) Thor Magnusson / ixi audio, 2009–2011. Web adaptation distributed under the GNU General Public License, version 3. See [COPYING](COPYING).

The original factory samples were included in the original distribution; their individual licensing has not been independently established. The original Mac application and SuperCollider binaries are not included here.
