"""
Step 5: the four plots for the one-page write-up, in one figure.

Reuses the code and random seeds from Steps 1 to 4, so the numbers match them.
"""
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

import step1_simulate as s1
import step2_calibrate as s2
import step3_validate as s3
import step4_coincidences as s4

BLUE, INK, MUTED = "#2a78d6", "#0b0b0b", "#898781"

if __name__ == "__main__":
    plt.rcParams.update({"font.size": 12, "axes.titlesize": 13})
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.2))

    # ---- (a) Step 1: the simulated spectrum
    channels = np.arange(s1.N_CH)
    energy = s1.channel_to_energy(channels)
    expected = s1.expected_spectrum(energy)
    observed = np.random.default_rng(42).poisson(expected)
    a = ax[0, 0]
    a.plot(energy, observed, color=BLUE, lw=0.7, label="simulated counts")
    a.plot(energy, expected, color=INK, lw=1, label="expected (no noise)")
    for (name, E0, _), label, dx in zip(s1.PEAKS, ["Cs-137", "Co-60", "Co-60", "K-40"], [0, 0, 0, 40]):
        a.text(E0 + dx, expected[np.argmin(abs(energy - E0))] + 45, label, ha="center", fontsize=10)
    a.set_ylim(0, 1000)
    a.set_xlabel("Energy (keV)")
    a.set_ylabel("Counts per channel")
    a.set_title("(a) Simulated spectrum")
    a.legend(frameon=False, fontsize=10)

    # ---- (b) Step 2: calibration residuals
    rough, _ = find_peaks(observed, prominence=100)
    fits = [s2.fit_peak(channels, observed, r) for r in rough]
    cent, err = np.array([p[1] for p, _ in fits]), np.array([e[1] for _, e in fits])
    (offset, gain), (offset_e, gain_e), res, _ = s2.calibrate(cent, err, s2.KNOWN_ENERGIES)
    a = ax[0, 1]
    a.axhline(0, color=INK, lw=1)
    a.errorbar(s2.KNOWN_ENERGIES, res, gain * err, fmt="o", ms=8, color=BLUE, capsize=3)
    a.set_ylim(-0.2, 0.2)
    a.set_xlabel("Energy (keV)")
    a.set_ylabel("Known - fitted energy (keV)")
    a.set_title("(b) Calibration residuals")

    # ---- (c) Step 3: are the error bars honest?
    s3.BACKGROUNDS = {s3.MAIN: s3.BACKGROUNDS[s3.MAIN]}     # only the main result
    out = s3.run()[0]
    true = np.array([area for _, _, area in s1.PEAKS])
    pull = ((out[..., 0] - true) / out[..., 1]).ravel()
    a = ax[1, 0]
    a.hist(pull, bins=np.arange(-4, 4.01, 0.25), density=True, color=BLUE, edgecolor="white",
           label="4,000 fitted peaks")
    z = np.linspace(-4, 4, 200)
    a.plot(z, np.exp(-z ** 2 / 2) / np.sqrt(2 * np.pi), color=INK, lw=2, label="ideal")
    a.set_ylim(0, 0.55)
    a.set_xlabel("(fitted area - true area) / error bar")
    a.set_ylabel("Fraction per unit")
    a.set_title("(c) Error bars on peak areas")
    a.legend(frameon=False, fontsize=10, loc="upper left")

    # ---- (d) Step 4: accidental rate against the formula
    rng = np.random.default_rng(s4.SEED)
    n = np.array([s4.count_matches(s4.random_hits(rng, s4.RATE_0), s4.random_hits(rng, s4.RATE_0), tau)
                  for tau in s4.TAUS])
    a = ax[1, 1]
    x = np.linspace(0, 420, 50)
    a.plot(x, 2 * x * s4.NS * s4.RATE_0 ** 2, color=INK, lw=2, label=r"$2\tau R_1 R_2$")
    a.errorbar(s4.TAUS / s4.NS, n / s4.T, np.sqrt(n) / s4.T, fmt="o", ms=8, color=BLUE, label="simulation")
    a.set_xlabel(r"Window $\tau$ (ns)")
    a.set_ylabel("Accidentals per second")
    a.set_title("(d) Accidental coincidences")
    a.legend(frameon=False, fontsize=10, loc="upper left")

    for a in ax.flat:
        a.spines[["top", "right"]].set_visible(False)
        a.spines[["left", "bottom"]].set_color(MUTED)
    plt.tight_layout()
    plt.savefig("writeup/figure.pdf")
    plt.savefig("writeup/figure.png", dpi=130)

    print(f"calibration: offset {offset:.3f} +/- {offset_e:.3f}, gain {gain:.5f} +/- {gain_e:.5f}, "
          f"largest residual {np.abs(res).max():.3f} keV")
    print(f"within 1 error bar: {100 * np.mean(np.abs(pull) < 1):.1f}%  ({np.isnan(pull).sum()} failed fits)")
    print("accidentals:", n, " formula:", (2 * s4.TAUS * s4.RATE_0 ** 2 * s4.T).round())
    print("saved writeup/figure.pdf and writeup/figure.png")
