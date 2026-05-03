import numpy as np
from utils.constants import TISSUE_OPTICAL_PROPS, FINGER, PULSE, TISSUE_LABELS


class FingerTissueModel:
    _DOMAIN_OVERSHOOT = 1.125  # finger occupies ~89% of domain; edge voxels become air

    def __init__(self, nx=50, ny=50, wavelength_idx=0):
        self.nx = nx
        self.ny = ny
        self.wl = wavelength_idx
        self._current_r_art = PULSE["r_dc_mm"]
        self.h = FINGER["total_diameter_mm"] * self._DOMAIN_OVERSHOOT / nx

    def get_pulse_waveform(self, t_array):
        hr  = PULSE["heart_rate_bpm"]
        T   = 60.0 / hr
        t_s = 0.20 * T
        t_n = 0.50 * T
        t_mod = t_array % T
        A = (np.exp(-50.0  * (t_mod - t_s) ** 2) +
             0.15 * np.exp(-200.0 * (t_mod - t_n) ** 2))
        lo, hi = A.min(), A.max()
        return (A - lo) / (hi - lo) if hi > lo else A

    def update_artery_radius(self, t):
        A = self.get_pulse_waveform(np.array([float(t)]))[0]
        self._current_r_art = PULSE["r_dc_mm"] + PULSE["delta_r_mm"] * A

    def build_geometry(self):
        nx, ny   = self.nx, self.ny
        wl       = self.wl
        props    = TISSUE_OPTICAL_PROPS
        R        = FINGER["total_diameter_mm"] / 2.0      # 8.0 mm
        # Domain is slightly larger than the finger so edge voxels become air
        h        = self.h                                  # mm/voxel
        cx, cy   = (nx - 1) / 2.0, (ny - 1) / 2.0

        # Layer boundary radii (mm from finger axis, outside-in)
        r_skin = R
        r_derm = r_skin - props["epidermis"]["thickness"]   # 7.86
        r_hypo = r_derm  - props["dermis"]["thickness"]     # 5.46
        r_bone = FINGER["bone_diameter_mm"] / 2.0           # 2.50
        r_musc = r_hypo - props["muscle"]["thickness"]       # 5.46 - 2.50 = 2.96 mm

        # Vessel geometry
        art_ox  = FINGER["artery_offset_mm"]                # 3.0 mm lateral
        r_art   = self._current_r_art
        r_vein  = props["vein"]["diameter"] / 2.0           # 0.75 mm
        vein_dy = R - FINGER["vein_depth_mm"]               # 4.5 mm from center

        # Coordinate grids (mm from finger center)
        ii  = np.arange(nx)[:, None]
        jj  = np.arange(ny)[None, :]
        dx  = (ii - cx) * h
        dy  = (jj - cy) * h
        r   = np.sqrt(dx ** 2 + dy ** 2)

        # Distances to vessel centers
        da1 = np.sqrt((dx - art_ox) ** 2 + dy ** 2)   # artery +x
        da2 = np.sqrt((dx + art_ox) ** 2 + dy ** 2)   # artery -x
        dv1 = np.sqrt(dx ** 2 + (dy - vein_dy) ** 2)  # vein +y
        dv2 = np.sqrt(dx ** 2 + (dy + vein_dy) ** 2)  # vein -y

        mu_a  = np.zeros((nx, ny))
        mu_sp = np.zeros((nx, ny))
        n_map = np.ones((nx, ny))   # air refractive index = 1.0
        lbl   = np.zeros((nx, ny), dtype=np.int32)

        def _set(mask, key):
            p = props[key]
            mu_a[mask]  = p["mua"][wl]
            mu_sp[mask] = p["mus"][wl] * (1.0 - p["g"][wl])
            n_map[mask] = p["n"][wl]

        # Assign layers outside-in (later calls override earlier)
        _set(r <= r_skin, "epidermis");  lbl[r <= r_skin] = TISSUE_LABELS["epidermis"]
        _set(r <= r_derm, "dermis");     lbl[r <= r_derm] = TISSUE_LABELS["dermis"]
        _set(r <= r_hypo, "hypodermis"); lbl[r <= r_hypo] = TISSUE_LABELS["hypodermis"]
        _set(r <= r_musc, "muscle");     lbl[r <= r_musc] = TISSUE_LABELS["muscle"]
        _set(r <= r_bone, "bone");       lbl[r <= r_bone] = TISSUE_LABELS["bone"]

        # Vessels override tissue layers
        art  = (da1 <= r_art) | (da2 <= r_art)
        vein = (dv1 <= r_vein) | (dv2 <= r_vein)
        _set(art,  "artery"); lbl[art]  = TISSUE_LABELS["artery"]
        _set(vein, "vein");   lbl[vein] = TISSUE_LABELS["vein"]

        return mu_a, mu_sp, n_map, lbl
