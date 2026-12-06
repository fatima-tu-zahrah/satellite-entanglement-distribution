"""E91 protocol demo: the Bell test exposes an eavesdropper.

Run:  python e91_demo.py
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from entsat import run_e91

N = 300_000
VISIBILITY = 0.84   # roughly what the satellite link above delivers (S ~ 2.4)


def main():
    os.makedirs("results", exist_ok=True)
    honest = run_e91(N, VISIBILITY, eve=False, seed=1)
    attacked = run_e91(N, VISIBILITY, eve=True, seed=1)

    for name, r in [("No eavesdropper", honest), ("Intercept-resend Eve", attacked)]:
        verdict = "entanglement confirmed, keep key" if r.chsh > 2 else "NO Bell violation, abort"
        print(f"{name:22s}: S = {r.chsh:.2f}, key QBER = {100*r.qber:.1f} %, "
              f"key bits = {r.key_bits}  -> {verdict}")

    # S and QBER as the link visibility changes
    vis = np.linspace(0.5, 1.0, 11)
    s_vals = [run_e91(100_000, v, seed=2).chsh for v in vis]
    q_vals = [run_e91(100_000, v, seed=2).qber for v in vis]

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    bars = ax[0].bar(["No eavesdropper", "Intercept-resend Eve"], [honest.chsh, attacked.chsh],
                     color=["#0d9488", "#c2410c"])
    ax[0].axhline(2, color="#ef4444", ls="--", label="Classical limit (S = 2)")
    ax[0].bar_label(bars, fmt="%.2f")
    ax[0].set(title="Bell test catches the eavesdropper", ylabel="CHSH value S", ylim=(0, 3))
    ax[0].legend()
    ax[1].plot(vis, s_vals, "o-", color="#7c3aed", label="CHSH value S")
    ax[1].axhline(2, color="#ef4444", ls="--")
    ax2 = ax[1].twinx()
    ax2.plot(vis, 100 * np.array(q_vals), "s-", color="#c2410c", label="Key QBER (%)")
    ax[1].set(title="Link quality: Bell value and error rate", xlabel="Entanglement visibility V",
              ylabel="S")
    ax2.set_ylabel("QBER (%)")
    lines = ax[1].get_lines()[:1] + ax2.get_lines()
    ax[1].legend(lines, [l.get_label() for l in lines], loc="center right")
    for a in ax:
        a.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("results/e91_eavesdropper.png", dpi=130)


if __name__ == "__main__":
    main()
