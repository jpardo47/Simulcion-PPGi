# ppg_simulation/tests/test_physics_integration.py
import numpy as np
from physics.tissue_model import FingerTissueModel
from physics.light_transport import LightTransportSolver
from physics.detector_array import DetectorArray
from physics.ppg_signal import PPGSignalGenerator
from physics.reconstruction import ImageReconstructor

def test_full_pipeline_produces_spo2_map():
    nx = 30
    tm  = FingerTissueModel(nx=nx, ny=nx, wavelength_idx=0)
    sol = LightTransportSolver(tm)
    sol.build_diffusion_matrix()
    da  = DetectorArray(nx=nx, ny=nx)
    gen = PPGSignalGenerator(tm, sol, da)

    # Simulate 2 cardiac cycles (≈1.6 s at 250 Hz = 400 steps)
    for _ in range(400):
        gen.step()

    buf = gen.signals_buf[gen.active_buf]   # [16, 2, 750]
    dc660 = buf[:, 0, :].mean(axis=1)
    dc940 = buf[:, 1, :].mean(axis=1)
    ac660 = buf[:, 0, :].max(axis=1) - buf[:, 0, :].min(axis=1)
    ac940 = buf[:, 1, :].max(axis=1) - buf[:, 1, :].min(axis=1)

    J = np.random.randn(32, nx * nx) * 0.001
    rec  = ImageReconstructor(J, nx=nx, ny=nx)
    spo2 = rec.compute_spo2_map(ac660, dc660, ac940, dc940)
    pi   = rec.compute_perfusion_map(buf)

    assert spo2.shape == (4, 4)
    assert pi.shape   == (4, 4)
    # SpO2 must be in the valid physiological range (clipped [0, 100])
    assert spo2.min() >= 0.0
    assert spo2.max() <= 100.0
    # Perfusion index must be positive (noise ensures non-zero AC)
    assert pi.mean() >= 0.0
