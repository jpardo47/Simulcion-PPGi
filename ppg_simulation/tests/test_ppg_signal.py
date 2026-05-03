import numpy as np
from physics.tissue_model import FingerTissueModel
from physics.light_transport import LightTransportSolver
from physics.detector_array import DetectorArray
from physics.ppg_signal import PPGSignalGenerator

def _make_gen(nx=30):
    tm  = FingerTissueModel(nx=nx, ny=nx, wavelength_idx=0)
    sol = LightTransportSolver(tm)
    sol.build_diffusion_matrix()
    da  = DetectorArray(nx=nx, ny=nx)
    return PPGSignalGenerator(tm, sol, da)

def test_double_buffer_shape():
    gen = _make_gen()
    assert gen.signals_buf[0].shape == (16, 2, gen.n_window)
    assert gen.signals_buf[1].shape == (16, 2, gen.n_window)

def test_active_buf_is_int():
    gen = _make_gen()
    assert isinstance(gen.active_buf, int)
    assert gen.active_buf in (0, 1)

def test_step_advances_time():
    gen = _make_gen()
    t0 = gen.t
    gen.step()
    assert gen.t > t0

def test_step_produces_adc_values():
    gen = _make_gen()
    gen.step()
    buf = gen.signals_buf[gen.active_buf]
    assert buf[:, 0, -1].max() > 0

def test_dc_signals_shape():
    gen = _make_gen()
    dc660, dc940 = gen.compute_dc_baseline()
    assert dc660.shape == (16,)
    assert dc940.shape == (16,)
    assert dc660.min() >= 0
