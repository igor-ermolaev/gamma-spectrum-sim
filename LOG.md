# Project Log

| Date | Time | Step | What I did | What confused me | Sources and help used |
|---|---|---|---|---|---|
| 2026-12-21 | [ ] h | 0 | Planned the project; set up the repo, README, and this log | What the project was measuring. It simulates a measurement, so the true answers are known. | Claude suggested the steps and drafted the README and log |
| 2026-12-21 | [ ] h | 1 | Chose a peak width that grows with energy, and agreed to build the peaks in keV. Looked up the line energies. Answered questions on the code. | What a channel is; why the code multiplies by gain; background vs. noise; what `FWHM_K` does | Claude wrote and ran the code and explained it. NNDC NuDat 3.0 for Cs-137 and Co-60; K-40 not confirmed yet |
| 2026-12-21 | [ ] h | 2 | Chose Gaussian fits for the peak positions, `curve_fit` for the line, and comparing with and without K-40. Looked at what a wrong K-40 energy does to the calibration. | What the fit estimates (gain and offset) and what residuals are | Claude wrote and ran the code and explained it |
| 2026-12-21 | [ ] h | 3 | Chose to compare background shapes of different degrees, test all four peaks, take the noise from the fitted curve, and use the exponential for the main result. Predicted that the exponential would beat the straight line at 60 channels on each side. It does win, but only clearly at 300 and 400. | Why the noise should come from the fitted curve instead of the measured counts | Claude wrote and ran the code, explained it, and quizzed me |
| [date] | [ ] h | 4 | | | |
| [date] | [ ] h | 5 | | | |

## Bugs and what caused them

| Date | Bug | Cause | How it was found |
|---|---|---|---|
| 2026-12-21 | Offset without K-40 came out as 4.945 ± 0.004 keV, more than 10σ from the true 5.0 | The line fit ignored the uncertainty on each peak position. Using it gives 4.944 ± 0.096 keV. | The error bar was too small to believe when compared with the true value |
| 2026-12-21 | Step 2 could not import Step 1 from this repo | The file was named `Step1 Simulate.py`; Python can't import a name with a space. Renamed to `step1_simulate.py`. | Claude noticed it when checking the repo |
| 2026-12-21 | Step 3's chi² per degree of freedom averaged about 3% too high | Two fits per peak were not enough to settle the noise estimate. A third brings it to 1.00. | It was slightly above 1 for every peak, so Claude repeated the test with one to four fits |

## Open questions

- [ ] Is 1460.820 keV the right K-40 energy? I still need to confirm it on NNDC.
- [x] Are the error bars on the fitted peak areas the right size? Yes: Step 3 found the true area inside them 68.5% of the time.
