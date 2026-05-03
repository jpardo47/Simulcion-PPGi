import numpy as np
from physics.detector_array import DetectorArray
from utils.constants import DETECTOR_ARRAY

def test_detector_count():
    da = DetectorArray()
    assert len(da.positions_mm) == 16

def test_detector_positions_symmetric():
    da = DetectorArray()
    xs = [p[0] for p in da.positions_mm]
    assert any(x > 0 for x in xs)
    assert any(x < 0 for x in xs)

def test_voxel_positions_shape():
    da = DetectorArray(nx=50, ny=50)
    vpos = da.voxel_positions(nx=50, ny=50)
    assert len(vpos) == 16

def test_adc_conversion_range():
    da = DetectorArray()
    power_W = 1e-6   # 1 µW
    adc = da.power_to_adc(power_W, wavelength_idx=0)
    assert 0 <= adc <= 4095

def test_adc_zero_power():
    da = DetectorArray()
    assert da.power_to_adc(0.0, wavelength_idx=0) == 0
