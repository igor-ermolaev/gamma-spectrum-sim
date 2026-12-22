# Project Log

| Date | Time | Step | What I did | What confused me | Sources and help used |
|---|---|---|---|---|---|
| 2026-12-21 | 1 h | 0 | Planned the project; set up the repo, README, and this log | What the project was measuring. It simulates a measurement, so the true answers are known. | Claude suggested the steps and drafted the README and log |
| 2026-12-21 | 3 h | 1 | Chose a peak width that grows with energy, and agreed to build the peaks in keV. Looked up the line energies. Answered questions on the code. | What a channel is; why the code multiplies by gain; background vs. noise; what `FWHM_K` does | Claude wrote and ran the code and explained it. NNDC NuDat 3.0 for Cs-137 and Co-60; K-40 not confirmed yet |
| 2026-12-21 | 2 h | 2 | Chose Gaussian fits for the peak positions, `curve_fit` for the line, and comparing with and without K-40. Looked at what a wrong K-40 energy does to the calibration. | What the fit estimates (gain and offset) and what residuals are | Claude wrote and ran the code and explained it |
| 2026-12-21 | 3 h | 3 | Chose to compare background shapes of different degrees, test all four peaks, take the noise from the fitted curve, and use the exponential for the main result. Predicted that the exponential would beat the straight line at 60 channels on each side. It does win, but only clearly at 300 and 400. | Why the noise should come from the fitted curve instead of the measured counts | Claude wrote and ran the code, explained it, and quizzed me |
| 2026-12-22 | 1 h | 4 | Simulated two detectors, tested 2τR₁R₂ with no source, then used it to subtract the accidentals with a source on. Chose a 40 ns window. Predicted that doubling the timing blur would double the 20 ns result; it dropped from about 99% to 84% of the real pairs. | What timing blur does to the number of pairs caught; why the formula has to be tested without the source first | Claude wrote and ran the code, explained it, and quizzed me |
| 2026-12-22 | 8 h | 5 | Chose the format and plots for the one-page write-up and answered questions about why I did the project, what I trust, what failed, and what I would do next. | | Claude wrote the page from my answers and made the figure and PDF |

## Decisions I made

Claude laid out the options for most of these, and I picked. Where I didn't give a reason at the time, it says so.

| Step | What I chose | Instead of | Why |
|---|---|---|---|
| 0 | Have Claude write the code while I run it, change it, and explain it back | Writing every line myself | Writing it all by hand was too slow for my time limit, and I wanted to focus on understanding what the code does |
| 1 | A peak width that grows with energy | One width for every peak | It is closer to a real detector. I expected it to cause problems and wanted to learn to deal with them |
| 1 | Build the peaks in keV | Build them in channels | Claude recommended it and I agreed. No reason of my own recorded |
| 1 | Mark the K-40 energy as unconfirmed | Use it without saying so | I couldn't find a way to confirm it on the NNDC website |
| 2 | Find each peak's position with a Gaussian fit | The highest channel, or a weighted average | No reason recorded |
| 2 | Calibrate with and without K-40 and compare | Only one of the two | To see whether the K-40 energy we use is accurate |
| 2 | Fit the line with `curve_fit` | `np.polyfit` or `linregress` | No reason recorded |
| 2 | Use the uncertainty on each peak position in the line fit | Leave it unused | Claude pointed out that it was calculated but never used, and I asked for it to be fixed |
| 3 | Compare background shapes of different degrees | Only a straight line, or only an exponential | To see which one fits best. In a real analysis I wouldn't know the shape, so I would try several |
| 3 | Take the noise from the fitted curve | The measured counts, or comparing both | No reason recorded |
| 3 | Test all four peaks | Only Cs-137 | No reason recorded |
| 3 | Use the exponential for the main result | The straight line, which Claude recommended | I expected it to be more accurate because it matches the shape better |
| 3 | Add the wide-fit test | Leave it out | To make sure choosing the exponential over the line was well founded |
| 4 | Give the detectors timing blur | Perfect timing | No reason recorded |
| 4 | Subtract accidentals with the formula | A shifted time window, or both methods | No reason recorded |
| 4 | Test the formula by changing both the window and the rates | Only one of them | No reason recorded |
| 4 | Use a 40 ns window | 20 ns, or 100 ns and wider | It catches almost all the real pairs at 5 ns of blur and still about 99% at 10 ns, so it is the strongest option overall |
| 5 | Write it in LaTeX as a one-page PDF | A page on GitHub | No reason recorded |
| 5 | Show the error bar test for Step 3 | The wide-fit test | No reason recorded |
| 5 | Show the test of 2τR₁R₂ for Step 4 | The recovered real pairs, or the time peak | No reason recorded |

## Bugs and what caused them

| Date | Bug | Cause | How it was found |
|---|---|---|---|
| 2026-12-21 | Offset without K-40 came out as 4.945 ± 0.004 keV, more than 10σ from the true 5.0 | The line fit ignored the uncertainty on each peak position. Using it gives 4.944 ± 0.096 keV. | The error bar was too small to believe when compared with the true value |
| 2026-12-21 | Step 2 could not import Step 1 from this repo | The file was named `Step1 Simulate.py`; Python can't import a name with a space. Renamed to `step1_simulate.py`. | Claude noticed it when checking the repo |
| 2026-12-21 | Step 3's chi² per degree of freedom averaged about 3% too high | Two fits per peak were not enough to settle the noise estimate. A third brings it to 1.00. | It was slightly above 1 for every peak, so Claude repeated the test with one to four fits |
| 2026-12-22 | The first Step 4 run came out about 160 real pairs too low at 100 ns | Bad luck in one run, not a bug: 140 more runs averaged out to the right answer. Step 4 now averages 10 runs. | The number left over didn't match the real pairs put in |

## Open questions

- [ ] Is 1460.820 keV the right K-40 energy? I still need to confirm it on NNDC.
- [x] Are the error bars on the fitted peak areas the right size? Yes: Step 3 found the true area inside them 68.5% of the time.
