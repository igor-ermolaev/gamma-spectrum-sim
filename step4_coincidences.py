"""
Step 4: coincidences between two detectors.

A "match" is one hit in detector 1 and one in detector 2, at most TAU apart.
Two things make matches:
  - real pairs:   one decay sends a gamma into each detector
  - chance pairs: unrelated hits that happen to land close together

Part A, no source: every match is chance, so we can test the formula
    chance rate = 2 * tau * R1 * R2
Why it should hold: each hit in detector 1 is matched by anything in detector 2
from tau before it to tau after it, a stretch 2*tau long. Detector 2 fires
R2 * 2*tau times in that stretch on average, and this happens R1 times a second.

Part B, with a source: use the formula, now tested, to subtract the chance
matches, and see whether we get back the real pairs we put in.

Part C, choosing the window: double the timing blur and see which windows still
catch the real pairs. Too narrow misses real pairs. Too wide lets in more chance
matches, and subtracting them leaves their random noise behind.

Units: times and tau in seconds (printed in ns), rates in hits per second.
"""
import numpy as np
import matplotlib.pyplot as plt

NS = 1e-9
T = 100.0                   # length of each simulated run (s)
SEED = 4

# Part A
TAUS = np.array([25, 50, 100, 200, 400]) * NS   # windows to try
RATES = [(2500, 2500), (5000, 5000), (10000, 10000), (5000, 20000), (20000, 20000)]
TAU_0, RATE_0 = 100 * NS, 10000                 # kept fixed while the other changes

# Part B
RUNS = 10                   # average over this many runs, so one unlucky run matters less
DECAYS = 20000              # decays per second, each sending out 2 gammas
EFF = 0.03                  # chance that a gamma is seen by a given detector
RANDOM = 8800               # unrelated hits per second in each detector
BLUR = 5 * NS               # timing error of each detector (standard deviation)
WINDOWS = np.array([5, 10, 20, 40, 50, 100, 200, 400]) * NS
CHOSEN = 40 * NS            # catches nearly every real pair even if the blur doubles


def random_hits(rng, rate):
    """Hits at random times: a Poisson number of them, spread evenly over the run."""
    return rng.uniform(0, T, rng.poisson(rate * T))


def count_matches(t1, t2, tau):
    """Number of (detector 1, detector 2) hit pairs at most tau apart."""
    t1, t2 = np.sort(t1), np.sort(t2)
    return int(np.sum(np.searchsorted(t2, t1 + tau, side="right")
                      - np.searchsorted(t2, t1 - tau, side="left")))


def source_hits(rng, blur=BLUR):
    """
    Hits from the source. Each of the 2 gammas from a decay goes to detector 1
    (chance EFF), detector 2 (chance EFF), or is missed.
    Returns hit times in each detector and the number of real pairs.
    """
    decay = random_hits(rng, DECAYS)
    where = rng.choice([1, 2, 0], p=[EFF, EFF, 1 - 2 * EFF], size=(2, len(decay)))
    hits = [np.concatenate([decay[where[g] == d] for g in (0, 1)]) for d in (1, 2)]
    hits = [h + rng.normal(0, blur, len(h)) for h in hits]      # timing blur
    n_pairs = int(np.sum((where[0] != where[1]) & (where[0] > 0) & (where[1] > 0)))
    return hits[0], hits[1], n_pairs


def source_runs(rng, blur=BLUR):
    """
    Average RUNS runs with the source on. Returns, per run: all matches and the
    formula's chance matches for each window, the real pairs put in, and the
    hit times of the last run (for the plot).
    """
    total, formula, n_real = np.zeros(len(WINDOWS)), np.zeros(len(WINDOWS)), 0
    for _ in range(RUNS):
        s1, s2, pairs = source_hits(rng, blur)
        t1 = np.concatenate([s1, random_hits(rng, RANDOM)])
        t2 = np.concatenate([s2, random_hits(rng, RANDOM)])
        R1, R2 = len(t1) / T, len(t2) / T       # measured, as in a real lab
        total += [count_matches(t1, t2, w) / RUNS for w in WINDOWS]
        formula += 2 * WINDOWS * R1 * R2 * T / RUNS
        n_real += pairs / RUNS
    return total, formula, n_real, t1, t2


def time_differences(t1, t2, reach):
    """All t2 - t1 values up to `reach` apart (for the plot)."""
    t2 = np.sort(t2)
    lo, hi = np.searchsorted(t2, t1 - reach), np.searchsorted(t2, t1 + reach)
    return np.concatenate([t2[a:b] - t for t, a, b in zip(t1, lo, hi) if b > a])


