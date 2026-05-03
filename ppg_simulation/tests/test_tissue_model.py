import numpy as np
import pytest
from physics.tissue_model import FingerTissueModel
from utils.constants import TISSUE_LABELS

@pytest.fixture
def model():
    return FingerTissueModel(nx=50, ny=50, wavelength_idx=0)

def test_geometry_shape(model):
    mu_a, mu_sp, n_map, labels = model.build_geometry()
    assert mu_a.shape == (50, 50)
    assert labels.shape == (50, 50)

def test_center_is_bone(model):
    _, _, _, labels = model.build_geometry()
    cx, cy = 25, 25
    assert labels[cx, cy] == TISSUE_LABELS["bone"]

def test_edge_is_epidermis(model):
    _, _, _, labels = model.build_geometry()
    # Top edge center should be epidermis or air
    assert labels[25, 1] in (TISSUE_LABELS["epidermis"], TISSUE_LABELS["air"])

def test_artery_present(model):
    _, _, _, labels = model.build_geometry()
    assert TISSUE_LABELS["artery"] in labels

def test_pulse_waveform_normalized(model):
    t = np.linspace(0, 1.6, 400)
    A = model.get_pulse_waveform(t)
    assert A.shape == t.shape
    assert abs(A.max() - 1.0) < 1e-6
    assert A.min() >= 0.0

def test_pulse_waveform_systolic_peak(model):
    T = 60.0 / 75  # 0.8 s
    t_sys = 0.20 * T  # 0.16 s
    t = np.linspace(0, T, 1000)
    A = model.get_pulse_waveform(t)
    peak_idx = np.argmax(A)
    assert abs(t[peak_idx] - t_sys) < 0.02

def test_artery_radius_changes_with_time(model):
    model.update_artery_radius(0.0)
    r0 = model._current_r_art
    model.update_artery_radius(0.16)  # systolic peak ≈ 0.16 s
    r1 = model._current_r_art
    assert r1 > r0
