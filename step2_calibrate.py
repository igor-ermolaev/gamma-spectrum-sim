"""
Step 2: energy calibration.

Pretend we are a real experimenter. All we have is `observed`: counts per
CHANNEL. We do NOT use the energy axis. Plan:
  1. find rough peak positions in channel space
  2. fit a Gaussian + sloped background around each one -> precise centroid (channel)
  3. match centroids to known line energies (lowest channel <-> lowest energy)
  4. fit a straight line  E = offset + gain * channel
  5. compare with the TRUE gain and offset that Step 1 used (only now do we peek)

Units: channel = dimensionless (can be fractional after fitting), energy = keV,
gain = keV/channel, offset = keV.
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks
from scipy.optimize import curve_fit

import step1_simulate as s1

# Known line energies (keV), lowest to highest. NNDC NuDat 3.0, accessed 2026-12-21.
# K-40 is NOT yet confirmed. Change K40_ASSUMED_ENERGY to see what a wrong
# reference value does to the calibration.
K40_ASSUMED_ENERGY = 1460.820
KNOWN_ENERGIES = np.array([661.657, 1173.228, 1332.492, K40_ASSUMED_ENERGY])

WINDOW = 25  # channels on each side of a rough peak used for its fit


def peak_model(ch, A, mu, sigma, b0, b1):
    """Gaussian (height A, center mu, width sigma, all in channels) on a sloped line."""
    return A * np.exp(-(ch - mu) ** 2 / (2 * sigma ** 2)) + b0 + b1 * (ch - mu)


def fit_peak(channels, counts, rough_ch):
    """Fit one peak near rough_ch. Returns (parameters, their uncertainties)."""
    lo = max(rough_ch - WINDOW, 0)
    hi = min(rough_ch + WINDOW + 1, len(counts))
    x = channels[lo:hi]
    y = counts[lo:hi]
    b_guess = np.median(y)                              # background guess
    p0 = [y.max() - b_guess, rough_ch, 4.0, b_guess, 0.0]
    err = np.sqrt(np.maximum(y, 1))                     # Poisson: sigma = sqrt(N)
    popt, pcov = curve_fit(peak_model, x, y, p0=p0, sigma=err, absolute_sigma=True)
    return popt, np.sqrt(np.diag(pcov))


def line(ch, offset, gain):
    """Calibration line: energy (keV) from channel."""
    return offset + gain * ch


def calibrate(centroids, cent_err, energies):
    """
    Fit E = offset + gain*channel, using the centroid uncertainties as weights.

    cent_err is in channels but the fit is in keV, so convert: sigma_E = gain * cent_err.
    We do not know gain yet, so: pass 1 (unweighted) estimates it, pass 2 uses it.
    Returns (offset, gain), their uncertainties, residuals (keV), and chi2/dof.
    """
    popt0, _ = curve_fit(line, centroids, energies, p0=[0.0, 1.0])
    sigma_E = popt0[1] * cent_err
    popt, pcov = curve_fit(line, centroids, energies, p0=popt0,
                           sigma=sigma_E, absolute_sigma=True)
    residuals = energies - line(centroids, *popt)
    chi2_per_dof = np.sum((residuals / sigma_E) ** 2) / (len(energies) - 2)
    return popt, np.sqrt(np.diag(pcov)), residuals, chi2_per_dof


if __name__ == "__main__":
    # ---- make the fake data (Step 1), then keep only channels + counts
    channels = np.arange(s1.N_CH)
    energy_truth = s1.channel_to_energy(channels)       # ONLY for the final comparison
    expected = s1.expected_spectrum(energy_truth)
    rng = np.random.default_rng(42)
    observed = rng.poisson(expected)

    # ---- 1. rough peak finding
    rough, _ = find_peaks(observed, prominence=100)
    print("rough peak channels:", rough)
    assert len(rough) == 4, "expected 4 peaks; adjust prominence"

    # ---- 2. precise centroids
    centroids, cent_err = [], []
    print("\nGaussian fits (channel space):")
    for r in rough:
        p, e = fit_peak(channels, observed, r)
        centroids.append(p[1])
        cent_err.append(e[1])
        print(f"  centroid = {p[1]:8.2f} +/- {e[1]:.2f} ch,  sigma = {p[2]:.2f} ch")
    centroids = np.array(centroids)
    cent_err = np.array(cent_err)

    # ---- 3 + 4. calibrate with all four peaks, then without K-40
    for label, n in [("all four peaks", 4), ("without K-40", 3)]:
        (off, gain), (off_e, gain_e), res, chi2 = calibrate(
            centroids[:n], cent_err[:n], KNOWN_ENERGIES[:n])
        print(f"\nCalibration, {label}:")
        print(f"  offset = {off:7.3f} +/- {off_e:.3f} keV   (true {s1.OFFSET})")
        print(f"  gain   = {gain:7.5f} +/- {gain_e:.5f} keV/ch (true {s1.GAIN})")
        print("  residuals (keV):", np.round(res, 3))
        print(f"  chi2 per degree of freedom = {chi2:.2f}  (about 1 if error bars are honest)")

    # ---- plot (all-four calibration)
    (off, gain), _, res, _ = calibrate(centroids, cent_err, KNOWN_ENERGIES)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].plot(centroids, KNOWN_ENERGIES, "o", label="peaks")
    xs = np.linspace(0, s1.N_CH, 100)
    ax[0].plot(xs, line(xs, off, gain), "-", label="fitted line")
    ax[0].set_xlabel("Channel")
    ax[0].set_ylabel("Energy (keV)")
    ax[0].set_title("Calibration line")
    ax[0].legend()
    ax[1].axhline(0, color="gray", lw=0.8)
    ax[1].plot(KNOWN_ENERGIES, res, "o")
    ax[1].set_xlabel("Energy (keV)")
    ax[1].set_ylabel("Residual (keV)")
    ax[1].set_title("Residuals (should be small and patternless)")
    plt.tight_layout()
    plt.savefig("step2_calibration.png", dpi=130)
    print("\nsaved step2_calibration.png")
