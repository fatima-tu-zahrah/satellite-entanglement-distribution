"""Simulate one satellite pass distributing entangled photons to two ground stations.

Run:  python simulate_pass.py --separation 1200 --altitude 500
"""
import argparse
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from entsat import dual_station_pass, Downlink, to_db, EntangledSource, dual_downlink


def run_pass(altitude_km, separation_km, min_elev, link, src):
    out = dual_station_pass(altitude_km * 1e3, separation_km * 1e3, min_elev)
    if out is None:
        return None
    t, ra, ea, rb, eb = out
    eta_a, eta_b = link.transmittance(ra, ea), link.transmittance(rb, eb)
    res = dual_downlink(eta_a, eta_b, src)
    res.update(t=t, ra=ra, rb=rb, ea=ea, eb=eb,
               loss_a=to_db(eta_a), loss_b=to_db(eta_b))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--altitude", type=float, default=500, help="orbit altitude (km)")
    ap.add_argument("--separation", type=float, default=1200, help="distance between ground stations (km)")
    ap.add_argument("--min-elev", type=float, default=10, help="elevation mask (deg)")
    ap.add_argument("--out", default="results")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    link, src = Downlink(), EntangledSource()
    r = run_pass(args.altitude, args.separation, args.min_elev, link, src)
    if r is None:
        print("The stations are too far apart to see the satellite at the same time.")
        return

    t = r["t"]
    total_loss = r["loss_a"] + r["loss_b"]
    pairs = np.trapezoid(r["c_tot"], t)
    key = np.trapezoid(r["key_rate"], t)

    print(f"Stations {args.separation:.0f} km apart, satellite at {args.altitude:.0f} km")
    print(f"Shared visibility window : {t[-1]-t[0]:.0f} s")
    print(f"Summed link length       : {(r['ra']+r['rb']).min()/1e3:.0f} - {(r['ra']+r['rb']).max()/1e3:.0f} km")
    print(f"Two-downlink loss        : {total_loss.min():.1f} - {total_loss.max():.1f} dB")
    print(f"Coincidence rate         : {r['c_tot'].min():.2f} - {r['c_tot'].max():.2f} pairs/s")
    print(f"QBER                     : {100*r['qber'].min():.1f} - {100*r['qber'].max():.1f} %")
    print(f"CHSH value S             : {r['chsh'].min():.2f} - {r['chsh'].max():.2f}  (classical limit 2)")
    print(f"Entangled pairs per pass : {pairs:.0f}")
    print(f"Secure key per pass      : {key:.0f} bits (asymptotic BBM92)")

    tm = t / 60
    fig, ax = plt.subplots(2, 2, figsize=(11, 7))
    ax[0, 0].plot(tm, r["ea"], label="Station A", color="#1d4ed8")
    ax[0, 0].plot(tm, r["eb"], label="Station B", color="#c2410c")
    ax[0, 0].set(title="Elevation seen from each station", xlabel="Time (min)", ylabel="Elevation (deg)")
    ax[0, 0].legend()
    ax[0, 1].plot(tm, r["loss_a"], label="Link A", color="#1d4ed8")
    ax[0, 1].plot(tm, r["loss_b"], label="Link B", color="#c2410c")
    ax[0, 1].plot(tm, total_loss, label="Two-downlink total", color="#111827", lw=2)
    ax[0, 1].set(title="Channel loss", xlabel="Time (min)", ylabel="Loss (dB)")
    ax[0, 1].invert_yaxis()
    ax[0, 1].legend()
    ax[1, 0].plot(tm, r["c_true"], label="True coincidences", color="#0d9488")
    ax[1, 0].plot(tm, r["c_acc"], label="Accidental coincidences", color="#9ca3af")
    ax[1, 0].set(title=f"Entangled pairs detected ({pairs:.0f} per pass)", xlabel="Time (min)",
                 ylabel="Rate (pairs/s)", yscale="log")
    ax[1, 0].legend()
    ax[1, 1].plot(tm, r["chsh"], color="#7c3aed")
    ax[1, 1].axhline(2, color="#ef4444", ls="--", label="Classical limit (S = 2)")
    ax[1, 1].axhline(2 * np.sqrt(2), color="#9ca3af", ls=":", label="Quantum maximum (2.83)")
    ax[1, 1].set(title="Bell test: CHSH value", xlabel="Time (min)", ylabel="S", ylim=(1.8, 2.95))
    ax[1, 1].legend(loc="lower center")
    for a in ax.flat:
        a.grid(alpha=0.3)
    fig.suptitle(f"Satellite entanglement distribution: stations {args.separation:.0f} km apart, "
                 f"{args.altitude:.0f} km orbit")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "entanglement_pass.png"), dpi=130)

    # how far apart can the stations be?
    seps = np.arange(200, 3001, 100)
    pairs_s, key_s = [], []
    for sp in seps:
        rr = run_pass(args.altitude, sp, args.min_elev, link, src)
        pairs_s.append(np.trapezoid(rr["c_tot"], rr["t"]) if rr else 0)
        key_s.append(np.trapezoid(rr["key_rate"], rr["t"]) if rr else 0)
    fig, ax = plt.subplots(figsize=(6.8, 4))
    ax.plot(seps, pairs_s, "o-", color="#0d9488", label="Entangled pairs detected")
    ax.plot(seps, key_s, "s-", color="#7c3aed", label="Secure key bits")
    ax.set(title=f"Per pass vs ground-station separation ({args.altitude:.0f} km orbit)",
           xlabel="Distance between stations (km)", ylabel="Per pass", yscale="log")
    ax.legend()
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "separation_sweep.png"), dpi=130)


if __name__ == "__main__":
    main()
