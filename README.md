# Satellite Entanglement Distribution Simulator

This project simulates a satellite that sends entangled photon pairs to two ground stations far apart. One photon of each pair goes to station A and the other goes to station B. The stations use the pairs for a Bell test and for entanglement-based quantum key distribution (E91 and BBM92). The Micius satellite showed this over 1,200 km in 2017.

![Overview of entanglement distribution](docs/images/overview.svg)

## What it does

1. Finds the time when both stations can see the satellite.
2. Calculates the loss of each of the two downlinks.
3. Counts true photon pairs and false pairs caused by background light and detector noise.
4. Calculates the Bell (CHSH) value S. A value above 2 proves that the entanglement survived.
5. Calculates the secure key rate with BBM92.
6. Runs the E91 protocol photon by photon, with and without an eavesdropper.

## Results

Settings: 500 km orbit, stations 1,203 km apart, 5.9 million pairs per second, 1.2 m telescopes, 10° minimum elevation.

| Quantity | This model | Micius (2017) |
|---|---|---|
| Total length of both links | 1,600 to 2,327 km | 1,600 to 2,400 km |
| Time both stations see the satellite | 273 s | about 275 s |
| Total loss of both links | 65 to 74 dB | 64 to 82 dB |
| Detected pairs | 0.3 to 1.9 per second | about 1 per second |
| Bell value S | 2.38 to 2.54 | 2.37 ± 0.09 |
| Entangled pairs per pass | 377 | not reported |
| Secure key per pass (asymptotic) | 64 bits | not reported |

**Figure 1.** Geometry, loss, pair rate and Bell value during one pass. As the satellite moves from A to B, link A gets worse and link B gets better, so the total loss stays almost constant in the middle of the pass.

![Entanglement pass](results/entanglement_pass.png)

**Figure 2.** Bell test with and without an eavesdropper. The eavesdropper destroys the entanglement, so S falls below 2 and the error rate rises to about 29 %.

![E91 eavesdropper test](results/e91_eavesdropper.png)

| Case | Bell value S | Error rate | Decision |
|---|---|---|---|
| No eavesdropper | 2.38 | 7.9 % | Keep the key |
| Intercept-resend eavesdropper | 1.19 | 29.2 % | Abort |

**Figure 3.** Effect of the distance between the stations. Stations farther apart see the satellite lower in the sky and for a shorter time. Beyond about 2,600 km, a 500 km orbit gives no secure key.

![Station separation sweep](results/separation_sweep.png)

## Method

**Photon pairs.** With pair rate R and link transmittances η<sub>A</sub> and η<sub>B</sub>:

- True pairs: C<sub>true</sub> = R · η<sub>A</sub> · η<sub>B</sub>
- False pairs: C<sub>acc</sub> = S<sub>A</sub> · S<sub>B</sub> · τ, where S<sub>A</sub> and S<sub>B</sub> are the single-photon count rates and τ is the timing window

The loss appears twice (η<sub>A</sub> · η<sub>B</sub>). This is why the total loss is 60 to 80 dB.

**Error rate and Bell value.** E = (e<sub>0</sub>C<sub>true</sub> + ½C<sub>acc</sub>) / (C<sub>true</sub> + C<sub>acc</sub>), visibility V = 1 − 2E, and S = 2√2 · V.

**Key rate (BBM92).** R<sub>key</sub> = q · C · [1 − f·h(E) − h(E)], where h is the binary entropy.

**E91 angles.** Station A measures at 0°, 22.5° and 45°. Station B measures at 22.5°, 45° and 67.5°. Equal angles give key bits. The other combinations give S.

## How to run

```bash
pip install -r requirements.txt
python simulate_pass.py                    # stations 1,200 km apart
python simulate_pass.py --separation 2000  # stations 2,000 km apart
python e91_demo.py
```

The figures are saved in `results/`. Settings are in `entsat/channel.py` and `entsat/link.py`.

## Files

| File | Purpose |
|---|---|
| `entsat/geometry.py` | Satellite pass over two stations |
| `entsat/channel.py` | Optical downlink loss |
| `entsat/link.py` | Photon pairs, error rate, Bell value, key rate |
| `entsat/e91.py` | Photon-by-photon E91 with an optional eavesdropper |
| `simulate_pass.py` | Full pass and separation sweep |
| `e91_demo.py` | Bell test and eavesdropper test |

## Limitations

- Stations lie under the satellite path, Earth rotation is ignored, clear night sky.
- The source never emits more than one pair at a time, and turbulence is modelled only as pointing error.
- The key rate is asymptotic. With a few hundred pairs per pass, a real system needs a finite-key analysis and would get much less key.
- The settings were chosen to match the published Micius results. They are not the real satellite specifications.

## References

1. A. K. Ekert, *Quantum cryptography based on Bell's theorem*, Phys. Rev. Lett. 67, 661 (1991).
2. C. H. Bennett, G. Brassard and N. D. Mermin, *Quantum cryptography without Bell's theorem*, Phys. Rev. Lett. 68, 557 (1992).
3. J. F. Clauser, M. A. Horne, A. Shimony and R. A. Holt, *Proposed experiment to test local hidden-variable theories*, Phys. Rev. Lett. 23, 880 (1969).
4. J. Yin et al., *Satellite-based entanglement distribution over 1200 kilometers*, Science 356, 1140–1144 (2017).

## Author

Fatima Tu Zahra, Electrical Engineering undergraduate, Namal University.
