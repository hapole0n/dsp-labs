# 39 statements of the reports, one by one

[Polski](claims.pl.md), back to the [README](../README.md)

Each of them has an experiment: 12 were right, 11 partly right, 16 wrong. The words of the reports are translated, the original is in the Polish version. General sentences and some remarks on single figures are left out. A difference of 0 means below 1e-12. This file is written by `dsplab results`.

**right**: the sentence is true, sometimes with a remark. **partly**: half of it is true, or it is true only under a condition that it does not name. **wrong**: the numbers say something else.

## Lab 3: Basic signals

Report sent on 25.03.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 3.1 | A shift in time does not change the shape of a signal | **right** | The formula with t - 10 and the same samples moved by 10 s agree, the difference is 0. |
| 3.2 | k2(t) = -(t-2) \* heaviside(t-2) ... also rises | **wrong** | The minus sign makes it fall: at t = 5 the second part is -3 and the third -1. The slopes of the sum are 1, 0 and -1. |
| 3.3 | both pulses were moved by 10 to the right | **partly** | The first one was. In rectpuls(t, 10) the 10 is the width: the second pulse got wider and stayed in the middle, from -5 to 5. |
| 3.4 | the derivative contains impulses where the signal k jumps | **wrong** | This signal has no jumps, between two samples 1 ms apart it changes by 0.001 at most. Its derivative is 1 from 10 to 11 s and -1 from 21 to 22 s. |
| 3.5 | Energy of the signal k: 10.67 | **right** | The sum over all samples gives 10.67. |
| 3.6 | Power of the signal k: 0.14 | **wrong** | The mean was taken from -15 to 15 s, the signal lasts from 10 to 22 s: 59% of the energy was left out. In 30 s that hold the whole signal the mean power is 0.36. |

## Lab 4: Autocorrelation and convolution

Report sent on 07.04.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 4.1 | the typical triangular shape of the autocorrelation of white noise ... the values are independent in time | **wrong** | The triangle comes from the constant 10: without any noise the curve is the same within 0.04%. White noise gives one spike, everything beside it stays below 16% of the peak. |
| 4.2 | The values gather around 10, the distribution is close to normal | **right** | Mean 10.00, deviation 0.052, 70% of the samples within one deviation (a normal distribution has 68%). |
| 4.3 | high correlation of the triangular signal with itself at small shifts | **right** | 0.998 of the peak at a shift of 1, 0.944 at 5, 0.235 at 25. |
| 4.4 | the signal is a triangle, so the values in the middle of the range are the most frequent | **wrong** | The signal rises and falls evenly, so each value occurs exactly 2 times, and the middle half of the range holds 26 of 50 samples. |
| 4.5 | The fast fall of the autocorrelation shows that the samples of the Gaussian signal are independent | **wrong** | This signal is a pulse from a formula, nothing in it is random. Neighbours are almost equal (0.999 of the peak at a shift of 1), half of the peak is reached only at a shift of 26.6 samples. |
| 4.6 | The histogram of the Gaussian pulse is symmetric about the middle value | **wrong** | The pulse is close to 0 most of the time: 222 of 301 samples lie in the lowest of 20 bins, 11 in the highest. |
| 4.7 | this noise is described well by a stationary process with independent samples | **right** | Of the first 100 shifts 98 stay within 0.063 of the peak, for independent samples about 95 are expected. |
| 4.8 | a constant component brings no correlation in time between the samples | **partly** | Half right. The samples stay independent: with the mean removed the value at a shift of 1 is -0.03. In an autocorrelation with the mean left in the constant does show: 0.74 of the peak. The program of the report removed the mean first, so its figure could not show it. |
| 4.9 | The convolution of two rectangles has the length of both together minus one. Its shape is a trapezoid | **right** | 21 and 369 samples give 389, 349 of them on the flat top at 21. |
| 4.10 | The convolution of two exponentials is an exponential too | **partly** | It looks like it with 10^n, which outgrows everything: the ratio of neighbours is 10.000. Two falling ones, 0.9^n and 0.76^n, first rise from 1 to 2.42 at n = 5. |
| 4.11 | a change of the relative position of the inputs changes the form of the result | **wrong** | Only its place. One input moved by 7 samples moves the result by 7, the values differ by 0. |

## Lab 5: Smoothing filters

Report sent on 21.05.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 5.1 | A larger n ... smooths the signal better, but may distort it | **right** | Gaussian kernel, n = 5, 20, 40, filtered there and back: 50, 23 and 16% of the noise stay, and 99, 86 and 63% of the height of a narrow peak. |
| 5.2 | A higher degree of the polynomial smooths better | **wrong** | It smooths less. With 67 points degree 2 leaves 18% of the noise and degree 5 23%. Degrees 2 and 3 are the same filter, the difference is 0. |
| 5.3 | A larger smoothing factor smooths better | **wrong** | It smooths less. In y[n] = a x[n] + (1 - a) y[n-1] the factor 0.01 leaves 7% of the noise, 0.1 leaves 23% and 0.3 leaves 42%. |
| 5.4 | The rectangular filter ... may bring a delay | **partly** | Used once, a mean of 40 samples is late by 19.5. The program of the report filtered there and back (filtfilt), and then the delay is 0. |
| 5.5 | [median filter] Length of the impulse response of the filter = 50 | **wrong** | A median has no impulse response: a pulse of height 1000 comes out as 0. The filter is not linear, the median of a sum differs from the sum of the medians by up to 254. |

## Lab 6: Sampling

