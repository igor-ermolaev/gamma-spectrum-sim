"""
Step 1: simulate a gamma-ray spectrum.

Idea: build the PHYSICS in keV (we know the true line energies), then
express it as counts per CHANNEL, which is what a real detector reports.

Units used throughout (every variable has one):
    channels  - dimensionless integers 0..n_ch-1
    energy    - keV, the energy at the CENTER of each channel
    area      - counts (total counts in a peak)
    sigma     - keV
    fwhm      - keV
    gain      - keV per channel
    offset    - keV (energy of channel 0)
"""
import numpy as np
import matplotlib.pyplot as plt

# ---------------------------------------------------------------- settings
N_CH = 2048        # number of channels (dimensionless)
GAIN = 0.8         # keV per channel
OFFSET = 5.0       # keV, energy of channel 0

# Resolution model: FWHM(E) = FWHM_K * sqrt(E)   (E in keV, FWHM in keV)
# Chosen so that FWHM = 6.0 keV at 661.657 keV.
FWHM_K = 6.0 / np.sqrt(661.657)

# Background: B0 * exp(-E / E_SCALE), in counts per channel
B0 = 200.0         # counts/channel at E = 0
E_SCALE = 600.0    # keV

# Peaks: (name, true energy in keV, true area in counts)
# Energies: Cs-137 and Co-60 confirmed on NNDC NuDat 3.0 (accessed 2026-12-21).
# K-40 (1460.820 keV) is NOT yet confirmed.
PEAKS = [
    ("Cs-137", 661.657, 6000),
    ("Co-60a", 1173.228, 5000),
    ("Co-60b", 1332.492, 4500),
    ("K-40",   1460.820, 3000),
]


# --------------------------------------------------------------- functions
def channel_to_energy(channels, gain=GAIN, offset=OFFSET):
    """Convert channel numbers to energy in keV: E = offset + gain * channel."""
    return offset + gain * channels


def fwhm_of_energy(E):
    """Detector resolution (keV) at energy E (keV). Grows like sqrt(E)."""
    return FWHM_K * np.sqrt(E)


def gaussian_counts(E, area, E0, sigma, gain=GAIN):
    """
    Expected counts in each channel from one Gaussian peak.

    pdf is counts-per-keV per unit area (integrates to 1 over keV).
    Multiplying by `gain` (keV/channel) converts it to per-channel.
    """
    pdf = np.exp(-(E - E0) ** 2 / (2 * sigma ** 2)) / (sigma * np.sqrt(2 * np.pi))
    return area * pdf * gain


def background(E):
    """Smooth exponential background, counts per channel."""
    return B0 * np.exp(-E / E_SCALE)


def expected_spectrum(E):
    """Noise-free expected counts per channel: background + all peaks."""
    total = background(E)
    for name, E0, area in PEAKS:
        sigma = fwhm_of_energy(E0) / 2.355     # FWHM = 2.355 * sigma
        total = total + gaussian_counts(E, area, E0, sigma)
    return total


# -------------------------------------------------------------------- main
if __name__ == "__main__":
    channels = np.arange(N_CH)
    energy = channel_to_energy(channels)
    print("first 3 energies:", energy[:3])
    print("last 3 energies: ", energy[-3:])

    expected = expected_spectrum(energy)

    rng = np.random.default_rng(42)
    observed = rng.poisson(expected)

    # ---- check 1: each peak, summed noise-free, recovers its area
    print("\nCheck 1: sum of one noise-free peak vs true area")
    for name, E0, area in PEAKS:
        sigma = fwhm_of_energy(E0) / 2.355
        s = gaussian_counts(energy, area, E0, sigma).sum()
        print(f"  {name}: sum = {s:9.2f}   true area = {area}")

    # ---- check 2: peak apex sits at the line energy (within half a channel)
    print("\nCheck 2: apex of the noise-free spectrum near each line")
    for name, E0, area in PEAKS:
        win = (energy > E0 - 15) & (energy < E0 + 15)
        apex_E = energy[win][np.argmax(expected[win])]
        print(f"  {name}: true {E0:8.3f} keV, apex {apex_E:8.3f} keV, "
              f"diff {apex_E - E0:+.3f} keV (channel width = {GAIN} keV)")

    # ---- check 3: Poisson scatter is about sqrt(N)
    print("\nCheck 3: Poisson scatter in a channel with 100 expected counts")
    draws = rng.poisson(100, size=10_000)
    print(f"  mean = {draws.mean():.2f}, std = {draws.std():.2f}  (expect ~10)")

    # ---- plot
    fig, ax = plt.subplots(2, 1, figsize=(10, 8))
    ax[0].plot(energy, observed, lw=0.6, label="observed (Poisson noise)")
    ax[0].plot(energy, expected, "r", lw=1, label="expected (noise-free)")
    ax[0].set_xlabel("Energy (keV)")
    ax[0].set_ylabel("Counts per channel")
    ax[0].set_title("Simulated gamma spectrum")
    ax[0].legend()
    for name, E0, area in PEAKS:
        ax[0].axvline(E0, color="gray", ls=":", lw=0.8)

    ax[1].semilogy(energy, observed + 0.1, lw=0.6)
    ax[1].semilogy(energy, expected, "r", lw=1)
    ax[1].set_xlabel("Energy (keV)")
    ax[1].set_ylabel("Counts per channel (log)")
    ax[1].set_title("Same spectrum, log scale")
    plt.tight_layout()
    plt.savefig("step1_spectrum.png", dpi=130)
    print("\nsaved step1_spectrum.png")
