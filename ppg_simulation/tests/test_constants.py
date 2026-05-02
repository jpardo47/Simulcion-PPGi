from utils.constants import (
    TISSUE_OPTICAL_PROPS, FINGER, EXTINCTION, DETECTOR_ARRAY, PULSE, TISSUE_LABELS
)

def test_epidermis_660nm():
    e = TISSUE_OPTICAL_PROPS["epidermis"]
    assert e["mua"][0] == 0.23
    assert e["mus"][0] == 20.00
    assert e["g"][0]   == 0.80
    assert e["n"][0]   == 1.40
    assert e["thickness"] == 0.14

def test_artery_940nm():
    a = TISSUE_OPTICAL_PROPS["artery_oxygenated"]
    assert a["mua"][1] == 5.96
    assert a["mus"][1] == 700.0
    assert a["g"][1]   == 0.96

def test_extinction_coefficients():
    assert EXTINCTION["HbO2_660nm"] == 0.319
    assert EXTINCTION["Hb_660nm"]   == 3.226
    assert EXTINCTION["HbO2_940nm"] == 1.168
    assert EXTINCTION["Hb_940nm"]   == 0.665

def test_detector_array_config():
    assert DETECTOR_ARRAY["rows"] == 4
    assert DETECTOR_ARRAY["cols"] == 4
    assert DETECTOR_ARRAY["pitch_mm"] == 2.0
    assert DETECTOR_ARRAY["adc_bits"] == 12

def test_pulse_params():
    assert PULSE["heart_rate_bpm"] == 75
    assert PULSE["r_dc_mm"] == 1.0
    assert PULSE["delta_r_mm"] == 0.20

def test_tissue_labels_unique():
    vals = list(TISSUE_LABELS.values())
    assert len(vals) == len(set(vals))
