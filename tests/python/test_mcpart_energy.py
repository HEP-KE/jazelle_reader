"""Physics checks of the rebuilt MCPART energies (run with an MC file as JAZELLE_TEST_FILE).

The compressor omits the energy of photons, neutrinos, electrons, muons, pions, kaons,
protons and neutrons, and the reader rebuilds it from the momentum and the particle's
mass. In a two-body decay the daughter pair must then have the parent's mass.
"""

import math
from collections import defaultdict

import jazelle
import pytest

N_EVENTS = 300
TWO_BODY_DECAYS = {
    "pi0 -> gamma gamma": (23, (1, 1)),
    "K0S -> pi+ pi-": (37, (17, 17)),
    "rho+ -> pi+ pi0": (27, (17, 23)),
    "K*+ -> K0 pi+": (28, (17, 19)),
    "K*0 -> K+ pi-": (29, (17, 18)),
    "phi -> K0S K0L": (35, (37, 38)),
    "Lambda -> p pi-": (57, (17, 41)),
    "Lambda -> n pi0": (57, (23, 42)),
    "Sigma- -> n pi-": (45, (17, 42)),
    "pi+ -> mu+ nu": (17, (8, 9)),
    "K+ -> mu+ nu": (18, (8, 9)),
}
"""Parent ptype and daughter ptypes (absolute values, JETSET 6.3 numbering).

The neutrino of a decay in the detector simulation carries code 8."""
PHOTON_CONVERSION = (1, (7, 7))
MAX_MASS_DIFFERENCE = 1e-3
"""GeV. The float momenta give a pair mass to about 1e-5 GeV."""
MAX_CONVERSION_MASS = 0.1
"""GeV. The e+ e- pair of a photon conversion stays below 0.08 GeV."""
MIN_PASS_FRACTION = 0.99


def _pair_mass(*particles):
    e = sum(p.e for p in particles)
    px = sum(p.px for p in particles)
    py = sum(p.py for p in particles)
    pz = sum(p.pz for p in particles)
    return math.sqrt(max(e * e - px * px - py * py - pz * pz, 0.0))


@pytest.fixture(scope="module")
def two_body_masses(jazelle_data_path):
    """Map (parent ptype, daughter ptypes) to (parent mass, pair mass) for every entry
    with exactly two kept daughters, over the first N_EVENTS events."""
    masses = defaultdict(list)
    with jazelle.open(jazelle_data_path) as handle:
        if len(handle[0].mcpart) == 0:
            pytest.skip("JAZELLE_TEST_FILE is not a Monte Carlo file.")
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            particles = {p.id: p for p in handle[index].mcpart}
            daughters = defaultdict(list)
            for particle in particles.values():
                if particle.parent_id in particles:
                    daughters[particle.parent_id].append(particle)
            for parent_id, pair in daughters.items():
                if len(pair) == 2:
                    parent = particles[parent_id]
                    channel = (abs(parent.ptype), tuple(sorted(abs(p.ptype) for p in pair)))
                    masses[channel].append((_pair_mass(parent), _pair_mass(*pair)))
    return masses


@pytest.mark.parametrize("name", TWO_BODY_DECAYS)
def test_two_body_decay_keeps_the_parent_mass(two_body_masses, name):
    decays = two_body_masses[TWO_BODY_DECAYS[name]]
    assert decays, f"no {name} decays found"
    passed = sum(abs(pair - parent) < MAX_MASS_DIFFERENCE for parent, pair in decays)
    assert passed / len(decays) >= MIN_PASS_FRACTION


def test_photon_conversion_pair_is_nearly_massless(two_body_masses):
    pairs = [pair for _, pair in two_body_masses[PHOTON_CONVERSION]]
    assert pairs, "no photon conversions found"
    assert sum(pair < MAX_CONVERSION_MASS for pair in pairs) / len(pairs) >= MIN_PASS_FRACTION


def test_every_energy_is_finite(jazelle_data_path):
    with jazelle.open(jazelle_data_path) as handle:
        for index in range(min(N_EVENTS, handle.getTotalEvents())):
            for particle in handle[index].mcpart:
                assert math.isfinite(particle.e), f"ptype {particle.ptype} has no assumed mass"
