"""
Step 3, extra test: does the background shape matter if the fit is wider?

Why this test exists: Igor chose an exponential background over a straight line
for Step 3. In the main test (25 channels on each side) the two tied, so that
test could not show whether the choice was a good one. This one checks it.

How the background shape and the fit width are related: over a few channels a
curve looks straight, so a straight-line background works. The wider the fit, the
more the real background bends inside it. A line cannot follow the bend, so the
fit makes up the difference by changing the peak area. The exponential can follow
it, so its area stays right at every width.

What it does not show: the simulated background IS an exponential, so the
exponential was bound to do well here. Real backgrounds can have other shapes.

Here we fit only Cs-137 (it has the most empty space around it), widen the fit,
and compare a straight line with an exponential.

For each width we measure:
  - area error: fit the spectrum with NO noise, so any error comes from the
    background shape alone
  - coverage:   on 1,000 noisy spectra, how often is the truth within 1 error bar?
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

import step1_simulate as s1
import step3_validate as s3

WIDTHS = [25, 60, 150, 300, 400]            # channels on each side of the peak
SHAPES = ["degree 1 (line)", "exponential"]
N_SPECTRA = 1000
SEED = 5

if __name__ == "__main__":
    true_area = s1.PEAKS[0][2]              # Cs-137
    channels = np.arange(s1.N_CH)
    expected = s1.expected_spectrum(s1.channel_to_energy(channels))
    rng = np.random.default_rng(SEED)
    spectra = rng.poisson(expected, size=(N_SPECTRA, s1.N_CH))
    # Cs-137 is the lowest-energy line, so it is the first peak found
    rough = [find_peaks(y, prominence=100, distance=s3.WINDOW)[0][0] for y in spectra]
    center = int(np.argmax(expected * (channels > 700) * (channels < 900)))

    area_error = {name: [] for name in SHAPES}
    coverage = {name: [] for name in SHAPES}
    print(f"{'width':>5}  {'background':16} {'area error':>10} {'error bar':>10} "
          f"{'within 1 err':>13} {'chi2/dof':>9}")
    for w in WIDTHS:
        for name in SHAPES:
            bkg, n_bkg = s3.BACKGROUNDS[name]

            def fit(y, c):
                cut = slice(c - w, c + w + 1)
                return s3.fit_area(channels[cut], y[cut], c, bkg, n_bkg)

            off = fit(expected, center)[0] - true_area
            fits = np.array([fit(y, c) for y, c in zip(spectra, rough)])
            cover = 100 * np.mean(np.abs(fits[:, 0] - true_area) < fits[:, 1])
            area_error[name].append(off)
            coverage[name].append(cover)
            print(f"{w:5d}  {name:16} {off:+10.1f} {fits[:, 1].mean():10.1f} "
                  f"{cover:12.1f}% {fits[:, 2].mean():9.3f}")
    print("\nCoverage should be near 68.3%, give or take about 1.5%.")

    # ---- plot
    COLORS = dict(zip(SHAPES, ["#2a78d6", "#eb6834"]))
    MUTED = "#898781"
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for name, marker in zip(SHAPES, ["o", "s"]):
        style = dict(marker=marker, ms=8, lw=2, color=COLORS[name], label=name)
        ax[0].plot(WIDTHS, area_error[name], **style)
        ax[1].plot(WIDTHS, coverage[name], **style)
    ax[0].axhline(0, color=MUTED, lw=1, zorder=0)
    ax[0].set_ylabel(f"Area error (counts, true area {true_area})")
    ax[0].set_title("A straight line fails when the fit is wide")
    ax[1].axhline(68.3, color=MUTED, lw=1, zorder=0)
    ax[1].text(25, 68.6, "ideal: 68.3%", color="#52514e", fontsize=9, va="bottom")
    ax[1].set_ylim(50, 80)
    ax[1].set_ylabel("Truth within 1 error bar (%)")
    ax[1].set_title("Its error bars stop being honest")
    for a in ax:
        a.set_xlabel("Fit width (channels on each side of Cs-137)")
        a.legend(frameon=False, loc="lower left")
        a.spines[["top", "right"]].set_visible(False)
        a.spines[["left", "bottom"]].set_color(MUTED)
    plt.tight_layout()
    plt.savefig("step3_window_test.png", dpi=130)
    print("\nsaved step3_window_test.png")
