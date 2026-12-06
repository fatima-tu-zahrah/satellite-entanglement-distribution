"""Monte Carlo of the E91 protocol with polarisation-entangled photons.

State: |Phi+> = (|HH> + |VV>)/sqrt(2), mixed with white noise (visibility V).
For analyser angles a and b, the outcome correlation is E(a, b) = V cos(2(a - b)).

Alice measures at 0, 22.5 or 45 degrees; Bob at 22.5, 45 or 67.5 degrees.
 - Rounds with equal angles (22.5/22.5 and 45/45) give the shared key.
 - Rounds with Alice in {0, 45} and Bob in {22.5, 67.5} give the CHSH value
   S = E(0,22.5) - E(0,67.5) + E(45,22.5) + E(45,67.5)   (ideal 2*sqrt(2) = 2.83).

Eve (intercept-resend): she catches Bob's photon, measures it at 0 or 45 degrees
and sends a fresh photon. This breaks the entanglement, S drops to at most 2
(no Bell violation) and the key QBER rises to ~25 %. Either check reveals her.
"""
from dataclasses import dataclass
import numpy as np

ALICE_ANGLES = np.radians([0.0, 22.5, 45.0])
BOB_ANGLES = np.radians([22.5, 45.0, 67.5])


@dataclass
class E91Result:
    pairs: int
    key_bits: int
    qber: float
    chsh: float


def _correlated(ref, corr, rng):
    """Return +-1 outcomes equal to `ref` with probability (1 + corr) / 2."""
    same = rng.random(ref.size) < (1 + corr) / 2
    return np.where(same, ref, -ref)


def run_e91(n_pairs, visibility=0.95, eve=False, seed=None):
    rng = np.random.default_rng(seed)
    ia = rng.integers(0, 3, n_pairs)
    ib = rng.integers(0, 3, n_pairs)
    a, b = ALICE_ANGLES[ia], BOB_ANGLES[ib]

    alice = rng.choice([-1, 1], n_pairs)
    if eve:
        e = rng.choice(np.radians([0.0, 45.0]), n_pairs)
        eve_out = _correlated(alice, visibility * np.cos(2 * (a - e)), rng)
        bob = _correlated(eve_out, np.cos(2 * (e - b)), rng)
    else:
        bob = _correlated(alice, visibility * np.cos(2 * (a - b)), rng)

    # key: matching analyser angles
    key = (np.isclose(a, b))
    qber = np.mean(alice[key] != bob[key])

    # CHSH from the four combinations
    def corr(ai, bi):
        m = (ia == ai) & (ib == bi)
        return np.mean(alice[m] * bob[m])
    s = corr(0, 0) - corr(0, 2) + corr(2, 0) + corr(2, 2)
    return E91Result(n_pairs, int(key.sum()), float(qber), float(s))
