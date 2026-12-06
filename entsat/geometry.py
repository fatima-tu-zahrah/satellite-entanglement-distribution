"""Geometry of one satellite serving two ground stations at the same time.

Simplified in-plane model: the satellite's ground track passes over both
stations (they lie in the orbital plane), the orbit is circular and the
Earth does not rotate during the pass.
"""
import numpy as np

R_EARTH = 6371e3          # m
GM = 3.986004418e14       # m^3/s^2


def _range_and_elevation(theta_sat, psi_station, r):
    """Slant range and elevation from a station at Earth-central angle psi."""
    dtheta = theta_sat - psi_station
    rng = np.sqrt(R_EARTH**2 + r**2 - 2 * R_EARTH * r * np.cos(dtheta))
    sin_el = (r * np.cos(dtheta) - R_EARTH) / rng
    return rng, np.degrees(np.arcsin(np.clip(sin_el, -1, 1)))


def dual_station_pass(altitude_m=500e3, separation_m=1200e3, min_elevation_deg=10.0, dt=1.0):
    """Return time, ranges and elevations to stations A and B while BOTH can see the satellite.

    t = 0 when the satellite is above the midpoint between the stations.
    Returns None if the stations are too far apart to be served together.
    """
    r = R_EARTH + altitude_m
    omega = np.sqrt(GM / r**3)
    half_sep = separation_m / R_EARTH / 2            # central half-angle between stations

    el_min = np.radians(min_elevation_deg)
    theta_vis = np.arccos(R_EARTH * np.cos(el_min) / r) - el_min   # visibility half-angle
    theta_win = theta_vis - half_sep                  # both stations see the satellite
    if theta_win <= 0:
        return None

    t = np.arange(-theta_win / omega, theta_win / omega + dt, dt)
    theta = omega * t
    rng_a, el_a = _range_and_elevation(theta, -half_sep, r)
    rng_b, el_b = _range_and_elevation(theta, +half_sep, r)
    return t, rng_a, el_a, rng_b, el_b
