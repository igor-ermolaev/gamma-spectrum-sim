# gamma-spectrum-sim

A from-scratch simulation of a gamma spectrum (Cs-137, Co-60, K-40) used to practice energy calibration, peak fitting, and coincidence counting, and to check each result against a known formula or value.

**Status:** early learning project, in progress. See the checklist below.

## Why this exists

I'm a high school senior heading into a physics major. I built this to learn the basics of detector data analysis: how counts, channels, and energies relate, how Poisson noise limits a measurement, and how to test whether a fit is trustworthy. It is not a model of any specific detector.

## Plan

- [ ] **Step 1: Simulate a spectrum.** Gaussian peaks plus smooth background, Poisson noise, linear energy-to-channel relation.
- [ ] **Step 2: Energy calibration.** Find peaks in channel space, match to known energies, linear fit, check residuals.
- [ ] **Step 3: Peak fitting and validation.** Fit with `scipy.optimize.curve_fit`, repeat on 1,000 simulated spectra, check the fit area is unbiased and the ±1σ interval covers the true value about 68% of the time.
- [ ] **Step 4: Coincidences.** Two Poisson detectors plus a cascade source; check the accidental rate against 2τR₁R₂.
- [ ] **Step 5: Write-up.** One page, four plots, what I validated, and what failed first.

## What this reproduces

Each step is checked against something known:

| Step | Check |
|---|---|
| 1 | Peaks appear at the input line energies; noise scatter is about √N per channel |
| 2 | Calibration recovers the gain and offset I put in; residuals are random |
| 3 | Fit area averages to the true area; about 68% coverage at ±1σ |
| 4 | Accidental coincidence rate matches 2τR₁R₂ (confirmed independently) |

Results will be filled in as each step is completed.

## Line energies used

| Source | Energy (keV) |
|---|---|
| Cs-137 (Ba-137m) | [look up] |
| Co-60 | [look up] and [look up] |
| K-40 | [look up] |

Source: [cite NNDC or LNHB here, with the date you looked it up]

## Known simplifications

- One constant FWHM for all peaks (real detectors' resolution varies with energy).
- Background is a smooth exponential. No Compton continuum, backscatter peak, escape peaks, or summing.
- Peaks are modeled as pure Gaussians.
- Detectors are idealized: no dead time, no efficiency curve.
- [add more as I find them]

## Setup

```
pip install numpy scipy matplotlib
```

[Add how to run each script once they exist.]

## Files

[TBD]

## Limitations

I am early in my training. This repo shows that I can build and test a small analysis from scratch, not that I understand detector physics in depth.
