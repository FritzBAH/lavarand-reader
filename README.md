# LavaRand Reader

**Institute for Decorative Fluid Dynamics** · Technical note 001

[Interactive experiment](https://fritzbah.github.io/lavarand-reader/) · [Portrait film](https://fritzbah.github.io/lavarand-reader/vertical.mp4) · [Landscape film](https://fritzbah.github.io/lavarand-reader/film.mp4) · [Paper](docs/paper.pdf) · [Measurements](docs/scores.csv)

![Observed synthetic wall and projected wax masks after one second](docs/poster.jpg)

**Astro 6.3 predicted the wall with 99.97% accuracy.** The secret was moving the camera farther away. The AI, price and timer are fictional. The benchmark trick is reproducible. Run `python benchmark.py` to see what happens when 86,639 real pixel errors stay fixed and the empty background grows. Run `python astro.py` after the experiment to export the parody cuts with the same film prerequisites. The [original study film](https://fritzbah.github.io/lavarand-reader/study.mp4) is also available.

We gave an optical flow algorithm two pictures of 96 simulated lava lamps. At one second it beat holding the last frame still by 14.8 percentage points. By five seconds the frozen frame won by 7.3 points.

The institute is fictional. The scores are measured on one procedural clip. This independent parody of viral AI demonstrations predicts visible shapes only. No Cloudflare footage, affiliation, security claims, training data or cloud account are involved.

## Check the numbers without rendering

Use Python 3.13 with a fresh virtual environment. From the repository root run

```sh
python -m pip install -r requirements.txt
python verify.py
```

The verifier reads [two](docs/prior.png) [inputs](docs/freeze.png), locks five predictions, then opens the held-out PNGs. It compares 960 scores with the CSV using a 0.001 tolerance. CPU dispatch and OpenCV builds can change the last digits. The videos are compressed for viewing. The experiment uses lossless pixels.

| Seconds ahead | Motion IoU | Frozen IoU |
| ---: | ---: | ---: |
| 0.5 | 80.81% | 70.48% |
| 1 | 66.01% | 51.25% |
| 2 | 45.24% | 32.82% |
| 3 | 32.09% | 26.34% |
| 5 | 15.90% | 23.20% |

## Reproduce the whole run

Install FFmpeg with libx264 and put it on PATH. Allow about 1 GB for temporary frames. Run these commands from the repository root. The first command regenerates the published inputs, evaluation data and replay videos in docs/.

```sh
python experiment.py
python verify.py
python -m http.server 8000 --directory docs
```

Open http://localhost:8000. Static files are already compiled. After editing app.ts, use `npx --package typescript@7.1.2 tsc app.ts --target es2020 --outDir docs --strict --skipLibCheck` to rebuild the browser script.

To export the optional film, keep work/ after running the experiment, install Pillow 11.1.0, and run `python film.py` or `python portrait.py` for the original study edits (these overwrite the film destinations, so run `python astro.py` last). It uses Windows Georgia, Georgia Italic, Arial and Consolas. On other platforms set FONT_DIR to a directory with compatible TrueType files named georgia.ttf, georgiai.ttf, arial.ttf and consola.ttf. The soundtrack is synthesized locally.

## How the forecast works

- [wall.py](wall.py) generates 96 separately phased lamps at 12 fps using smooth moving fields, simulated reflections and glow. This is an animation model. It does not solve convection equations.
- [forecast.py](forecast.py) receives RGB frames at −0.5 s and 0 s. It estimates backward optical flow and translates each visible connected component at a constant velocity. It cannot see the scene parameters or future frames.
- [experiment.py](experiment.py) freezes predictions before rendering target frames. It scores intersection over union per lamp, averaging across lamps and recording all 61 time samples. A zero union for either approach excludes that lamp from both means.
- [verify.py](verify.py) repeats scoring from published images, without importing the generator. [The note](https://fritzbah.github.io/lavarand-reader/paper.html) details limitations and scientific references.

Lamp 014 had the lowest overlap at three seconds. It remains in the dataset pending a decision by Facilities.



## Second experiment · Astra 6.3

[Field note 02](https://fritzbah.github.io/lavarand-reader/trial/) uses a small local random forest. Astra 6.3 is the fictional lab codename for this test. Install scikit-learn 1.6.1 alongside the original requirements. Run `python trial.py` to fit the selector on 1,152 examples from a separate simulation seed and publish the resulting masks, lamp scores and summary to docs/trial. To remake the 4:5 video, run `python trial_film.py` after the original experiment and the selector. This requires the same fonts and film dependencies. The 99.97% metric counts matching padded background pixels. All three methods round to that number. See the field note for wax overlap and the original frame scores.
