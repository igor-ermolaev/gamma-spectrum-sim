# gamma-spectrum-sim

A from-scratch simulation of a gamma spectrum (Cs-137, Co-60, K-40) used to practice energy calibration, peak fitting, and coincidence counting, and to check each result against a known formula or value.

**Status:** early learning project, in progress. Steps 1 and 2 are done. See the checklist below.

## Why this exists

I'm a high school senior heading into a physics major. I started this to learn the basics of detector data analysis: how counts, channels, and energies relate, how Poisson noise limits a measurement, and how to test whether a fit is trustworthy. It is not a model of any specific detector.

## How this was made

Claude (an AI assistant) wrote the code in small pieces. I made the main design choices, changed inputs to see what they did, and was quizzed on what each part does and why. [LOG.md](LOG.md) has the details.

## Plan

- [x] **Step 1: Simulate a spectrum.** Gaussian peaks plus smooth background, Poisson noise, linear energy-to-channel relation.
- [x] **Step 2: Energy calibration.** Find peaks in channel space, match to known energies, linear fit, check residuals.
- [ ] **Step 3: Peak fitting and validation.** Fit with `scipy.optimize.curve_fit`, repeat on 1,000 simulated spectra, check the fit area is unbiased and the ±1σ interval covers the true value about 68% of the time.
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
| 3 | Fit area averages to the true area; about 68% coverage at ±1σ | Not done yet |
| 4 | Accidental coincidence rate matches 2τR₁R₂ | Not done yet |

The Step 2 numbers come from one simulated spectrum, using all four peaks. The largest residual is 0.037 keV. Four points are too few to show whether the residuals are really random.

![Simulated spectrum](step1_spectrum.png)

![Calibration line and residuals](step2_calibration.png)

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
```

Keep both scripts in the same folder, because Step 2 uses Step 1.

## Files

| File | What it is |
|---|---|
| `step1_simulate.py` | Simulates the spectrum and runs the Step 1 checks |
| `step1_spectrum.png` | Plot made by Step 1 |
| `step2_calibrate.py` | Finds the peaks and fits the calibration line |
| `step2_calibration.png` | Plot made by Step 2 |
| `LOG.md` | What I did, what confused me, and what help I used |

## Limitations

I am early in my training. This repo shows that I can work through a small analysis, make and explain the choices in it, and check the results. It does not show that I can write this code on my own or that I understand detector physics in depth.
