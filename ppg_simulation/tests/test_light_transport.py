import numpy as np
import pytest
from physics.tissue_model import FingerTissueModel
from physics.light_transport import LightTransportSolver

@pytest.fixture
def solver():
    m = FingerTissueModel(nx=30, ny=30, wavelength_idx=0)
    s = LightTransportSolver(m)
    s.build_diffusion_matrix()
    return s

def test_diffusion_matrix_built(solver):
    assert solver._A is not None
    N = 30 * 30
    assert solver._A.shape == (N, N)

def test_phi_shape(solver):
    src = (15, 0)   # top edge center
    phi = solver.solve(src, source_power_mW=1.0)
    assert phi.shape == (30, 30)

def test_phi_positive(solver):
    phi = solver.solve((15, 0))
    assert phi.min() >= 0.0

def test_phi_decays_with_depth(solver):
    phi = solver.solve((15, 0))
    # Fluence at source row should be greater than at bottom
    assert phi[15, 2] > phi[15, 27]

def test_detector_signals_shape(solver):
    phi = solver.solve((15, 0))
    det_pos = [(i * 30 // 4, 29) for i in range(4)]
    sigs = solver.compute_detector_signals(phi, det_pos)
    assert len(sigs) == 4
    assert all(s >= 0 for s in sigs)

def test_jacobian_shape(solver):
    src = (15, 0)
    det_pos = [(i * 30 // 4, 29) for i in range(4)]
    J = solver.compute_jacobian(src, det_pos)
    N = 30 * 30
    assert J.shape == (4, N)
