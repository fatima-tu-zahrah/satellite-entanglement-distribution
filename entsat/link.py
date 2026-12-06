"""Coincidences, QBER, Bell (CHSH) value and BBM92 key rate for a dual downlink.

The satellite carries an entangled-photon source producing `pair_rate`
pairs per second. One photon of each pair goes to station A, the other to B.

True coincidences : C_true = pair_rate * eta_A * eta_B
Singles at A / B  : S = pair_rate * eta + background
Accidentals       : C_acc  = S_A * S_B * tau        (tau = coincidence window)

Accidental coincidences are uncorrelated, so they add 50 % errors and
lower the visibility of the entangled state.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class EntangledSource:
    pair_rate: float = 5.9e6       # pairs per second (Micius-class source)
    background_a: float = 1000.0   # dark + background counts per second at A
    background_b: float = 1000.0
    window: float = 2.5e-9         # coincidence time window (s)
    e_intrinsic: float = 0.04      # source imperfection + polarisation drift
    f_ec: float = 1.16             # error-correction inefficiency
    q_sift: float = 0.5            # BBM92 basis sifting


def h2(x):
    x = np.clip(x, 1e-12, 1 - 1e-12)
    return -x * np.log2(x) - (1 - x) * np.log2(1 - x)


def dual_downlink(eta_a, eta_b, s: EntangledSource = EntangledSource()):
    eta_a, eta_b = np.asarray(eta_a, float), np.asarray(eta_b, float)
    c_true = s.pair_rate * eta_a * eta_b
    singles_a = s.pair_rate * eta_a + s.background_a
    singles_b = s.pair_rate * eta_b + s.background_b
    c_acc = singles_a * singles_b * s.window
    c_tot = c_true + c_acc

    qber = (s.e_intrinsic * c_true + 0.5 * c_acc) / c_tot
    visibility = 1 - 2 * qber
    chsh = 2 * np.sqrt(2) * visibility             # Werner-state CHSH value

    # BBM92 asymptotic key: error correction + privacy amplification
    key_rate = s.q_sift * c_tot * (1 - s.f_ec * h2(qber) - h2(qber))
    return dict(c_true=c_true, c_acc=c_acc, c_tot=c_tot, qber=qber,
                chsh=chsh, key_rate=np.maximum(key_rate, 0.0))
