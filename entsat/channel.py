"""Optical downlink loss for each satellite-to-ground link.

eta = eta_geo * eta_atm * eta_rx * eta_det
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class Downlink:
    wavelength: float = 810e-9         # m, typical SPDC entangled-photon wavelength
    tx_waist: float = 0.02             # m, beam waist at the satellite telescope
    rx_radius: float = 0.60            # m, ground telescope radius (1.2 m aperture)
    pointing_jitter: float = 2.0e-6    # rad RMS
    zenith_transmission: float = 0.75  # clear night sky at zenith
    eta_rx_optics: float = 0.30        # ground receiver optics + fibre coupling
    eta_detector: float = 0.50         # single-photon detector efficiency

    def geometric(self, distance):
        z_r = np.pi * self.tx_waist**2 / self.wavelength
        w = self.tx_waist * np.sqrt(1 + (distance / z_r) ** 2)
        w_eff = np.sqrt(w**2 + 4 * (distance * self.pointing_jitter) ** 2)
        return 1 - np.exp(-2 * self.rx_radius**2 / w_eff**2)

    def atmospheric(self, elevation_deg):
        return self.zenith_transmission ** (1 / np.sin(np.radians(elevation_deg)))

    def transmittance(self, distance, elevation_deg):
        return (self.geometric(distance) * self.atmospheric(elevation_deg)
                * self.eta_rx_optics * self.eta_detector)


def to_db(eta):
    return -10 * np.log10(eta)