# -------------------------------------------------------------------- main
if __name__ == "__main__":
    rng = np.random.default_rng(SEED)

    # ---- Part A: no source. A new run for every line, so the lines are independent.
    print("Part A: no source, so every match is chance")
    print(f"{'tau (ns)':>8} {'R1 (/s)':>8} {'R2 (/s)':>8} {'matches':>8} {'formula':>8} {'off by':>12}")
    chance = {}
    settings = [(tau, RATE_0, RATE_0) for tau in TAUS] + [(TAU_0, *r) for r in RATES]
    for tau, R1, R2 in dict.fromkeys(settings):
        n = count_matches(random_hits(rng, R1), random_hits(rng, R2), tau)
        formula = 2 * tau * R1 * R2 * T
        chance[tau, R1, R2] = n
        print(f"{tau / NS:8.0f} {R1:8d} {R2:8d} {n:8d} {formula:8.0f} "
              f"{(n - formula) / np.sqrt(formula):+6.1f} sigma")

    # ---- Part B: source on, averaged over several runs
    total, formula, n_real, t1, t2 = source_runs(rng)
    left = total - formula
    error = np.sqrt(total / RUNS)               # sqrt(N) noise, averaged over the runs
    print(f"\nPart B: source on, average of {RUNS} runs, real pairs put in: {n_real:.0f} per run")
    print(f"{'tau (ns)':>8} {'matches':>8} {'chance (formula)':>17} {'left over':>10} {'+/-':>5}")
    for w, n, c, k, e in zip(WINDOWS, total, formula, left, error):
        print(f"{w / NS:8.0f} {n:8.0f} {c:17.0f} {k:10.0f} {e:5.0f}")

    # ---- Part C: which window survives twice the blur?
    total2, formula2, n_real2, _, _ = source_runs(rng, 2 * BLUR)
    print("\nPart C: share of real pairs caught, after subtracting chance")
    print(f"{'tau (ns)':>8} {'5 ns blur':>10} {'10 ns blur':>11}")
    for w, a, b in zip(WINDOWS, left / n_real, (total2 - formula2) / n_real2):
        print(f"{w / NS:8.0f} {100 * a:9.1f}% {100 * b:10.1f}%" + ("   <- chosen" if w == CHOSEN else ""))

    # ---- plots
    BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#0b0b0b", "#898781"
    fig, ax = plt.subplots(2, 2, figsize=(11, 8))
    dots = dict(fmt="o", ms=8, color=BLUE, label="simulation")

    n = np.array([chance[tau, RATE_0, RATE_0] for tau in TAUS])
    x = np.linspace(0, 420, 100)
    ax[0, 0].plot(x, 2 * x * NS * RATE_0 ** 2, color=INK, lw=2, label="formula 2τR₁R₂")
    ax[0, 0].errorbar(TAUS / NS, n / T, np.sqrt(n) / T, **dots)
    ax[0, 0].set_xlabel("Window τ (ns)")
    ax[0, 0].set_title("No source: wider window, more chance matches")

    same = [r for r, r2 in RATES if r == r2]
    n = np.array([chance[TAU_0, r, r] for r in same])
    x = np.linspace(0, 21000, 100)
    ax[0, 1].plot(x, 2 * TAU_0 * x ** 2, color=INK, lw=2, label="formula 2τR₁R₂")
    ax[0, 1].errorbar(same, n / T, np.sqrt(n) / T, **dots)
    ax[0, 1].set_xlabel("Hits per second in each detector")
    ax[0, 1].set_title("No source: double both rates, 4 times the matches")
    for a in ax[0]:
        a.set_ylabel("Chance matches per second")
        a.legend(frameon=False, loc="upper left")

    ax[1, 0].hist(time_differences(t1, t2, 100 * NS) / NS, bins=np.arange(-100, 101, 4), color=BLUE)
    ax[1, 0].set_ylim(0, 1000)
    floor = len(t1) * len(t2) / T * 4 * NS
    ax[1, 0].axhline(floor, color=INK, lw=2, label="chance level from the formula")
    ax[1, 0].set_xlabel("Time between the two hits (ns)")
    ax[1, 0].set_ylabel("Matches per 4 ns")
    ax[1, 0].set_title("Source on, one run: real pairs on a flat chance level")
    ax[1, 0].legend(frameon=False, loc="upper left")

    ax[1, 1].axhline(n_real, color=MUTED, lw=1, zorder=0)
    ax[1, 1].text(400, n_real * 0.9, "gray line: real pairs put in", color="#52514e", ha="right", va="top")
    ax[1, 1].errorbar(WINDOWS / NS, total, error, fmt="o-", ms=8, lw=2, color=BLUE,
                      label="all matches")
    ax[1, 1].errorbar(WINDOWS / NS, left, error, fmt="s-", ms=8, lw=2, color=ORANGE,
                      label="after subtracting chance")
    ax[1, 1].axvline(CHOSEN / NS, color=MUTED, lw=1, ls=":", zorder=0)
    ax[1, 1].text(CHOSEN / NS + 6, 600, "chosen window: 40 ns", color="#52514e")
    ax[1, 1].set_ylim(0, None)
    ax[1, 1].set_xlabel("Window τ (ns)")
    ax[1, 1].set_ylabel("Matches per run")
    ax[1, 1].set_title("Source on: subtracting chance recovers the real pairs")
    ax[1, 1].legend(frameon=False, loc="upper left")
    for a in ax.flat:
        a.spines[["top", "right"]].set_visible(False)
        a.spines[["left", "bottom"]].set_color(MUTED)
    plt.tight_layout()
    plt.savefig("step4_coincidences.png", dpi=130)
    print("\nsaved step4_coincidences.png")
