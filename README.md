English | [Polski](README.pl.md)

# dsp-labs

![A wheel in front of a camera with 10 pictures a second. It gets faster all the time, but in the film it slows down, turns backwards and stands still. Next to it the real and the seen speed, the samples and the spectrum](docs/assets/banner.webp)

[![CI](https://github.com/hapole0n/dsp-labs/actions/workflows/ci.yml/badge.svg)](https://github.com/hapole0n/dsp-labs/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-000080)](LICENSE)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-008080)

In spring 2024 I handed in seven lab reports on digital signal processing. Now 39 of their statements have an experiment each: 12 were right, 11 partly right, 16 wrong. Everything here is a simulation, nothing was measured on hardware.

| What my reports of 2024 said, translated | What the experiment shows |
|---|---|
| "As the frequencies grow, the spectrum begins to overlap itself" | Each run had only one tone. Above half of the sampling frequency it comes back as a slower one. In the film above 9 turns a second look like 1 turn backwards, 10 stand still, 11 look like 1. |
| "A longer window ... widens the main lobe" | It gets narrower: 0.0354 with 50 samples, 0.0177 with 100, 0.0089 with 200. The figures of the report show it too: 0.0352, 0.0176, 0.0088. |
| "The right filter picks out the components with the wanted frequencies" | The last three filters of the same report amplify, one of them 95 million times. The report has the figure and does not mention it. |

The film of the wheel has 10 pictures a second, so the film itself takes the samples. In each picture the wheel is where it really is. The hub cap is a cebularz, an onion flatbread from Lublin. Nothing on it repeats. With five equal spokes the wheel would look the same after a fifth of a turn, and the direction would be lost much earlier.

For your own numbers open [docs/index.html](docs/index.html) from a clone of the repository in a browser: two sliders, the wheel, the samples and the spectrum, without any installation.

## A longer window

![The window grows from 50 to 200 samples. Two tones that were one peak in the spectrum become two](docs/assets/window.webp)

Two tones lie close together. With 50 samples they make one peak in the spectrum, with 200 samples there are two, because the main lobe of the window has become four times narrower. (The film counts two when the dip between them is deeper than 30%.) The highest side lobe hardly changes, -13.25 dB with 50 samples and -13.26 dB with 200. To lower it one has to change the shape of the window: a Hann window has -31.5 dB, and its main lobe is about 1.6 times wider.

## A filter that amplifies 95 million times

![A tone of 1 V runs through the frequencies. Three meters show what comes out of the three filters: 317 V, 290 V and 94.75 million volts](docs/assets/filter.webp)

The last filters in my report of lab 8 come from the Parks-McClellan method, the first one is `firpm(200, [0 0.36 0.44 1], [0 1 1 0])` in MATLAB, meant as a bandpass. The first list has frequencies, where 1 is half of the sampling frequency, the second one the gains. The method reads them in pairs. So the call asks for a gain that rises from 0 to 1 between 0 and 900 Hz, and for one that falls from 1 to 0 between 1100 and 2500 Hz. About the part from 900 to 1100 Hz, the only part that the filter was meant to let through, it says nothing.

The method makes the largest error inside the two bands as small as possible. It reaches 0.0024. In the gap the gain goes up to 317, because nothing in the call forbids it. When the gap is from 900 to 1300 Hz, the gain goes up to 95 million.

This is the figure from the report of 2024. On the right is the gain, its axis ends at 100 million:

![MATLAB figure from the report of June 2024: impulse response in millions, gain up to 160 dB, gain up to 94 million](coursework/lab8/task10_036_052.png)

| Gap | Largest gain in the report | Here |
|---|---:|---:|
| 900 to 1100 Hz | 317 | 317.4 |
| 1100 to 1300 Hz | 290 | 290.4 |
| 900 to 1300 Hz | 94.5 million | 94.75 million |

The middle column is read from the figures, the right one is computed at the same 200 frequencies. The remedy is to describe every band and to leave only narrow gaps:

![Gain of the filter of 2024 and of the same order with all bands described](docs/assets/lab8.png)

With `[0 0.3 0.36 0.44 0.5 1]` and `[0 0 1 1 0 0]` the largest gain is 1.00 and the stop bands are at -101 dB.

## Lab by lab

[docs/claims.md](docs/claims.md) has all 39 statements with their numbers. `dsplab claims` prints them. The films of this page are in the [release](https://github.com/hapole0n/dsp-labs/releases/tag/v1.0.0) as mp4.

**Lab 3, basic signals.** The energy of the pulse was right, 10.67. Its power was not: the mean went from -15 to 15 s, while the pulse lasts from 10 to 22 s. Over 30 s that hold the whole pulse the power is 0.36 and not 0.14.

![A pulse from 10 to 22 s and the part from -15 to 15 s over which the report took the mean](docs/assets/lab3.png)

**Lab 4, autocorrelation and convolution.** The report calls a triangle typical for white noise. The triangle comes from the constant 10 under the noise. White noise gives a single spike.

![Autocorrelation of a constant, of white noise and of uniform noise with and without its mean](docs/assets/lab4.png)

The convolution of two rectangles was right: 21 and 369 samples give a trapezoid of 389. The film shows the task with 0.9^n and six ones.

![A window of six samples slides over a falling exponential, the sum of the products draws the result](docs/assets/convolution.webp)

**Lab 5, smoothing.** A polynomial of a higher degree and a larger smoothing factor were said to smooth better. They smooth less. Degrees 2 and 3 are the same filter.

![A Savitzky-Golay filter of degree 2 and 5 on a noisy pulse, and the share of the noise that stays](docs/assets/lab5.png)

**Lab 6, sampling.** The report says that a phase shift changes the amplitude in the spectrum. For 1 Hz it does not. It does for a tone at exactly the sampling frequency, and there four of the five figures were wrong too, because the phase was added only to the drawn curve. In another task a tone was added to its own alias. With a phase of 180 degrees between them two full tones leave only zeros in the samples.

![Amplitude against phase for one tone, and for a tone added to its alias](docs/assets/lab6.png)

**Lab 7, Fourier transform.** Leakage was explained with multiples of the sampling frequency. The tones of 0.2 and 0.3 Hz do not leak, although neither is a multiple of 10 Hz: they are multiples of 0.01 Hz, the distance of the lines.

![Spectrum of 0.2 Hz with one line, and of 0.203 Hz with leakage, with and without a Hann window](docs/assets/lab7b.png)

The harmonics of a square wave were said to be larger with a duty cycle of 20% than with 70%. The first and largest one is 0.374 against 0.515, and of the first ten only the third and the seventh are larger with 20%.

![Harmonics of a square wave with a duty cycle of 20% and 70%, and of a triangle and a sawtooth](docs/assets/lab7a.png)

The report was right that a square wave gets rounder when its harmonics are removed. The film goes the other way and adds them. The wave overshoots, and more harmonics do not help: the highest point stays at 1.18.

![Turning circles add up to a square wave: 1, 2, 4, 8 and 16 harmonics](docs/assets/harmonics.webp)

## How the numbers get here

```mermaid
flowchart LR
    R[seven reports of 2024] --> C[claims.json: 39 statements]
    C --> E[experiments.py: one function each]
    P[dsplab: Fourier, convolution, filters, sampling] --> E
    E --> J[results.json]
    J --> D[docs/claims.md]
    E --> F[films and charts]
```

`dsplab results` runs all experiments in a few seconds and writes `results.json` and both tables. The transforms, windows and filters are written from their formulas and need only numpy for the arithmetic. The tests compare them with closed formulas and with scipy, and the results with 16 values read from the reports.

![A transform of 8 samples: 12 multiplications one after another, 64 from the definition](docs/assets/butterfly.webp)

The fast transform needs 12 complex multiplications for 8 samples, the definition 64. For 1024 samples it is 5120 against 1048576.

## What went wrong and what I changed

| Where | Mistake | Now |
|---|---|---|
| report, lab 8 | cut-off frequencies exactly on the components: the tone of 900 Hz comes out half as large | cut at 1000 Hz between them: gain 1.00 at 900 Hz, 0.001 at 1100 Hz |
| report, lab 8 | "number of samples 5000" under every figure | 5000 Hz is the sampling frequency, the filters have 37 to 201 coefficients |
| this repository | the equiripple design was wrong by more than 2700 inside the bands of the most extreme filter. Three rounds of correction brought the error inside the bands down to less than 0.5, but the largest gain still depended on the processor. MATLAB in 2024 had the same trouble, up to about 68 dB beside the gap | another form of the interpolation formula, which keeps its digits in the gap: the error inside the bands is at most 5% above the designed 0.0024, and the gain is the same with the OpenBLAS routines for five kinds of processor |
| this repository | the exchange of the extreme points stopped with an error, a peak at the edge of a band was overlooked | one point from every stretch with the same sign |
| this repository | the rectangular window seemed to have the widest transition, its ripples were counted in | measured from a gain of 0.9 to 0.1 |

## Run it

```bash
git clone https://github.com/hapole0n/dsp-labs
cd dsp-labs
python3 -m venv .venv && . .venv/bin/activate   # Windows: py -m venv .venv, then .venv\Scripts\activate
pip install -e ".[dev]"
dsplab claims 7b          # one lab, without a number all 39 statements
dsplab alias 9 10         # 9 Hz with 10 samples per second
dsplab filter bandpass 900 1100 --order 200
dsplab results
pytest
```

## Structure

```text
src/dsplab/   signals, fourier, convolution, smoothing, sampling, windows, fir
              experiments.py and claims.json: the statements and what was computed for them
tests/        closed formulas, scipy, the readings from 2024, the commands
notebooks/    the main experiments with plots
coursework/   99 MATLAB figures from the reports
docs/         the 39 statements in English and Polish, pictures, the page with the sliders
tools/        films and charts, drawn with the kit in tools/style
```

## Limits

- The verdict of a statement is a judgement. Its numbers are in the table, so you can disagree. General sentences ("the method is useful") and some remarks on single figures are left out.
- Lab 5 used a signal from the files of the course. Here a computed pulse train takes its place, so the figures of that lab are not repeated.
- The reports themselves are not here, and neither are the MATLAB scripts: they contain material of the course.
- Random signals have a fixed seed. Another seed changes the last digits of the noise experiments.

## About

Course "Digital Signal Processing", fourth semester of my engineering studies at Lublin University of Technology, spring 2024. The figures in `coursework/` were cut out of the reports and put into git in December 2026, each commit carries the date on which its report was sent. Everything else carries the day on which it was written.

Code and pictures: [MIT](LICENSE). Fonts in `tools/style/fonts`: SIL Open Font License. Contact: mail@kropyva.com
