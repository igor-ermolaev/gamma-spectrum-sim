"""
Step 3: can we trust the fitted peak areas and their error bars?

Make 1,000 fake spectra from the SAME true spectrum (only the noise differs),
fit every peak in each one, and compare with the true areas from Step 1:
  - bias:     does the fitted area average out to the true area?
  - coverage: is the truth inside fit +/- 1 error bar about 68% of the time?

Repeat with four background shapes: polynomials of degree 1 (straight line),
2 and 3, and a true exponential (the shape Step 1 really used).

Units: area = counts, position and width = channels.
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.optimize import curve_fit

import step1_simulate as s1

N_SPECTRA = 1000
WINDOW = 25        # channels on each side of a rough peak used for its fit
SEED = 2026
N_PASSES = 3       # fits per peak, see fit_area


# --------------------------------------------------------------- the models
# u = distance from the rough peak position, scaled to run from -1 to +1.
def polynomial(u, *b):
    """b0 + b1*u + b2*u^2 + ...  (degree = number of terms - 1)"""
    return sum(bk * u ** k for k, bk in enumerate(b))


def exponential(u, b0, b1):
    return b0 * np.exp(b1 * u)


# name: (function, number of background parameters)
BACKGROUNDS = {
    "degree 1 (line)": (polynomial, 2),
    "degree 2": (polynomial, 3),
    "degree 3": (polynomial, 4),
    "exponential": (exponential, 2),
}
MAIN = "exponential"    # the main result; the others are for comparison


def fit_area(x, y, rough_ch, bkg, n_bkg):
    """
    Fit one peak. Returns (area, error bar, chi2 per degree of freedom).

    Pass 1 uses noise = sqrt(measured counts). Passes 2 and 3 use noise =
    sqrt(previous fitted curve), so randomly low channels are not trusted too
    much. With only 2 passes chi2/dof came out about 3% too high.
    """
    half_width = (len(x) - 1) / 2       # channels on each side of the peak

    def model(x, area, mu, sigma, *b):
        peak = area * np.exp(-(x - mu) ** 2 / (2 * sigma ** 2)) / (sigma * np.sqrt(2 * np.pi))
        return peak + bkg((x - rough_ch) / half_width, *b)

    level = np.median(y)
    p0 = [np.sum(y - level), rough_ch, 4.0, level] + [0.0] * (n_bkg - 1)
    p, noise = p0, np.sqrt(np.maximum(y, 1))
    for _ in range(N_PASSES):
        p, cov = curve_fit(model, x, y, p0=p, sigma=noise, absolute_sigma=True)
        used = noise
        noise = np.sqrt(np.maximum(model(x, *p), 1))
    chi2 = np.sum(((y - model(x, *p)) / used) ** 2) / (len(x) - len(p))
    return p[0], np.sqrt(cov[0, 0]), chi2


def run(n_spectra=N_SPECTRA, seed=SEED):
    """Fit everything. Returns array [background, spectrum, peak, (area, err, chi2)]."""
    channels = np.arange(s1.N_CH)
    expected = s1.expected_spectrum(s1.channel_to_energy(channels))
    rng = np.random.default_rng(seed)
    out = np.full((len(BACKGROUNDS), n_spectra, len(s1.PEAKS), 3), np.nan)

    for i in range(n_spectra):
        observed = rng.poisson(expected)
        rough, _ = find_peaks(observed, prominence=100, distance=WINDOW)
        if len(rough) != len(s1.PEAKS):
            continue                                    # left as nan, counted below
        for j, r in enumerate(rough):
            x = channels[r - WINDOW:r + WINDOW + 1]
            y = observed[r - WINDOW:r + WINDOW + 1]
            for m, (bkg, n_bkg) in enumerate(BACKGROUNDS.values()):
                try:
                    out[m, i, j] = fit_area(x, y, r, bkg, n_bkg)
                except RuntimeError:
                    pass                                # fit did not converge: nan
    return out


# -------------------------------------------------------------------- main
if __name__ == "__main__":
    out = run()
    true = np.array([area for _, _, area in s1.PEAKS])
    area, err, chi2 = out[..., 0], out[..., 1], out[..., 2]
    pull = (area - true) / err          # how many error bars away from the truth

    print(f"{N_SPECTRA} spectra, failed fits: {np.isnan(area).sum()} of {area.size}")
    for m, name in enumerate(BACKGROUNDS):
        print(f"\nBackground: {name}")
        print("  peak     true   mean fit   bias        scatter  error bar  within 1 err  chi2/dof")
        for j, (peak, _, t) in enumerate(s1.PEAKS):
            a = area[m, :, j][~np.isnan(area[m, :, j])]
            bias, bias_err = a.mean() - t, a.std(ddof=1) / np.sqrt(len(a))
            cover = np.mean(np.abs(pull[m, :, j][~np.isnan(pull[m, :, j])]) < 1)
            print(f"  {peak:7s} {t:5d}  {a.mean():8.1f}  {bias:+5.1f} +/- {bias_err:.1f}"
                  f"  {a.std(ddof=1):7.1f}  {np.nanmean(err[m, :, j]):9.1f}"
                  f"  {100 * cover:10.1f}%  {np.nanmean(chi2[m, :, j]):8.3f}")
    p = pull[list(BACKGROUNDS).index(MAIN)]
    p = p[~np.isnan(p)]
    print(f"\nMain result ({MAIN}), all peaks together: "
          f"{100 * np.mean(np.abs(p) < 1):.1f}% within 1 error bar")
    print("\nCoverage should be near 68.3%; for one peak it can wander by about 1.5%.")

    # ---- plot
    BLUE, INK, MUTED = "#2a78d6", "#0b0b0b", "#898781"
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    ax[0].hist(p, bins=np.arange(-4, 4.01, 0.25), density=True, color=BLUE,
               edgecolor="white", label=f"fits ({MAIN} background, all peaks)")
    z = np.linspace(-4, 4, 200)
    ax[0].plot(z, np.exp(-z ** 2 / 2) / np.sqrt(2 * np.pi), color=INK, lw=2,
               label="honest error bars")
    ax[0].set_xlabel("(fitted area - true area) / error bar")
    ax[0].set_ylabel("Fraction of fits per unit")
    ax[0].set_title("Are the error bars honest?")
    ax[0].set_ylim(0, 0.52)
    ax[0].legend(frameon=False, loc="upper left", fontsize=9)

    size = 100 * np.nanmean(err / true, axis=(1, 2))
    bars = ax[1].barh(list(BACKGROUNDS), size, height=0.5, color=BLUE)
    ax[1].bar_label(bars, fmt="%.2f%%", padding=4)
    ax[1].invert_yaxis()
    ax[1].set_xlim(0, size.max() * 1.2)
    ax[1].set_xlabel("Average error bar (% of true area)")
    ax[1].set_title("Which background gives the smallest error bar?")
    for a in ax:
        a.spines[["top", "right"]].set_visible(False)
        a.spines[["left", "bottom"]].set_color(MUTED)
    plt.tight_layout()
    plt.savefig("step3_validation.png", dpi=130)
    print("\nsaved step3_validation.png")
