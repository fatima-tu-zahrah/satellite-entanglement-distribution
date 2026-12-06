# Satellite Entanglement Distribution Simulator

A Python simulator for **distributing entangled photon pairs from a satellite to two distant ground stations**, and using them for a **Bell test** and **entanglement-based quantum key distribution (E91 / BBM92)**.

A source on the satellite creates pairs of polarisation-entangled photons. One photon of each pair is beamed down to station A and the other to station B, so two places more than a thousand kilometres apart share entanglement directly. This is the dual-downlink scheme demonstrated by the Micius satellite in 2017.

## What it models

1. **Two-station pass geometry**: elevation and distance to both stations, and the window when both can see the satellite at once
2. **Dual optical downlink**: diffraction, pointing jitter, atmosphere and receiver losses for each link
3. **Coincidence counting**: true pair detections vs accidental coincidences from background light and dark counts
4. **Bell test**: CHSH value S over the pass. S > 2 proves the entanglement survived the trip.
5. **BBM92 secure key rate** from the shared entangled pairs
6. **E91 protocol, photon by photon**, including an intercept-resend eavesdropper caught by the Bell test

## Results

Default settings: 500 km orbit, ground stations 1203 km apart, 5.9 million pairs/s source, 1.2 m ground telescopes, 10° elevation mask.

![Entanglement pass](results/entanglement_pass.png)

| Quantity | This model | Micius, 2017 |
|---|---|---|
| Summed link length | 1600 – 2327 km | 1600 – 2400 km |
| Shared visibility window | 273 s | ~275 s |
| Two-downlink loss | 65 – 74 dB | 64 – 82 dB |
| Detected pairs | 0.3 – 1.9 per second | ~1 per second |
| CHSH value S | 2.38 – 2.54 | 2.37 ± 0.09 |
| Entangled pairs per pass | ~380 | - |
| Secure key per pass (asymptotic) | ~60 bits | - |

The two links trade off: as the satellite moves from A toward B, link A gets worse and link B gets better, so the **total loss stays almost flat** through the middle of the pass.

**Bell test and eavesdropping.** In E91, Alice and Bob use some of their measurements to compute the CHSH value. If Eve intercepts and re-sends photons, the entanglement is destroyed. S falls below the classical limit of 2 and the key error rate jumps to around 25–30 %.

![E91 eavesdropper](results/e91_eavesdropper.png)

**How far apart can the stations be?** The farther apart they are, the lower the satellite sits in each station's sky, and the shorter the time both can see it. Beyond ~2600 km no secure key is left from a 500 km orbit.

![Separation sweep](results/separation_sweep.png)

## How it works

**Coincidences.** With pair rate R and link transmittances η<sub>A</sub>, η<sub>B</sub>:

- True coincidences: C<sub>true</sub> = R · η<sub>A</sub> · η<sub>B</sub>
- Accidentals: C<sub>acc</sub> = S<sub>A</sub> · S<sub>B</sub> · τ, where S = R·η + background are the single-photon count rates and τ is the coincidence window

Loss enters **twice** (η<sub>A</sub>·η<sub>B</sub>), which is why dual-downlink losses are 60–80 dB, much more than a single downlink.

**Error rate and Bell value.** QBER E = (e<sub>0</sub>·C<sub>true</sub> + ½·C<sub>acc</sub>) / (C<sub>true</sub> + C<sub>acc</sub>), visibility V = 1 − 2E, and for a noisy (Werner) state S = 2√2 · V.

**Key rate (BBM92, asymptotic).** R<sub>key</sub> = q · C · [1 − f·h(E) − h(E)], where h is the binary entropy.

**E91 angles.** Alice measures at 0°, 22.5°, 45°; Bob at 22.5°, 45°, 67.5°. Matching angles give key bits. The combinations (0°, 45°) × (22.5°, 67.5°) give S = E(0,22.5) − E(0,67.5) + E(45,22.5) + E(45,67.5), with correlation E(a,b) = V·cos 2(a−b).

## Run it

```bash
pip install -r requirements.txt
python simulate_pass.py                    # stations 1200 km apart
python simulate_pass.py --separation 2000  # try a longer baseline
python e91_demo.py
```

Plots are saved in `results/`. Link, source and detector parameters are in `entsat/channel.py` and `entsat/link.py`.

## Project structure

```
entsat/
  geometry.py   satellite pass over two ground stations
  channel.py    optical downlink losses
  link.py       coincidences, QBER, CHSH value, BBM92 key rate
  e91.py        photon-by-photon E91 Monte Carlo with optional eavesdropper
simulate_pass.py   full pass + station separation sweep
e91_demo.py        Bell test vs eavesdropper
```

## Limitations

- Stations lie under the satellite's ground track, the Earth doesn't rotate during the pass, clear night sky
- No multi-pair emission from the source, no turbulence beyond pointing jitter
- Asymptotic key rate (no finite-key effects). With only a few hundred pairs per pass, a real system needs finite-key analysis and would extract much less, or nothing, from a single pass.
- Model parameters were tuned to land near the published Micius numbers. They are not the satellite's actual specifications.

## References

- A. K. Ekert, *Quantum cryptography based on Bell's theorem*, Phys. Rev. Lett. 67, 661 (1991)
- C. H. Bennett, G. Brassard and N. D. Mermin, *Quantum cryptography without Bell's theorem*, Phys. Rev. Lett. 68, 557 (1992)
- J. F. Clauser, M. A. Horne, A. Shimony and R. A. Holt, *Proposed experiment to test local hidden-variable theories*, Phys. Rev. Lett. 23, 880 (1969)
- J. Yin et al., *Satellite-based entanglement distribution over 1200 kilometers*, Science 356, 1140–1144 (2017)

## Author

Fatima Tu Zahra, Electrical Engineering undergrad