Report sent on 12.05.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 6.1 | as the frequencies grow, the spectrum after sampling begins to overlap itself | **partly** | Each run had one tone: its line and the mirror image only come closer, meet at 5 Hz and pass each other. Above 5 Hz the samples show a slower tone. At 10 samples per second 9 Hz looks like 1 Hz turning backwards (-1), 10 Hz stands still (0), 11 Hz looks like 1 Hz. |
| 6.2 | Task 2 showed that a higher sampling frequency removes aliasing | **partly** | The rule is true, but task 2 did not show it: all five runs used 10 samples per second. A tone of 9 Hz is seen at 1 Hz with 10, at 6 Hz with 15 and at 9 Hz with 20, and only then sinc interpolation gives it back (error 0.00, with 15 samples 1.91). |
| 6.3 | a phase shift does not move the replicas of the spectrum, but it changes their amplitude | **partly** | For 1 Hz the line is 0.50 high at every phase. The amplitude changes only at whole multiples of half the sampling frequency, as in task 3 with 10 Hz: 0.87, 0.81, 0.71, 0.50 and 0.00 for 30, 36, 45, 60 and 90 degrees. Four of the five figures of the report show 1.00, the phase was added only to the drawn curve. |
| 6.4 | Task 4 showed that modulation of the signal influences the spectrum after sampling | **wrong** | Nothing was modulated: a tone of 1 Hz and its alias of 9 Hz were added. In the samples both are the same tone, so their phase decides about the sum: lines of 0.71 and 0.97 for 90 and 30 degrees, as in the figures of the report. At 180 degrees two full tones leave samples of 0. |
| 6.5 | Sampling below twice the highest frequency leads to aliasing, and the signal cannot be restored | **right** | At 10 samples per second the samples of 1 Hz and 9 Hz differ by 0, nothing can tell them apart. Exactly twice is not enough either: a sine of 5 Hz gives samples of 0, a cosine of 1. |

## Lab 7a: DFT, part 1

Report sent on 21.05.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 7a.1 | For one period the spectrum is continuous, for 10 periods there are clear peaks | **partly** | Both spectra have 500 lines, 0.02 Hz apart. 250 of them are not zero with one period and 25 with ten, so with one period the lines only stand closer together. The first harmonic is 0.637 in both. |
| 7a.2 | The harmonics are larger with a duty cycle of 20% than with 70% | **wrong** | The first harmonic is 0.374 with 20% and 0.515 with 70%, the power of all harmonics 0.64 and 0.84. Of the first ten only 2 are larger with 20%. |
| 7a.3 | The harmonics of the symmetric triangle are smaller than those of the sawtooth | **partly** | From the second harmonic on: 0 and 0.159, 0.045 and 0.106. The first one is larger, 0.405 against 0.318, and the power is the same, 0.33. |
| 7a.4 | The more harmonics are removed, the more the signal loses its shape | **right** | With only the first harmonic a sine of height 1.27 is left. On the way there the square wave of height 1 overshoots: 1.19 with the harmonics up to 13, 1.20 with the first and the third. |

## Lab 7b: DFT, part 2

Report sent on 03.06.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 7b.1 | Fewer samples with the same number of periods ... the spectrum gets wider and the peaks less clear | **partly** | Wider on the axis, yes: the lines are 0.01 and 0.02 Hz apart. The peaks stay as clear: 0.637 high with 1000 samples and 0.637 with 500, the lines beside them are 0. |
| 7b.2 | Leakage is easier to see when the frequency is not a whole multiple of the sampling frequency | **wrong** | None of the four tones is a multiple of 10 Hz. What counts is the distance of the lines, 10 Hz / 1000 samples = 0.01 Hz: 0.2 and 0.3 Hz fit and the other lines are 0, with 0.203 Hz 50 other lines are higher than 1% of the peak, with 0.303 Hz 60. |
| 7b.3 | With two sines of similar frequency leakage makes it hard to tell them apart | **right** | True, but 0.8 and 0.403 Hz of the report are 40 lines apart. A harder case: a tone 100 times weaker and 8.5 lines away is lost in the leakage (0.026 around it, 0.016 on its line), with a Hann window it stands out (0.001 and 0.005). |
| 7b.4 | A longer window reduces leakage, but it widens the main lobe | **wrong** | The main lobe gets narrower. With 50, 100 and 200 samples of a rectangular window it is 0.0354, 0.0177 and 0.0089 wide (1 is half of the sampling frequency), and the highest side lobe hardly changes, -13.25 dB and -13.26 dB. The figures of the report show the same: widths of 0.0352, 0.0176 and 0.0088, and a leakage factor of 9.25, 9.26 and 9.26%. |

## Lab 8: FIR filters

Report sent on 10.06.2024.

| | The report of 2024 | Verdict | The experiment |
|---|---|---|---|
| 8.1 | Shorter filters have a wider transition band | **right** | The gain of a lowpass falls from 0.9 to 0.1 within 253 Hz with order 36, 76 Hz with 120 and 46 Hz with 200. |
| 8.2 | Windows with more attenuation separate better, but have a wider transition band | **right** | True with one exception, and no program of the report changes the window. Rectangular, Hann, Hamming, Blackman: -21, -44, -54 and -75 dB in the stop band, 36, 81, 76 and 99 Hz of transition. Hamming attenuates more than Hann and is still narrower. |
| 8.3 | The right filter picks out the components with the wanted frequencies | **partly** | The cuts lay on the components themselves: with a cut at 900 Hz the gain at 900 Hz is 0.50. With the cut between them, at 1000 Hz, it is 1.00 at 900 Hz and 0.001 at 1100 Hz. The last three filters of the report amplify instead: 317 times at 1000 Hz, 290 times at 1200 Hz and about 95 million times at 1100 Hz. The figures of the report show it, the text does not mention it. |
| 8.4 | Number of samples 5000 | **wrong** | 5000 is the sampling frequency in Hz. The filters have 37 to 201 coefficients. |
