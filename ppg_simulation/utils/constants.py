DOMAIN_OVERSHOOT = 1.125  # finger occupies ~89% of domain; edge voxels become air

TISSUE_OPTICAL_PROPS = {
    "epidermis": {
        "mua": [0.23, 0.06], "mus": [20.00, 16.00],
        "g":   [0.80, 0.80], "n":   [1.40, 1.40], "thickness": 0.14,
    },
    "dermis": {
        "mua": [0.14, 0.08], "mus": [14.00, 9.70],
        "g":   [0.80, 0.80], "n":   [1.50, 1.50], "thickness": 2.40,
    },
    "hypodermis": {
        "mua": [0.36, 0.08], "mus": [11.90, 8.90],
        "g":   [0.80, 0.80], "n":   [1.44, 1.44], "thickness": 5.00,
    },
    "muscle": {
        "mua": [0.28, 0.16], "mus": [17.00, 7.60],
        "g":   [0.90, 0.90], "n":   [1.37, 1.37], "thickness": 2.50,
    },
    "artery": {
        "mua": [1.70, 5.96], "mus": [732.0, 700.0],
        "g":   [0.94, 0.96], "n":   [1.40, 1.40], "diameter": 2.0,
    },
    "vein": {
        "mua": [3.84, 5.50], "mus": [730.0, 695.0],
        "g":   [0.94, 0.96], "n":   [1.40, 1.40], "diameter": 1.5,
    },
    "bone": {
        "mua": [0.08, 0.06], "mus": [22.00, 19.00],
        "g":   [0.90, 0.90], "n":   [1.37, 1.37], "diameter": 5.0,
    },
}

FINGER = {
    "total_diameter_mm": 16.0,
    "length_mm":         30.0,
    "artery_offset_mm":   3.0,
    "artery_depth_mm":    5.5,
    "vein_depth_mm":      3.5,
    "bone_diameter_mm":   5.0,
}

EXTINCTION = {
    "HbO2_660nm": 0.319,
    "Hb_660nm":   3.226,
    "HbO2_940nm": 1.168,
    "Hb_940nm":   0.665,
}

DETECTOR_ARRAY = {
    "rows": 4, "cols": 4,
    "pitch_mm": 2.0,
    "active_area_mm2": 1.0,
    "responsivity_per_wl_AW": [0.40, 0.65],
    "R_TIA_ohm": 50000,
    "adc_bits": 12,
    "adc_vref": 3.3,
}

PULSE = {
    "heart_rate_bpm":  75,
    "perfusion_index": 0.02,
    "spo2_percent":    98,
    "r_dc_mm":         1.0,
    "delta_r_mm":      0.20,
}

TISSUE_LABELS = {
    "air": 0, "epidermis": 1, "dermis": 2, "hypodermis": 3,
    "muscle": 4, "artery": 5, "vein": 6, "bone": 7,
}

TISSUE_COLORS = {
    0: "#1a1a2e", 1: "#f5deb3", 2: "#f4a460", 3: "#daa520",
    4: "#8b2222", 5: "#ff3333", 6: "#3355bb", 7: "#c0c0c0",
}
