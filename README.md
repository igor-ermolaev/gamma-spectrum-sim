# gamma-spectrum-sim

A from-scratch simulation of a gamma spectrum (Cs-137, Co-60, K-40) used to practice energy calibration, peak fitting, and coincidence counting, and to check each result against a known formula or value.

**Status:** early learning project, in progress. Steps 1 to 3 are done. See the checklist below.

## Why this exists

I'm a high school senior heading into a physics major. I started this to learn the basics of detector data analysis: how counts, channels, and energies relate, how Poisson noise limits a measurement, and how to test whether a fit is trustworthy. It is not a model of any specific detector.

## How this was made

Claude (an AI assistant) wrote the code in small pieces. I made the main design choices, changed inputs to see what they did, and was quizzed on what each part does and why. [LOG.md](LOG.md) has the details.

## Plan

- [x] **Step 1: Simulate a spectrum.** Gaussian peaks plus smooth background, Poisson noise, linear energy-to-channel relation.
- [x] **Step 2: Energy calibration.** Find peaks in channel space, match to known energies, linear fit, check residuals.
- [x] **Step 3: Peak fitting and validation.** Fit with `scipy.optimize.curve_fit`, repeat on 1,000 simulated spectra, check the fit area is unbiased and the ±1σ interval covers the true value about 68% of the time.
- [ ] **Step 4: Coincidences.** Two Poisson detectors plus a cascade source; check the accidental rate against 2τR₁R₂.
- [ ] **Step 5: Write-up.** One page, four plots, what I validated, and what failed first.

## Results so far

Each step is checked against something known:

| Step | Check | Result |
|---|---|---|
| 1 | Each noise-free peak adds up to the area I put in | Matches for all four peaks |
| 1 | Peaks appear at the input line energies | Within 0.3 keV (one channel is 0.8 keV wide) |
| 1 | Noise scatter is about √N | 9.87 for 100 expected counts (√100 = 10) |
| 2 | Calibration recovers the gain I put in (0.8 keV/channel) | 0.80004 ± 0.00007 |
| 2 | Calibration recovers the offset I put in (5.0 keV) | 4.965 ± 0.088 keV |
| 3 | Fit area averages to the true area | Within 2 counts for all four peaks (true areas 3,000 to 6,000), which is inside the ±2 to 3 count uncertainty of the test |
| 3 | True area is inside the ±1σ error bar about 68% of the time | 68.5% over all four peaks (65.9% to 72.4% for single peaks) |
| 4 | Accidental coincidence rate matches 2τR₁R₂ | Not done yet |

The Step 2 numbers come from one simulated spectrum, using all four peaks. The largest residual is 0.037 keV. Four points are too few to show whether the residuals are really random.

![Simulated spectrum](step1_spectrum.png)

![Calibration line and residuals](step2_calibration.png)

### Step 3: which background shape?

Each peak sits on a background, and the fit has to assume a shape for it. I compared a straight line, polynomials of degree 2 and 3, and an exponential on the same 1,000 spectra.

- With a narrow fit (25 channels on each side), the straight line and the exponential tie, with an average error bar of 1.73% of the true area. Degrees 2 and 3 give the right areas too, but larger error bars (about 2.2%).
- With a wide fit around Cs-137 (400 channels on each side), the straight line comes out 60 counts too low and its error bars contain the truth only 56% of the time. The exponential stays accurate.

**Why I ran the wide-fit test.** I chose the exponential over the straight line for the main result, but at 25 channels the two tied, so I wanted to check that the choice was well founded. The two shapes only differ when the fit is wide enough for the background to bend inside it. A line can't follow that bend, so the fitted peak area shifts to make up for it. The exponential stays accurate at every width I tried, which supports the choice.

This is easier here than in a real measurement: I knew the true shape because the simulation uses it.

![Error bar test and background comparison](step3_validation.png)

![Straight line and exponential as the fit gets wider](step3_window_test.png)

## Line energies used

| Source | Energy (keV) | Confirmed? |
|---|---|---|
| Cs-137 (Ba-137m) | 661.657 | Yes |
| Co-60 | 1173.228 and 1332.492 | Yes |
| K-40 | 1460.820 | Not yet |

Source for the confirmed values: National Nuclear Data Center (NNDC), NuDat 3.0, Brookhaven National Laboratory. https://www.nndc.bnl.gov/nudat3/ Accessed December 21, 2026.

## Known simplifications

- Peak width grows as √E, set to 6.0 keV FWHM at 661.657 keV. The 6.0 keV is a chosen value, not a measurement, and real detectors follow a more complicated formula.
- Background is a smooth exponential with a size and slope picked by eye. No Compton continuum, backscatter peak, escape peaks, or summing.
- Step 2 treats the background under each peak as a straight line, although the simulated background is a curve.
- Peaks are modeled as pure Gaussians.
- Detectors are idealized: no dead time, no efficiency curve.

## Setup

```
pip install numpy scipy matplotlib
python step1_simulate.py
python step2_calibrate.py
python step3_validate.py
python step3_window_test.py
```

Keep the scripts in the same folder, because later steps use earlier ones. Each Step 3 script takes about a minute.

## Files

| File | What it is |
|---|---|
| `step1_simulate.py` | Simulates the spectrum and runs the Step 1 checks |
| `step1_spectrum.png` | Plot made by Step 1 |
| `step2_calibrate.py` | Finds the peaks and fits the calibration line |
| `step2_calibration.png` | Plot made by Step 2 |
| `step3_validate.py` | Fits 1,000 spectra and checks the areas and error bars |
| `step3_validation.png` | Plot made by `step3_validate.py` |
| `step3_window_test.py` | Compares two background shapes as the fit gets wider |
| `step3_window_test.png` | Plot made by `step3_window_test.py` |
| `LOG.md` | What I did, what confused me, and what help I used |

## Limitations

I am early in my training. This repo shows that I can work through a small analysis, make and explain the choices in it, and check the results. It does not show that I can write this code on my own or that I understand detector physics in depth.
