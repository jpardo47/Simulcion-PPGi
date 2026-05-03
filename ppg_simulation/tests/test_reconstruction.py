import numpy as np
import pytest
from physics.reconstruction import ImageReconstructor

@pytest.fixture
def recon():
    N = 100   # small grid (10×10)
    M = 32    # 16 channels × 2 wavelengths
    J = np.random.randn(M, N) * 0.01
    return ImageReconstructor(J, nx=10, ny=10)

def test_absorption_map_shape(recon):
    delta_y = np.random.randn(32) * 0.001
    dmu = recon.reconstruct_absorption_map(delta_y, lambda_reg=0.01)
    assert dmu.shape == (10, 10)

def test_spo2_formula_known_value():
    rec = ImageReconstructor(np.eye(32, 100), nx=10, ny=10)
    # R=0.5 → SpO2 = (E_Hb_660 - E_Hb_940*0.5) / ((E_Hb_660-E_HbO2_660) - (E_Hb_940-E_HbO2_940)*0.5)
    # = (3.226 - 0.665*0.5) / (2.907 + 0.503*0.5) = 2.8935 / 3.1585 ≈ 0.9161
    R = np.array([[0.5]])
    spo2 = rec._spo2_from_R(R)
    expected = (3.226 - 0.665 * 0.5) / ((3.226 - 0.319) - (0.665 - 1.168) * 0.5)
    assert abs(spo2[0, 0] - expected) < 1e-10

def test_spo2_map_shape(recon):
    ac660  = np.ones(16) * 10.0
    dc660  = np.ones(16) * 500.0
    ac940  = np.ones(16) * 8.0
    dc940  = np.ones(16) * 400.0
    spo2   = recon.compute_spo2_map(ac660, dc660, ac940, dc940)
    assert spo2.shape == (4, 4)

def test_spo2_clamped(recon):
    ac660 = np.ones(16) * 1.0
    dc660 = np.ones(16) * 1000.0
    ac940 = np.ones(16) * 0.5
    dc940 = np.ones(16) * 1000.0
    spo2  = recon.compute_spo2_map(ac660, dc660, ac940, dc940)
    assert spo2.min() >= 0.0
    assert spo2.max() <= 100.0

def test_perfusion_map_shape(recon):
    signals = np.random.randn(16, 2, 750).astype(np.float32) + 500.0
    pi = recon.compute_perfusion_map(signals)
    assert pi.shape == (4, 4)

def test_lambda_cache_invalidated(recon):
    delta_y = np.random.randn(32) * 0.001
    recon.reconstruct_absorption_map(delta_y, lambda_reg=0.01)
    cache_id_1 = id(recon._solve_fn)
    recon.reconstruct_absorption_map(delta_y, lambda_reg=0.05)  # different lambda
    cache_id_2 = id(recon._solve_fn)
    assert cache_id_1 != cache_id_2
