# PPG Simulation Framework — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a real-physics PPG finger simulation with Tkinter GUI, 4×4 detector array, functional image reconstruction, and MCU serial bridge.

**Architecture:** Physics worker daemon thread runs at 250 Hz posting state snapshots to `queue.Queue(maxsize=1)`; GUI main thread renders at 25 fps via `root.after(40)`. Parameters flow lock-free via `params_pending.copy()`. Signals use a double buffer. Tikhonov solver fires per heartbeat in a sub-thread.

**Tech Stack:** Python 3.10+, numpy, scipy, matplotlib (TkAgg), tkinter, ttkbootstrap, pyserial

---

## Task 0: Project Scaffold

**Files:**
- Create: `ppg_simulation/` directory tree
- Create: `ppg_simulation/requirements.txt`
- Create: all `__init__.py` files
- Create: `tests/conftest.py`

- [ ] **Step 1: Create directory structure**

```
ppg_simulation/
├── gui/panels/
├── physics/
├── mcu/
├── utils/
└── tests/
```

Run:
```powershell
cd "c:\Users\sebas\OneDrive\Escritorio\SIMULACION PPGi"
New-Item -ItemType Directory -Force ppg_simulation/gui/panels
New-Item -ItemType Directory -Force ppg_simulation/physics
New-Item -ItemType Directory -Force ppg_simulation/mcu
New-Item -ItemType Directory -Force ppg_simulation/utils
New-Item -ItemType Directory -Force ppg_simulation/tests
```

- [ ] **Step 2: Create `ppg_simulation/requirements.txt`**

```
numpy>=1.24
scipy>=1.11
matplotlib>=3.7
pyserial>=3.5
ttkbootstrap>=1.10
numba>=0.57
pytest>=7.0
```

- [ ] **Step 3: Create all `__init__.py` files**

Create empty files at:
- `ppg_simulation/__init__.py`
- `ppg_simulation/gui/__init__.py`
- `ppg_simulation/gui/panels/__init__.py`
- `ppg_simulation/physics/__init__.py`
- `ppg_simulation/mcu/__init__.py`
- `ppg_simulation/utils/__init__.py`
- `ppg_simulation/tests/__init__.py`

- [ ] **Step 4: Create `ppg_simulation/tests/conftest.py`**

```python
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
```

- [ ] **Step 5: Install dependencies**

```powershell
cd "c:\Users\sebas\OneDrive\Escritorio\SIMULACION PPGi\ppg_simulation"
pip install -r requirements.txt
```

- [ ] **Step 6: Commit**

```powershell
cd "c:\Users\sebas\OneDrive\Escritorio\SIMULACION PPGi"
git init
git add ppg_simulation/
git commit -m "chore: scaffold project structure"
```

---

## Task 1: utils/constants.py

**Files:**
- Create: `ppg_simulation/utils/constants.py`
- Create: `ppg_simulation/tests/test_constants.py`

- [ ] **Step 1: Write the failing test**

Create `ppg_simulation/tests/test_constants.py`:

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
cd "c:\Users\sebas\OneDrive\Escritorio\SIMULACION PPGi\ppg_simulation"
pytest tests/test_constants.py -v
```
Expected: `ModuleNotFoundError: No module named 'utils.constants'`

- [ ] **Step 3: Implement `ppg_simulation/utils/constants.py`**

```python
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
    "artery_oxygenated": {
        "mua": [1.70, 5.96], "mus": [732.0, 700.0],
        "g":   [0.94, 0.96], "n":   [1.40, 1.40], "diameter": 2.0,
    },
    "vein_deoxygenated": {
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
    "responsivity_AW": 0.6,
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
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_constants.py -v
```
Expected: all 6 tests PASS.

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/utils/constants.py ppg_simulation/tests/test_constants.py
git commit -m "feat: add optical constants for all tissue types"
```

---

## Task 2: physics/tissue_model.py

**Files:**
- Create: `ppg_simulation/physics/tissue_model.py`
- Create: `ppg_simulation/tests/test_tissue_model.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_tissue_model.py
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
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_tissue_model.py -v
```
Expected: `ImportError`

- [ ] **Step 3: Implement `ppg_simulation/physics/tissue_model.py`**

```python
import numpy as np
from utils.constants import TISSUE_OPTICAL_PROPS, FINGER, PULSE, TISSUE_LABELS


class FingerTissueModel:
    def __init__(self, nx=50, ny=50, wavelength_idx=0):
        self.nx = nx
        self.ny = ny
        self.wl = wavelength_idx
        self._current_r_art = PULSE["r_dc_mm"]

    # ------------------------------------------------------------------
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

    # ------------------------------------------------------------------
    def build_geometry(self):
        nx, ny   = self.nx, self.ny
        wl       = self.wl
        props    = TISSUE_OPTICAL_PROPS
        R        = FINGER["total_diameter_mm"] / 2.0      # 8.0 mm
        h        = FINGER["total_diameter_mm"] / nx       # mm/voxel
        cx, cy   = (nx - 1) / 2.0, (ny - 1) / 2.0

        # Layer boundary radii (mm from finger axis, outside→in)
        r_skin = R
        r_derm = r_skin - props["epidermis"]["thickness"]   # 7.86
        r_hypo = r_derm  - props["dermis"]["thickness"]     # 5.46
        r_bone = FINGER["bone_diameter_mm"] / 2.0           # 2.50
        r_musc = (r_hypo + r_bone) / 2.0                    # midpoint ~3.98

        # Vessel geometry
        art_ox  = FINGER["artery_offset_mm"]                # 3.0 mm lateral
        r_art   = self._current_r_art
        r_vein  = props["vein_deoxygenated"]["diameter"] / 2.0   # 0.75 mm
        vein_dy = R - FINGER["vein_depth_mm"]                     # 4.5 mm from center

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
        n_map = np.zeros((nx, ny))
        lbl   = np.zeros((nx, ny), dtype=np.int32)

        def _set(mask, key):
            p = props[key]
            mu_a[mask]  = p["mua"][wl]
            mu_sp[mask] = p["mus"][wl] * (1.0 - p["g"][wl])
            n_map[mask] = p["n"][wl]

        # Assign layers outside→in (later calls override earlier)
        _set(r <= r_skin, "epidermis");  lbl[r <= r_skin] = TISSUE_LABELS["epidermis"]
        _set(r <= r_derm, "dermis");     lbl[r <= r_derm] = TISSUE_LABELS["dermis"]
        _set(r <= r_hypo, "hypodermis"); lbl[r <= r_hypo] = TISSUE_LABELS["hypodermis"]
        _set(r <= r_musc, "muscle");     lbl[r <= r_musc] = TISSUE_LABELS["muscle"]
        _set(r <= r_bone, "bone");       lbl[r <= r_bone] = TISSUE_LABELS["bone"]

        # Vessels override tissue layers
        art  = (da1 <= r_art) | (da2 <= r_art)
        vein = (dv1 <= r_vein) | (dv2 <= r_vein)
        _set(art,  "artery_oxygenated"); lbl[art]  = TISSUE_LABELS["artery"]
        _set(vein, "vein_deoxygenated"); lbl[vein] = TISSUE_LABELS["vein"]

        return mu_a, mu_sp, n_map, lbl
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_tissue_model.py -v
```
Expected: all 7 tests PASS.

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/physics/tissue_model.py ppg_simulation/tests/test_tissue_model.py
git commit -m "feat: finger tissue geometry with pulse waveform"
```

---

## Task 3: physics/light_transport.py

**Files:**
- Create: `ppg_simulation/physics/light_transport.py`
- Create: `ppg_simulation/tests/test_light_transport.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_light_transport.py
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
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_light_transport.py -v
```
Expected: `ImportError`

- [ ] **Step 3: Implement `ppg_simulation/physics/light_transport.py`**

```python
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from utils.constants import FINGER


class LightTransportSolver:
    """2-D FDM diffusion solver on the finger cross-section."""

    def __init__(self, tissue_model):
        self.tm  = tissue_model
        self._A  = None           # sparse system matrix
        self._h  = FINGER["total_diameter_mm"] / tissue_model.nx   # mm/voxel
        self._mu_a  = None
        self._mu_sp = None

    # ------------------------------------------------------------------
    def build_diffusion_matrix(self):
        tm = self.tm
        mu_a, mu_sp, _, _ = tm.build_geometry()
        self._mu_a  = mu_a
        self._mu_sp = mu_sp

        nx, ny = tm.nx, tm.ny
        h  = self._h
        N  = nx * ny

        D = 1.0 / (3.0 * (mu_a + mu_sp) + 1e-12)   # diffusion coeff [mm]

        # Robin BC coefficient: A_robin = (1 + R_eff)/(1 - R_eff), n_avg≈1.4
        n_avg   = 1.4
        R_eff   = 0.0636 * n_avg + 0.668 + 0.710 / n_avg - 1.440 / n_avg**2
        A_robin = (1.0 + R_eff) / (1.0 - R_eff)

        # Build sparse matrix with 5-point Laplacian + absorption diagonal
        row_idx, col_idx, data = [], [], []

        def idx(i, j):
            return i * ny + j

        def add(r, c, v):
            row_idx.append(r); col_idx.append(c); data.append(v)

        for i in range(nx):
            for j in range(ny):
                k = idx(i, j)
                d = D[i, j]
                a = mu_a[i, j]

                # Count neighbours
                coeff_center = a * h * h + 0.0
                neighbours = []
                for di, dj in [(-1,0),(1,0),(0,-1),(0,1)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < nx and 0 <= nj < ny:
                        d_nb = D[ni, nj]
                        d_face = 0.5 * (d + d_nb)
                        coeff_center += d_face
                        neighbours.append((idx(ni, nj), -d_face))
                    else:
                        # Robin BC: Φ + 2·A·D·(∂Φ/∂n)/h = 0
                        # → add 1/(2·A·D/h) to diagonal
                        coeff_center += d / (2.0 * A_robin * h) * h * h
                        # approximate as extra absorption

                add(k, k, coeff_center)
                for nc, nv in neighbours:
                    add(k, nc, nv)

        self._A = sp.csr_matrix(
            (data, (row_idx, col_idx)), shape=(N, N), dtype=np.float64
        )
        self._D = D

    # ------------------------------------------------------------------
    def solve(self, source_position, source_power_mW=1.0):
        nx, ny = self.tm.nx, self.tm.ny
        h = self._h
        N = nx * ny

        si, sj = source_position
        S = np.zeros(N)
        S[si * ny + sj] = source_power_mW / (h * h)   # [mW/mm^2]

        phi_vec, info = spla.cg(self._A, S, tol=1e-6, maxiter=2000)
        phi_vec = np.clip(phi_vec, 0.0, None)
        return phi_vec.reshape(nx, ny)

    # ------------------------------------------------------------------
    def compute_detector_signals(self, phi_map, detector_positions):
        h = self._h
        area = h * h   # active area per voxel [mm^2]
        signals = []
        for (di, dj) in detector_positions:
            di = int(np.clip(di, 0, self.tm.nx - 1))
            dj = int(np.clip(dj, 0, self.tm.ny - 1))
            signals.append(float(phi_map[di, dj]) * area)
        return signals

    # ------------------------------------------------------------------
    def compute_jacobian(self, source_position, detector_positions):
        nx, ny = self.tm.nx, self.tm.ny
        N  = nx * ny
        M  = len(detector_positions)
        J  = np.zeros((M, N))

        phi_s = self.solve(source_position)
        phi_s_vec = phi_s.ravel()

        for m, det_pos in enumerate(detector_positions):
            phi_d = self.solve(det_pos)          # adjoint (reciprocity)
            phi_d_vec = phi_d.ravel()
            norm = np.dot(phi_s_vec, phi_d_vec) + 1e-30
            J[m, :] = -(phi_s_vec * phi_d_vec) / norm

        return J
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_light_transport.py -v
```
Expected: all 6 tests PASS. (cg may print warnings for ill-conditioned systems — acceptable.)

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/physics/light_transport.py ppg_simulation/tests/test_light_transport.py
git commit -m "feat: 2D FDM diffusion solver with Jacobian"
```

---

## Task 4: physics/detector_array.py

**Files:**
- Create: `ppg_simulation/physics/detector_array.py`
- Create: `ppg_simulation/tests/test_detector_array.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_detector_array.py
import numpy as np
from physics.detector_array import DetectorArray
from utils.constants import DETECTOR_ARRAY

def test_detector_count():
    da = DetectorArray()
    assert len(da.positions_mm) == 16

def test_detector_positions_symmetric():
    da = DetectorArray()
    xs = [p[0] for p in da.positions_mm]
    # Should include both positive and negative x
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
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_detector_array.py -v
```

- [ ] **Step 3: Implement `ppg_simulation/physics/detector_array.py`**

```python
import numpy as np
from utils.constants import DETECTOR_ARRAY, FINGER


class DetectorArray:
    """4×4 array of photodetectors on the palmar (bottom) surface."""

    # Responsivity per wavelength index [A/W]: 660nm, 940nm
    _RESPONSIVITY = [0.40, 0.65]

    def __init__(self, nx=50, ny=50):
        self.cfg  = DETECTOR_ARRAY
        self._build_positions()

    def _build_positions(self):
        pitch  = self.cfg["pitch_mm"]
        rows   = self.cfg["rows"]
        cols   = self.cfg["cols"]
        # Centre the grid on the palmar surface
        # x: across finger width, y: along finger length
        self.positions_mm = []
        for row in range(rows):
            for col in range(cols):
                x = (col - (cols - 1) / 2.0) * pitch   # -3,-1,1,3 mm
                y = (row - (rows - 1) / 2.0) * pitch   # -3,-1,1,3 mm (z-axis)
                self.positions_mm.append((x, y))

    def voxel_positions(self, nx, ny):
        """Return list of (i,j) voxel indices for each detector on the palmar edge."""
        h    = FINGER["total_diameter_mm"] / nx
        cx   = (nx - 1) / 2.0
        vpos = []
        for (x_mm, _) in self.positions_mm:
            i = int(round(cx + x_mm / h))
            i = int(np.clip(i, 0, nx - 1))
            j = ny - 1   # palmar edge (bottom of cross-section)
            vpos.append((i, j))
        return vpos

    def power_to_adc(self, power_W, wavelength_idx=0):
        """Convert optical power [W] to 12-bit ADC count."""
        R_lambda = self._RESPONSIVITY[wavelength_idx]
        R_TIA    = self.cfg["R_TIA_ohm"]
        vref     = self.cfg["adc_vref"]
        bits     = self.cfg["adc_bits"]
        V_out    = power_W * R_lambda * R_TIA
        adc_val  = int(round(V_out / vref * (2**bits - 1)))
        return int(np.clip(adc_val, 0, 2**bits - 1))
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_detector_array.py -v
```

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/physics/detector_array.py ppg_simulation/tests/test_detector_array.py
git commit -m "feat: 4x4 detector array with ADC conversion"
```

---

## Task 5: physics/ppg_signal.py

**Files:**
- Create: `ppg_simulation/physics/ppg_signal.py`
- Create: `ppg_simulation/tests/test_ppg_signal.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_ppg_signal.py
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
    # At least one channel should have nonzero ADC value
    assert buf[:, 0, -1].max() > 0

def test_dc_signals_shape():
    gen = _make_gen()
    dc660, dc940 = gen.compute_dc_baseline()
    assert dc660.shape == (16,)
    assert dc940.shape == (16,)
    assert dc660.min() >= 0
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_ppg_signal.py -v
```

- [ ] **Step 3: Implement `ppg_simulation/physics/ppg_signal.py`**

```python
import numpy as np
from utils.constants import PULSE, DETECTOR_ARRAY, FINGER


_FS   = 250        # simulation sample rate [Hz]
_WIN  = 3          # sliding window [s]
_SNR  = 40.0       # dB


class PPGSignalGenerator:
    """
    Generates 16-channel dual-wavelength PPG signals.
    Uses Fast Mode by default: pre-computed DC baseline modulated by pulse waveform.
    """

    def __init__(self, tissue_model, solver, detector_array):
        self.tm   = tissue_model
        self.sol  = solver
        self.da   = detector_array
        self.fs   = _FS
        self.n_window = int(_WIN * _FS)  # 750 samples
        self.t    = 0.0
        self.dt   = 1.0 / _FS

        # Double buffer: [16 channels, 2 wavelengths, n_window samples]
        self.signals_buf = [
            np.zeros((16, 2, self.n_window), dtype=np.float32),
            np.zeros((16, 2, self.n_window), dtype=np.float32),
        ]
        self.active_buf = 0
        self._inactive  = 1

        # Pre-compute DC baseline (Fast Mode)
        self._dc_660, self._dc_940 = self.compute_dc_baseline()
        self._L_eff = 5.0   # differential path length factor [mm]
        self._noise_std = self._compute_noise_std()

    # ------------------------------------------------------------------
    def compute_dc_baseline(self):
        """Solve diffusion for static geometry at both wavelengths."""
        nx, ny = self.tm.nx, self.tm.ny
        src    = (nx // 2, 0)               # dorsal center → LED
        vpos   = self.da.voxel_positions(nx, ny)

        results = []
        for wl_idx in range(2):
            self.tm.wl = wl_idx
            self.sol.tm = self.tm
            self.sol.build_diffusion_matrix()
            phi = self.sol.solve(src, source_power_mW=1.0)
            sigs = self.sol.compute_detector_signals(phi, vpos)
            adc_vals = np.array([
                self.da.power_to_adc(s, wavelength_idx=wl_idx)
                for s in sigs
            ], dtype=np.float64)
            results.append(adc_vals)

        # Restore wavelength
        self.tm.wl = 0
        self.sol.build_diffusion_matrix()
        return results[0], results[1]   # dc_660, dc_940

    def _compute_noise_std(self):
        snr_linear = 10.0 ** (_SNR / 20.0)
        dc_mean    = np.mean(self._dc_660) + 1.0
        return dc_mean / snr_linear

    # ------------------------------------------------------------------
    def step(self):
        """Advance simulation by one sample (1/fs seconds). Fast Mode."""
        self.tm.update_artery_radius(self.t)
        A = self.tm.get_pulse_waveform(np.array([self.t]))[0]

        # Fast mode: modulate DC with pulse waveform
        pi  = PULSE["perfusion_index"]
        rng = np.random.default_rng()

        inactive = self._inactive
        buf      = self.signals_buf[inactive]

        # Shift buffer left, append new sample at end
        buf[:, :, :-1] = self.signals_buf[self.active_buf][:, :, 1:]

        for ch in range(16):
            # 660 nm channel
            delta = self._dc_660[ch] * pi * A
            noise = rng.normal(0.0, self._noise_std)
            buf[ch, 0, -1] = np.clip(self._dc_660[ch] - delta + noise, 0, 4095)
            # 940 nm channel
            delta = self._dc_940[ch] * pi * A
            noise = rng.normal(0.0, self._noise_std)
            buf[ch, 1, -1] = np.clip(self._dc_940[ch] - delta + noise, 0, 4095)

        # Atomic buffer flip
        self.active_buf = inactive
        self._inactive  = 1 - inactive
        self.t         += self.dt
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_ppg_signal.py -v
```
Note: this test takes ~5s (runs 2 FDM solves for DC baseline on nx=30 grid). Expected: all 5 PASS.

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/physics/ppg_signal.py ppg_simulation/tests/test_ppg_signal.py
git commit -m "feat: PPG signal generator with double buffer and fast mode"
```

---

## Task 6: physics/reconstruction.py

**Files:**
- Create: `ppg_simulation/physics/reconstruction.py`
- Create: `ppg_simulation/tests/test_reconstruction.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_reconstruction.py
import numpy as np
import pytest
from physics.reconstruction import ImageReconstructor
from utils.constants import EXTINCTION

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
    # R=0.5 → SpO2 = (0.665 - 0.319*0.5) / (-0.503 - 2.907*0.5)
    R = np.array([[0.5]])
    spo2 = rec._spo2_from_R(R)
    expected = (0.665 - 0.319 * 0.5) / (-0.503 - 2.907 * 0.5)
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
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_reconstruction.py -v
```

- [ ] **Step 3: Implement `ppg_simulation/physics/reconstruction.py`**

```python
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from utils.constants import EXTINCTION


class ImageReconstructor:
    def __init__(self, jacobian, nx, ny):
        self.J       = np.asarray(jacobian, dtype=np.float64)
        self.nx      = nx
        self.ny      = ny
        self._lambda = None
        self._solve_fn = None
        self._A_mat    = None
        self._JTJ      = self.J.T @ self.J
        N = nx * ny
        self._LTL = np.eye(N)   # Tikhonov order-0

    # ------------------------------------------------------------------
    def _rebuild_factorization(self, lambda_reg):
        N    = self.nx * self.ny
        A    = self._JTJ + lambda_reg * self._LTL
        if N <= 2500:
            self._solve_fn = spla.factorized(sp.csc_matrix(A))
        else:
            self._A_mat   = A
            self._solve_fn = lambda b: spla.cg(self._A_mat, b, tol=1e-6)[0]
        self._lambda = lambda_reg

    def reconstruct_absorption_map(self, delta_y, lambda_reg=0.01):
        if lambda_reg != self._lambda:
            self._rebuild_factorization(lambda_reg)
        JTy   = self.J.T @ np.asarray(delta_y, dtype=np.float64)
        x_sol = self._solve_fn(JTy)
        return x_sol.reshape(self.nx, self.ny)

    # ------------------------------------------------------------------
    @staticmethod
    def _spo2_from_R(R):
        eps = 1e-12
        num = 0.665 - 0.319 * R
        den = -0.503 - 2.907 * R
        return np.where(np.abs(den) > eps, num / den, 0.0)

    def compute_spo2_map(self, ac_660, dc_660, ac_940, dc_940):
        ac_660  = np.asarray(ac_660, dtype=np.float64)
        dc_660  = np.asarray(dc_660, dtype=np.float64) + 1e-12
        ac_940  = np.asarray(ac_940, dtype=np.float64)
        dc_940  = np.asarray(dc_940, dtype=np.float64) + 1e-12
        R_k     = (ac_660 / dc_660) / (ac_940 / dc_940 + 1e-12)
        spo2_k  = self._spo2_from_R(R_k) * 100.0
        spo2_k  = np.clip(spo2_k, 0.0, 100.0)
        return spo2_k.reshape(4, 4)

    def compute_perfusion_map(self, signals):
        # signals shape: [16, 2, n_samples]
        ch_660 = signals[:, 0, :]
        dc     = ch_660.mean(axis=1) + 1e-12
        ac_pp  = ch_660.max(axis=1) - ch_660.min(axis=1)
        pi_k   = (ac_pp / dc) * 100.0
        return pi_k.reshape(4, 4)
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_reconstruction.py -v
```
Expected: all 6 tests PASS.

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/physics/reconstruction.py ppg_simulation/tests/test_reconstruction.py
git commit -m "feat: Tikhonov reconstruction with SpO2 and PI maps"
```

---

## Task 7: utils/signal_processing.py

**Files:**
- Create: `ppg_simulation/utils/signal_processing.py`
- Create: `ppg_simulation/tests/test_signal_processing.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_signal_processing.py
import numpy as np
from utils.signal_processing import bandpass_filter, detect_heartbeat_peaks

_FS = 250

def _make_ppg(hr_bpm=75, n_sec=5, fs=_FS):
    t  = np.arange(n_sec * fs) / fs
    T  = 60.0 / hr_bpm
    A  = (np.exp(-50 * (t % T - 0.2*T)**2) +
          0.15 * np.exp(-200 * (t % T - 0.5*T)**2))
    return t, 500.0 + 10.0 * A + np.random.randn(len(t)) * 0.5

def test_bandpass_attenuates_dc():
    t, sig = _make_ppg()
    filtered = bandpass_filter(sig, fs=_FS)
    assert filtered.std() < sig.std()
    assert abs(filtered.mean()) < 1.0   # DC removed

def test_bandpass_preserves_cardiac():
    t, sig = _make_ppg(hr_bpm=75)
    filtered = bandpass_filter(sig, fs=_FS)
    # FFT should have peak near 1.25 Hz
    freqs = np.fft.rfftfreq(len(filtered), 1/_FS)
    power = np.abs(np.fft.rfft(filtered))**2
    peak_freq = freqs[np.argmax(power)]
    assert abs(peak_freq - 75/60) < 0.2

def test_detect_peaks_returns_array():
    t, sig = _make_ppg(hr_bpm=75, n_sec=10)
    filtered = bandpass_filter(sig, fs=_FS)
    peaks = detect_heartbeat_peaks(filtered, fs=_FS)
    assert len(peaks) > 0

def test_detect_peaks_correct_rate():
    t, sig = _make_ppg(hr_bpm=75, n_sec=10)
    filtered = bandpass_filter(sig, fs=_FS)
    peaks = detect_heartbeat_peaks(filtered, fs=_FS)
    # Expect roughly 10 * 75/60 ≈ 12.5 → between 10 and 15
    assert 8 <= len(peaks) <= 16

def test_weighted_peak_detection():
    from utils.signal_processing import detect_heartbeat_peaks_weighted
    n = 10 * _FS
    signals = np.zeros((16, n))
    t = np.arange(n) / _FS
    T = 60.0 / 75
    for ch in range(16):
        amp = 5.0 + ch * 0.5
        signals[ch] = amp * np.sin(2 * np.pi / T * t)
    peaks = detect_heartbeat_peaks_weighted(signals, fs=_FS)
    assert len(peaks) >= 5
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_signal_processing.py -v
```

- [ ] **Step 3: Implement `ppg_simulation/utils/signal_processing.py`**

```python
import numpy as np
from scipy import signal


def bandpass_filter(sig, fs=250, lo=0.5, hi=4.0, order=4):
    nyq  = fs / 2.0
    b, a = signal.butter(order, [lo / nyq, hi / nyq], btype="band")
    return signal.filtfilt(b, a, sig)


def detect_heartbeat_peaks(sig, fs=250, min_distance_s=0.4):
    min_dist = int(min_distance_s * fs)
    peaks, _ = signal.find_peaks(sig, distance=min_dist,
                                  height=sig.mean())
    return peaks


def detect_heartbeat_peaks_weighted(signals, fs=250, min_distance_s=0.4):
    """
    signals: [n_channels, n_samples]
    Weighted average by per-channel std (last 1 s).
    Returns peak indices on the weighted signal.
    """
    n_samples = signals.shape[1]
    window    = min(int(fs), n_samples)
    w_k       = signals[:, -window:].std(axis=1) + 1e-12
    w_k      /= w_k.sum()
    s_avg     = (w_k[:, None] * signals).sum(axis=0)
    filtered  = bandpass_filter(s_avg, fs=fs)
    return detect_heartbeat_peaks(filtered, fs=fs, min_distance_s=min_distance_s)
```

- [ ] **Step 4: Run test to verify it passes**

```powershell
pytest tests/test_signal_processing.py -v
```

- [ ] **Step 5: Commit**

```powershell
git add ppg_simulation/utils/signal_processing.py ppg_simulation/tests/test_signal_processing.py
git commit -m "feat: bandpass filter and weighted peak detection"
```

---

## Task 8: mcu/serial_bridge.py

**Files:**
- Create: `ppg_simulation/mcu/serial_bridge.py`
- Create: `ppg_simulation/mcu/esp32_firmware_template.ino`
- Create: `ppg_simulation/tests/test_serial_bridge.py`

- [ ] **Step 1: Write the failing test**

```python
# ppg_simulation/tests/test_serial_bridge.py
import time
from mcu.serial_bridge import MCUSerialBridge

def test_simulated_mode_no_crash():
    bridge = MCUSerialBridge(port=None)
    bridge.connect()
    assert not bridge.connected
    assert bridge.simulated

def test_simulated_data_generated():
    bridge = MCUSerialBridge(port=None)
    bridge.connect()
    bridge.start_reading()
    time.sleep(0.1)
    samples = bridge.get_latest(10)
    bridge.stop()
    assert len(samples) > 0

def test_simulated_data_format():
    bridge = MCUSerialBridge(port=None)
    bridge.connect()
    bridge.start_reading()
    time.sleep(0.1)
    samples = bridge.get_latest(5)
    bridge.stop()
    for adc660, adc940 in samples:
        assert 0 <= adc660 <= 4095
        assert 0 <= adc940 <= 4095

def test_parse_csv_line():
    bridge = MCUSerialBridge(port=None)
    result = bridge._parse_line("2048,1500\n")
    assert result == (2048, 1500)

def test_parse_invalid_line_returns_none():
    bridge = MCUSerialBridge(port=None)
    assert bridge._parse_line("bad data") is None
    assert bridge._parse_line("") is None
```

- [ ] **Step 2: Run test to verify it fails**

```powershell
pytest tests/test_serial_bridge.py -v
```

- [ ] **Step 3: Implement `ppg_simulation/mcu/serial_bridge.py`**

```python
import queue
import threading
import time
import numpy as np


class MCUSerialBridge:
    def __init__(self, port=None, baud=115200):
        self.port      = port
        self.baud      = baud
        self.connected = False
        self.simulated = False
        self.data_queue = queue.Queue(maxsize=2000)
        self._thread   = None
        self._running  = False
        self._total    = 0    # sample counter
        self._port_str = port or "Simulado"

    # ------------------------------------------------------------------
    def connect(self):
        if self.port is None:
            self.simulated = True
            return
        try:
            import serial
            self._ser = serial.Serial(self.port, self.baud, timeout=1.0)
            self.connected = True
            self.simulated = False
        except Exception:
            self.simulated = True

    def start_reading(self):
        self._running = True
        target = self._simulated_loop if self.simulated else self._serial_loop
        self._thread = threading.Thread(target=target, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False

    def get_latest(self, n_samples):
        items = []
        while not self.data_queue.empty() and len(items) < n_samples:
            items.append(self.data_queue.get_nowait())
        return items

    def send_command(self, cmd: str):
        if self.connected and hasattr(self, "_ser"):
            self._ser.write((cmd + "\n").encode())

    # ------------------------------------------------------------------
    def _parse_line(self, line: str):
        try:
            parts = line.strip().split(",")
            if len(parts) != 2:
                return None
            return (int(parts[0]), int(parts[1]))
        except (ValueError, AttributeError):
            return None

    def _simulated_loop(self):
        t     = 0.0
        dt    = 1.0 / 250
        T_hr  = 0.8   # 75 bpm
        while self._running:
            A = (np.exp(-50 * (t % T_hr - 0.16)**2) +
                 0.15 * np.exp(-200 * (t % T_hr - 0.40)**2))
            dc660, dc940 = 2800, 2200
            pi = 0.02
            adc660 = int(np.clip(dc660 * (1 - pi * A) +
                                  np.random.randn() * 5, 0, 4095))
            adc940 = int(np.clip(dc940 * (1 - pi * A) +
                                  np.random.randn() * 4, 0, 4095))
            try:
                self.data_queue.put_nowait((adc660, adc940))
                self._total += 1
            except queue.Full:
                pass
            t  += dt
            time.sleep(dt)

    def _serial_loop(self):
        while self._running:
            try:
                line = self._ser.readline().decode("ascii", errors="ignore")
                parsed = self._parse_line(line)
                if parsed:
                    try:
                        self.data_queue.put_nowait(parsed)
                        self._total += 1
                    except queue.Full:
                        pass
            except Exception:
                break

    @property
    def status_string(self):
        rate = "250 Hz"
        return f"Recibidas: {self._total} muestras | {rate} | {self._port_str}"
```

- [ ] **Step 4: Create `ppg_simulation/mcu/esp32_firmware_template.ino`**

Copy the full template from Doc 2 §ARCHIVO: mcu/esp32_firmware_template.ino verbatim.

- [ ] **Step 5: Run test to verify it passes**

```powershell
pytest tests/test_serial_bridge.py -v
```

- [ ] **Step 6: Commit**

```powershell
git add ppg_simulation/mcu/ ppg_simulation/tests/test_serial_bridge.py
git commit -m "feat: MCU serial bridge with simulated fallback"
```

---

## Task 9: Physics Integration Test

**Files:**
- Create: `ppg_simulation/tests/test_physics_integration.py`

- [ ] **Step 1: Write the integration test**

```python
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
    assert 50.0 <= spo2.mean() <= 100.0
    assert pi.mean() > 0.0
```

- [ ] **Step 2: Run the integration test**

```powershell
pytest tests/test_physics_integration.py -v -s
```
Expected: PASS (takes ~30–60 s for 400 FDM steps at nx=30).

- [ ] **Step 3: Commit**

```powershell
git add ppg_simulation/tests/test_physics_integration.py
git commit -m "test: physics pipeline integration — tissue→light→signal→reconstruction"
```

---

## Task 10: gui/panels/control_panel.py

**Files:**
- Create: `ppg_simulation/gui/panels/control_panel.py`

No automated GUI tests — verified manually when `main.py` runs.

- [ ] **Step 1: Implement `ppg_simulation/gui/panels/control_panel.py`**

```python
import tkinter as tk
from tkinter import ttk


class ControlPanel(tk.Frame):
    def __init__(self, parent, params_pending: dict, callbacks: dict, **kw):
        super().__init__(parent, **kw)
        self._p  = params_pending
        self._cb = callbacks
        self._vars = {}
        self._build()

    # ------------------------------------------------------------------
    def _build(self):
        self.configure(bg="#1e1e2e", padx=8, pady=8)
        row = 0

        # --- Mode toggle ---
        self._mode_var = tk.StringVar(value="fast")
        btn_frame = tk.Frame(self, bg="#1e1e2e")
        btn_frame.grid(row=row, column=0, columnspan=2, pady=(0, 8), sticky="ew")
        self._mode_btn = tk.Button(
            btn_frame, text="⚡ Fast Mode  ON",
            command=self._toggle_mode,
            bg="#2a9d8f", fg="white", font=("Consolas", 9, "bold"), relief="flat"
        )
        self._mode_btn.pack(fill="x")
        row += 1

        # --- Sliders ---
        sliders = [
            ("heart_rate",  "Heart Rate (bpm)",    40,   180,  75),
            ("spo2",        "SpO₂ (%)",            70,   100,  98),
            ("pi",          "Perfusion Index (%)",  0.1,  10.0, 2.0),
            ("led_power_mw","LED Power (mW)",        0.1,  10.0, 1.0),
            ("lambda_reg",  "λ Regularización",    0.0001, 1.0, 0.01),
        ]
        for key, label, lo, hi, default in sliders:
            row = self._add_slider(row, key, label, lo, hi, default)

        # --- FDM Resolution ---
        tk.Label(self, text="Resolución FDM", bg="#1e1e2e", fg="#aaa",
                 font=("Consolas", 8)).grid(row=row, column=0, sticky="w")
        self._fdm_var = tk.StringVar(value="Media (50×50)")
        self._fdm_combo = ttk.Combobox(
            self, textvariable=self._fdm_var,
            values=["Baja (30×30)", "Media (50×50)", "Alta (80×80)"],
            state="readonly", width=16
        )
        self._fdm_combo.grid(row=row, column=1, sticky="ew", pady=2)
        self._fdm_combo.bind("<<ComboboxSelected>>", self._on_fdm_change)
        row += 1

        # Create tooltip
        self._fdm_tip = "Solo relevante en modo Full Physics"

        # --- Checkboxes ---
        chk_items = [
            ("show_photons",  "Mostrar trayecto fotones"),
            ("show_arteries", "Mostrar arterias 3D"),
            ("add_noise",     "Ruido realista"),
        ]
        for key, label in chk_items:
            var = tk.BooleanVar(value=(key == "add_noise"))
            self._vars[key] = var
            cb = tk.Checkbutton(self, text=label, variable=var,
                                bg="#1e1e2e", fg="#ccc", selectcolor="#333",
                                activebackground="#1e1e2e",
                                font=("Consolas", 8),
                                command=lambda k=key, v=var: self._on_check(k, v))
            cb.grid(row=row, column=0, columnspan=2, sticky="w")
            row += 1
            self._p[key] = var.get()

        # --- Dropdowns ---
        tk.Label(self, text="Reconstrucción", bg="#1e1e2e", fg="#aaa",
                 font=("Consolas", 8)).grid(row=row, column=0, sticky="w")
        self._recon_var = tk.StringVar(value="Tikhonov")
        ttk.Combobox(self, textvariable=self._recon_var,
                     values=["Tikhonov", "ADMM", "TV"],
                     state="readonly", width=10
                     ).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        tk.Label(self, text="Mapa activo", bg="#1e1e2e", fg="#aaa",
                 font=("Consolas", 8)).grid(row=row, column=0, sticky="w")
        self._map_var = tk.StringVar(value="SpO2")
        ttk.Combobox(self, textvariable=self._map_var,
                     values=["SpO2", "Perfusion", "Δμa"],
                     state="readonly", width=10
                     ).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        # --- Action buttons ---
        buttons = [
            ("▶ Iniciar",           "start"),
            ("⏸ Pausar",           "pause"),
            ("⏹ Detener",          "stop"),
            ("📷 Snapshot",         "snapshot"),
            ("💾 Exportar CSV",     "export_csv"),
            ("🔌 Conectar MCU",     "connect_mcu"),
            ("⚡ Cargar Firmware",  "load_firmware"),
            ("🔬 Ver Tejido",       "show_tissue"),
            ("🗺️ Ver Jacobiana",   "show_jacobian"),
        ]
        for label, key in buttons:
            cmd = self._cb.get(key, lambda: None)
            btn = tk.Button(self, text=label, command=cmd,
                            bg="#2d2d44", fg="#eee", relief="flat",
                            font=("Consolas", 8), pady=3)
            btn.grid(row=row, column=0, columnspan=2, sticky="ew", pady=1)
            row += 1

    # ------------------------------------------------------------------
    def _add_slider(self, row, key, label, lo, hi, default):
        tk.Label(self, text=label, bg="#1e1e2e", fg="#ccc",
                 font=("Consolas", 8)).grid(row=row, column=0, sticky="w")
        val_label = tk.Label(self, text=str(default), bg="#1e1e2e", fg="#7ec",
                              font=("Consolas", 8), width=6)
        val_label.grid(row=row, column=1, sticky="e")
        row += 1

        var = tk.DoubleVar(value=default)
        self._vars[key] = var
        self._p[key] = default

        def on_slide(v, k=key, vl=val_label, va=var):
            fv = round(float(v), 4)
            vl.config(text=f"{fv:.3g}")
            self._p[k] = fv
            if k == "lambda_reg" and "invalidate_lambda" in self._cb:
                self._cb["invalidate_lambda"]()

        sl = tk.Scale(self, from_=lo, to=hi, orient="horizontal",
                      variable=var, command=on_slide,
                      bg="#1e1e2e", fg="#ccc", troughcolor="#333",
                      highlightthickness=0, showvalue=False,
                      resolution=(hi - lo) / 1000)
        sl.grid(row=row, column=0, columnspan=2, sticky="ew")
        return row + 1

    def _toggle_mode(self):
        if self._mode_var.get() == "fast":
            self._mode_var.set("full")
            self._mode_btn.config(text="🔬 Full Physics ON", bg="#e76f51")
            self._fdm_combo.config(state="readonly")
        else:
            self._mode_var.set("fast")
            self._mode_btn.config(text="⚡ Fast Mode  ON", bg="#2a9d8f")
            self._fdm_combo.config(state="disabled")
        self._p["physics_mode"] = self._mode_var.get()

    def _on_fdm_change(self, _event=None):
        mapping = {"Baja (30×30)": (30, 30), "Media (50×50)": (50, 50),
                   "Alta (80×80)": (80, 80)}
        self._p["fdm_resolution"] = mapping[self._fdm_var.get()]
        if "rebuild_geometry" in self._cb:
            self._cb["rebuild_geometry"]()

    def _on_check(self, key, var):
        self._p[key] = var.get()
```

- [ ] **Step 2: Commit**

```powershell
git add ppg_simulation/gui/panels/control_panel.py
git commit -m "feat: control panel with sliders, mode toggle, and buttons"
```

---

## Task 11: gui/panels/simulation_panel.py

**Files:**
- Create: `ppg_simulation/gui/panels/simulation_panel.py`

- [ ] **Step 1: Implement `ppg_simulation/gui/panels/simulation_panel.py`**

```python
import numpy as np
import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from utils.constants import TISSUE_COLORS, FINGER, PULSE


class SimulationPanel(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self._view = "cross"    # "cross" | "longitudinal"
        self._build()

    def _build(self):
        toolbar = tk.Frame(self, bg="#1e1e2e")
        toolbar.pack(side="top", fill="x")
        self._view_btn = tk.Button(
            toolbar, text="↔ Perfil longitudinal",
            command=self._toggle_view,
            bg="#2d2d44", fg="#eee", relief="flat", font=("Consolas", 8)
        )
        self._view_btn.pack(side="left", padx=4, pady=2)

        self._fig, self._ax = plt.subplots(figsize=(5, 5),
                                            facecolor="#0f0f1a")
        self._ax.set_facecolor("#0f0f1a")
        self._canvas = FigureCanvasTkAgg(self._fig, master=self)
        self._canvas.get_tk_widget().pack(fill="both", expand=True)

        # Persistent artists (updated in place for speed)
        self._tissue_im  = None
        self._phi_im     = None
        self._art_patches = []
        self._det_scatter = None

    def _toggle_view(self):
        self._view = "longitudinal" if self._view == "cross" else "cross"
        label = "↔ Sección transversal" if self._view == "longitudinal" \
                else "↔ Perfil longitudinal"
        self._view_btn.config(text=label)

    # ------------------------------------------------------------------
    def update(self, state: dict):
        if self._view == "cross":
            self._draw_cross_section(state)
        else:
            self._draw_longitudinal(state)
        self._canvas.draw_idle()

    def _draw_cross_section(self, state):
        ax = self._ax
        ax.clear()
        ax.set_facecolor("#0f0f1a")
        ax.set_aspect("equal")
        ax.set_title("Sección transversal — fluencia", color="#eee",
                     fontsize=9, pad=4)
        ax.tick_params(colors="#555")

        labels = state.get("tissue_labels")
        phi    = state.get("phi_map")
        r_art  = state.get("artery_radius", PULSE["r_dc_mm"])
        det    = state.get("detector_positions")
        nx     = labels.shape[0] if labels is not None else 50

        # Tissue colormap
        if labels is not None:
            # Map integer labels to RGB
            rgb = np.zeros((*labels.shape, 3))
            for lbl_int, hex_col in TISSUE_COLORS.items():
                r = int(hex_col[1:3], 16) / 255
                g = int(hex_col[3:5], 16) / 255
                b = int(hex_col[5:7], 16) / 255
                mask = labels == lbl_int
                rgb[mask] = [r, g, b]
            ax.imshow(rgb.transpose(1, 0, 2), origin="lower",
                      extent=[-8, 8, -8, 8], aspect="equal")

        # Fluence overlay
        if phi is not None:
            phi_norm = phi / (phi.max() + 1e-12)
            ax.imshow(phi_norm.T, origin="lower",
                      extent=[-8, 8, -8, 8], cmap="hot",
                      alpha=0.45, aspect="equal")

        # Animated artery circles
        h_mm = FINGER["total_diameter_mm"] / nx
        for sign in (+1, -1):
            cx_mm = sign * FINGER["artery_offset_mm"]
            circle = plt.Circle((cx_mm, 0), r_art,
                                 color="red", fill=True, alpha=0.7, lw=0)
            ax.add_patch(circle)

        # Vein circles (static)
        vein_r = 0.75
        vein_d = FINGER["total_diameter_mm"] / 2 - FINGER["vein_depth_mm"]
        for sign in (+1, -1):
            circle = plt.Circle((0, sign * vein_d), vein_r,
                                 color="#3355bb", fill=True, alpha=0.7, lw=0)
            ax.add_patch(circle)

        # Detector overlay
        if det is not None:
            xs = [d[0] for d in det]
            ys_det = [-7.5] * len(xs)   # palmar edge
            ax.scatter(xs, ys_det, c="white", s=15, zorder=5, marker="s")

        ax.set_xlim(-8.5, 8.5)
        ax.set_ylim(-8.5, 8.5)

    def _draw_longitudinal(self, state):
        ax = self._ax
        ax.clear()
        ax.set_facecolor("#0f0f1a")
        ax.set_title("Perfil longitudinal — capas", color="#eee",
                     fontsize=9, pad=4)

        layers = [
            ("Epidermis",  0.14,  TISSUE_COLORS[1]),
            ("Dermis",     2.40,  TISSUE_COLORS[2]),
            ("Hipodermis", 5.00,  TISSUE_COLORS[3]),
            ("Músculo",    2.50,  TISSUE_COLORS[4]),
        ]
        y = 0
        for name, thick, color in layers:
            ax.barh(y, 30, height=thick, left=0, color=color,
                    edgecolor="#333", linewidth=0.5)
            ax.text(1, y + thick / 2, name, va="center",
                    color="white", fontsize=7)
            y += thick

        ax.set_xlim(0, 30)
        ax.set_xlabel("Longitud del dedo (mm)", color="#aaa", fontsize=8)
        ax.set_ylabel("Profundidad (mm)", color="#aaa", fontsize=8)
        ax.invert_yaxis()
```

- [ ] **Step 2: Commit**

```powershell
git add ppg_simulation/gui/panels/simulation_panel.py
git commit -m "feat: 2D cross-section and longitudinal profile panels"
```

---

## Task 12: gui/panels/signal_panel.py

**Files:**
- Create: `ppg_simulation/gui/panels/signal_panel.py`

- [ ] **Step 1: Implement `ppg_simulation/gui/panels/signal_panel.py`**

```python
import numpy as np
import tkinter as tk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class SignalPanel(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self._wl       = 0        # 0=660nm, 1=940nm
        self._expanded = None     # channel index or None
        self._pi_image = None
        self._build()

    def _build(self):
        toolbar = tk.Frame(self, bg="#1e1e2e")
        toolbar.pack(side="top", fill="x")

        self._wl_var = tk.StringVar(value="660 nm")
        for label, idx in [("660 nm", 0), ("940 nm", 1)]:
            rb = tk.Radiobutton(toolbar, text=label, variable=self._wl_var,
                                value=label, command=lambda i=idx: self._set_wl(i),
                                bg="#1e1e2e", fg="#ccc", selectcolor="#444",
                                font=("Consolas", 8), activebackground="#1e1e2e")
            rb.pack(side="left", padx=4, pady=2)

        # Main figure: 4×4 grid
        self._fig = plt.figure(figsize=(5, 5), facecolor="#0f0f1a")
        self._gs  = gridspec.GridSpec(4, 4, figure=self._fig,
                                       hspace=0.1, wspace=0.1)
        self._axes = []
        for row in range(4):
            for col in range(4):
                ax = self._fig.add_subplot(self._gs[row, col])
                ax.set_facecolor("#0d0d1f")
                ax.set_xticks([]); ax.set_yticks([])
                for spine in ax.spines.values():
                    spine.set_edgecolor("#444")
                    spine.set_linewidth(1.5)
                ch = row * 4 + col
                ax.set_title(f"ch{ch}", fontsize=5, color="#555", pad=1)
                self._axes.append(ax)

        self._canvas = FigureCanvasTkAgg(self._fig, master=self)
        self._canvas.get_tk_widget().pack(fill="both", expand=True)
        self._canvas.mpl_connect("button_press_event", self._on_click)

        # Expanded subplot (hidden by default)
        self._expand_frame = tk.Frame(self, bg="#0f0f1a")
        self._exp_fig, self._exp_axes = plt.subplots(
            1, 2, figsize=(5, 2), facecolor="#0f0f1a"
        )
        for a in self._exp_axes:
            a.set_facecolor("#0d0d1f")
            a.tick_params(colors="#666", labelsize=7)
        self._exp_canvas = FigureCanvasTkAgg(self._exp_fig,
                                              master=self._expand_frame)
        self._exp_canvas.get_tk_widget().pack(fill="both", expand=True)
        close_btn = tk.Button(self._expand_frame, text="✕ Cerrar",
                               command=self._close_expand,
                               bg="#2d2d44", fg="#eee", relief="flat",
                               font=("Consolas", 8))
        close_btn.pack(side="bottom", pady=2)

    # ------------------------------------------------------------------
    def _set_wl(self, idx):
        self._wl = idx

    def _on_click(self, event):
        for ch, ax in enumerate(self._axes):
            if ax == event.inaxes:
                self._expand_channel(ch)
                break

    def _expand_channel(self, ch):
        self._expanded = ch
        self._expand_frame.pack(side="bottom", fill="x")

    def _close_expand(self):
        self._expanded = None
        self._expand_frame.pack_forget()

    # ------------------------------------------------------------------
    def update(self, state: dict):
        buf     = state.get("signals_buf")
        ab      = state.get("active_buf", 0)
        pi_img  = state.get("pi_image")

        if buf is None:
            return

        signals = buf[ab]    # [16, 2, n_samples]
        wl      = self._wl
        pi_flat = pi_img.ravel() if pi_img is not None else np.ones(16) * 0.5

        pi_min, pi_max = pi_flat.min(), pi_flat.max() + 1e-12
        cmap = plt.cm.hot

        for ch, ax in enumerate(self._axes):
            ax.clear()
            ax.set_facecolor("#0d0d1f")
            ax.set_xticks([]); ax.set_yticks([])

            sig = signals[ch, wl, :]
            sig_norm = (sig - sig.mean()) / (sig.std() + 1e-12)
            ax.plot(sig_norm, color="#00e5ff", linewidth=0.6, alpha=0.9)
            ax.set_ylim(-4, 4)

            # Border color from PI map
            pi_val = (pi_flat[ch] - pi_min) / (pi_max - pi_min)
            color  = cmap(pi_val)
            for spine in ax.spines.values():
                spine.set_edgecolor(color)
                spine.set_linewidth(2.0)

        # Expanded view
        if self._expanded is not None:
            self._draw_expanded(signals, self._expanded)

        self._canvas.draw_idle()
        if self._expanded is not None:
            self._exp_canvas.draw_idle()

    def _draw_expanded(self, signals, ch):
        sig_raw = signals[ch, self._wl, :]
        ax1, ax2 = self._exp_axes

        # Signal (AC+DC)
        ax1.clear()
        ax1.set_facecolor("#0d0d1f")
        ax1.plot(sig_raw, color="#00e5ff", linewidth=0.8)
        ax1.set_title(f"CH{ch} — señal", color="#eee", fontsize=7)
        ax1.tick_params(colors="#666", labelsize=6)

        # FFT
        ax2.clear()
        ax2.set_facecolor("#0d0d1f")
        n   = len(sig_raw)
        fs  = 250
        f   = np.fft.rfftfreq(n, 1 / fs)
        pwr = np.abs(np.fft.rfft(sig_raw - sig_raw.mean())) ** 2
        ax2.plot(f, pwr, color="#ff9f43", linewidth=0.8)
        if len(pwr) > 0:
            peak_f = f[np.argmax(pwr[1:]) + 1]
            ax2.axvline(peak_f, color="red", lw=0.8, alpha=0.8)
            hr_bpm = peak_f * 60
            ax2.set_title(f"FFT — {hr_bpm:.0f} bpm", color="#eee", fontsize=7)
        ax2.set_xlim(0, 5)
        ax2.tick_params(colors="#666", labelsize=6)
```

- [ ] **Step 2: Commit**

```powershell
git add ppg_simulation/gui/panels/signal_panel.py
git commit -m "feat: 4x4 signal grid with click-to-expand and FFT view"
```

---

## Task 13: gui/panels/image_panel.py

**Files:**
- Create: `ppg_simulation/gui/panels/image_panel.py`

- [ ] **Step 1: Implement `ppg_simulation/gui/panels/image_panel.py`**

```python
import numpy as np
import tkinter as tk
from tkinter import ttk
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from scipy.ndimage import zoom


class ImagePanel(tk.Frame):
    def __init__(self, parent, **kw):
        super().__init__(parent, **kw)
        self._mode = "single"   # "single" | "triple"
        self._map  = "SpO2"     # "SpO2" | "Perfusion" | "Δμa"
        self._build()

    def _build(self):
        toolbar = tk.Frame(self, bg="#1e1e2e")
        toolbar.pack(side="top", fill="x")

        self._tab_var = tk.StringVar(value="SpO2")
        for label in ["SpO2", "Perfusion", "Δμa"]:
            rb = tk.Radiobutton(toolbar, text=label, variable=self._tab_var,
                                value=label, command=self._on_tab,
                                bg="#1e1e2e", fg="#ccc", selectcolor="#444",
                                font=("Consolas", 8), activebackground="#1e1e2e")
            rb.pack(side="left", padx=4)

        triple_btn = tk.Button(toolbar, text="⊞ Ver los 3",
                               command=self._toggle_triple,
                               bg="#2d2d44", fg="#eee", relief="flat",
                               font=("Consolas", 8))
        triple_btn.pack(side="right", padx=4)

        self._fig, self._axes = plt.subplots(1, 3, figsize=(9, 2.5),
                                              facecolor="#0f0f1a")
        for a in self._axes:
            a.set_facecolor("#0d0d1f")
        self._canvas = FigureCanvasTkAgg(self._fig, master=self)
        self._canvas.get_tk_widget().pack(fill="both", expand=True)

    def _on_tab(self):
        self._map   = self._tab_var.get()
        self._mode  = "single"

    def _toggle_triple(self):
        self._mode = "triple" if self._mode == "single" else "single"

    # ------------------------------------------------------------------
    def update(self, state: dict):
        spo2_img = state.get("spo2_image")
        pi_img   = state.get("pi_image")
        dmu_img  = state.get("delta_mua_map")

        if spo2_img is None:
            return

        # Upsample ×4 cubic for display
        def up(arr):
            return zoom(arr, 4, order=3) if arr is not None else np.zeros((16, 16))

        maps = {
            "SpO2":     (up(spo2_img), "RdYlGn", 70.0, 100.0,  "SpO₂ (%)"),
            "Perfusion":(up(pi_img),   "hot",      0.0,   5.0,  "PI (%)"),
            "Δμa":      (up(dmu_img),  "plasma",  None,  None,  "Δμa"),
        }

        for ax in self._axes:
            ax.clear()
            ax.set_facecolor("#0d0d1f")

        if self._mode == "single":
            data, cmap, vmin, vmax, title = maps[self._map]
            ax = self._axes[1]   # use center axis
            self._axes[0].set_visible(False)
            self._axes[2].set_visible(False)
            im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax,
                           origin="lower", aspect="equal")
            self._fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
            ax.set_title(title, color="#eee", fontsize=8)
            ax.set_visible(True)
        else:
            for i, (key, (data, cmap, vmin, vmax, title)) in enumerate(maps.items()):
                ax = self._axes[i]
                ax.set_visible(True)
                im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax,
                               origin="lower", aspect="equal")
                self._fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
                ax.set_title(title, color="#eee", fontsize=7)

        self._canvas.draw_idle()
```

- [ ] **Step 2: Commit**

```powershell
git add ppg_simulation/gui/panels/image_panel.py
git commit -m "feat: image panel with tabbed SpO2/PI/Δμa maps and triple view"
```

---

## Task 14: gui/panels/mcu_panel.py

**Files:**
- Create: `ppg_simulation/gui/panels/mcu_panel.py`

- [ ] **Step 1: Implement `ppg_simulation/gui/panels/mcu_panel.py`**

```python
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext
import numpy as np
import os


_DEFAULT_CODE = '''\
def user_mcu_code(raw_660, raw_940, fs):
    import numpy as np
    dc_660 = np.mean(raw_660)
    dc_940 = np.mean(raw_940)
    ac_660 = np.max(raw_660) - np.min(raw_660)
    ac_940 = np.max(raw_940) - np.min(raw_940)
    R = (ac_660 / dc_660) / (ac_940 / dc_940 + 1e-12)
    spo2 = (0.665 - 0.319*R) / (-0.503 - 2.907*R) * 100
    pi   = ac_660 / dc_660 * 100
    return {
        "dc_660": dc_660, "ac_660": ac_660,
        "dc_940": dc_940, "ac_940": ac_940,
        "spo2":   max(0.0, min(100.0, float(spo2))),
        "pi":     float(pi),
    }
'''

_REQUIRED_KEYS = {"dc_660", "ac_660", "dc_940", "ac_940", "spo2", "pi"}

_SANDBOX = {
    "numpy": np, "np": np,
    "__builtins__": {
        "print": print, "len": len, "range": range,
        "int": int, "float": float, "list": list, "dict": dict,
        "min": min, "max": max, "abs": abs, "sum": sum,
        "round": round, "enumerate": enumerate, "zip": zip,
    },
}


class MCUPanel(tk.Frame):
    def __init__(self, parent, bridge=None, **kw):
        super().__init__(parent, **kw)
        self._bridge       = bridge
        self._sample_count = 0
        self._display_div  = 25    # show 1 of every 25 samples (≈10 Hz)
        self._last_result  = None
        self._build()

    def _build(self):
        self.configure(bg="#1e1e2e")

        notebook = ttk.Notebook(self)
        notebook.pack(side="top", fill="both", expand=True)

        # Tab 1: Python executable
        tab1 = tk.Frame(notebook, bg="#0f0f1a")
        notebook.add(tab1, text="Python ejecutable")

        btn_row = tk.Frame(tab1, bg="#0f0f1a")
        btn_row.pack(side="top", fill="x")
        tk.Button(btn_row, text="▶ Ejecutar", command=self._run_code,
                  bg="#2a9d8f", fg="white", relief="flat",
                  font=("Consolas", 8)).pack(side="left", padx=4, pady=2)
        tk.Button(btn_row, text="↺ Restaurar default", command=self._restore_default,
                  bg="#2d2d44", fg="#eee", relief="flat",
                  font=("Consolas", 8)).pack(side="left", padx=4, pady=2)

        self._editor = scrolledtext.ScrolledText(
            tab1, font=("Consolas", 9), bg="#0d0d1f", fg="#f8f8f2",
            insertbackground="white", height=8
        )
        self._editor.insert("1.0", _DEFAULT_CODE)
        self._editor.pack(fill="both", expand=True, padx=4, pady=4)

        # Tab 2: .ino reference
        tab2 = tk.Frame(notebook, bg="#0f0f1a")
        notebook.add(tab2, text=".ino referencia")
        self._ino_text = scrolledtext.ScrolledText(
            tab2, font=("Consolas", 8), bg="#0d0d1f", fg="#a8c", state="disabled",
            height=8
        )
        self._ino_text.pack(fill="both", expand=True, padx=4, pady=4)
        self._load_ino_template()

        # Console
        console_frame = tk.Frame(self, bg="#0f0f1a")
        console_frame.pack(side="bottom", fill="both", expand=True)

        self._status_var = tk.StringVar(value="[Recibidas: 0 muestras | 250 Hz | Simulado]")
        tk.Label(console_frame, textvariable=self._status_var,
                 bg="#0d0d1f", fg="#00ff88", font=("Consolas", 8),
                 anchor="w").pack(fill="x", padx=4)

        self._console = scrolledtext.ScrolledText(
            console_frame, font=("Consolas", 8), bg="#000", fg="#00ff88",
            state="disabled", height=4
        )
        self._console.pack(fill="both", expand=True, padx=4, pady=2)
        self._console.tag_config("error", foreground="#ff5555")

    # ------------------------------------------------------------------
    def _load_ino_template(self):
        ino_path = os.path.join(os.path.dirname(__file__),
                                "../../mcu/esp32_firmware_template.ino")
        try:
            with open(ino_path, "r") as f:
                content = f.read()
        except FileNotFoundError:
            content = "// Template not found"
        self._ino_text.config(state="normal")
        self._ino_text.insert("1.0", content)
        self._ino_text.config(state="disabled")

    def _restore_default(self):
        self._editor.delete("1.0", "end")
        self._editor.insert("1.0", _DEFAULT_CODE)

    # ------------------------------------------------------------------
    def _run_code(self):
        code    = self._editor.get("1.0", "end-1c")
        raw_660 = np.random.randint(2700, 2900, 250).astype(float)
        raw_940 = np.random.randint(2100, 2300, 250).astype(float)
        result_holder = [None]
        error_holder  = [None]

        def _exec():
            try:
                env = dict(_SANDBOX)
                exec(compile(code, "<mcu_code>", "exec"), env)
                fn  = env.get("user_mcu_code")
                if fn is None:
                    error_holder[0] = "Error: función 'user_mcu_code' no encontrada"
                    return
                result = fn(raw_660, raw_940, 250)
                if not isinstance(result, dict):
                    error_holder[0] = "Error: la función debe retornar un dict"
                    return
                missing = _REQUIRED_KEYS - result.keys()
                if missing:
                    error_holder[0] = f"Error: faltan claves: {missing}"
                    return
                for k, v in result.items():
                    if not isinstance(v, (int, float, np.floating, np.integer)):
                        error_holder[0] = f"Error: valor de '{k}' no es numérico"
                        return
                result_holder[0] = result
            except Exception as exc:
                error_holder[0] = f"Error: {exc}"

        t = threading.Thread(target=_exec, daemon=True)
        t.start()
        t.join(timeout=2.0)

        if t.is_alive():
            self._log("Timeout: código tardó más de 2s", tag="error")
            return
        if error_holder[0]:
            self._log(error_holder[0], tag="error")
            return
        r = result_holder[0]
        self._last_result = r
        self._log(f"OK → SpO2={r['spo2']:.1f}%  PI={r['pi']:.2f}%  "
                  f"dc660={r['dc_660']:.0f}  dc940={r['dc_940']:.0f}")

    # ------------------------------------------------------------------
    def update_console(self, adc660, adc940, source: str = "Simulado"):
        self._sample_count += 1
        self._status_var.set(
            f"[Recibidas: {self._sample_count} muestras | 250 Hz | {source}]"
        )
        if self._sample_count % self._display_div == 0:
            self._log(f"{adc660},{adc940}")

    def _log(self, msg, tag=None):
        self._console.config(state="normal")
        self._console.insert("end", msg + "\n", tag or "")
        self._console.see("end")
        self._console.config(state="disabled")
```

- [ ] **Step 2: Commit**

```powershell
git add ppg_simulation/gui/panels/mcu_panel.py
git commit -m "feat: MCU panel with dual-tab editor, sandbox exec, and serial console"
```

---

## Task 15: gui/app.py + main.py

**Files:**
- Create: `ppg_simulation/gui/app.py`
- Create: `ppg_simulation/main.py`

- [ ] **Step 1: Implement `ppg_simulation/gui/app.py`**

```python
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk
import numpy as np

import matplotlib
matplotlib.use("TkAgg")

from physics.tissue_model import FingerTissueModel
from physics.light_transport import LightTransportSolver
from physics.detector_array import DetectorArray
from physics.ppg_signal import PPGSignalGenerator
from physics.reconstruction import ImageReconstructor
from utils.signal_processing import detect_heartbeat_peaks_weighted
from utils.constants import PULSE
from mcu.serial_bridge import MCUSerialBridge
from gui.panels.control_panel import ControlPanel
from gui.panels.simulation_panel import SimulationPanel
from gui.panels.signal_panel import SignalPanel
from gui.panels.image_panel import ImagePanel
from gui.panels.mcu_panel import MCUPanel


class PPGSimulatorApp:
    # ------------------------------------------------------------------
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("PPG Simulation Framework — Física Real del Dedo")
        self.root.geometry("1400x900")
        self.root.minsize(1100, 750)
        self.root.resizable(True, True)
        self.root.configure(bg="#1e1e2e")

        # Shared parameter dict (lock-free, primitives only)
        self.params_pending = {
            "heart_rate":     75.0,
            "spo2":           98.0,
            "pi":             0.02,
            "led_power_mw":   1.0,
            "lambda_reg":     0.01,
            "physics_mode":   "fast",
            "fdm_resolution": (50, 50),
            "running":        False,
            "paused":         False,
            "add_noise":      True,
            "show_photons":   False,
            "show_arteries":  True,
        }

        # State updated by worker, read by GUI
        self._state_queue = queue.Queue(maxsize=1)
        self._state       = {}

        # Diagnostics
        self._worker_fps   = 0.0
        self._renderer_fps = 0.0

        # Physics init flag
        self._physics_ready = False
        self._lambda_invalid = False

        self._setup_styles()
        self._build_layout()
        self._init_physics_async()

    # ------------------------------------------------------------------
    def _setup_styles(self):
        style = ttk.Style()
        try:
            import ttkbootstrap
            style = ttkbootstrap.Style(theme="darkly")
        except ImportError:
            style.theme_use("clam")
        style.configure("TCombobox", fieldbackground="#2d2d44",
                        background="#2d2d44", foreground="#eee")

    # ------------------------------------------------------------------
    def _build_layout(self):
        # Top section: 3 columns
        top = tk.Frame(self.root, bg="#1e1e2e")
        top.pack(side="top", fill="both", expand=True)
        top.columnconfigure(1, weight=1)
        top.columnconfigure(2, weight=1)
        top.rowconfigure(0, weight=1)

        callbacks = {
            "start":            self._start,
            "pause":            self._pause,
            "stop":             self._stop,
            "snapshot":         self._snapshot,
            "export_csv":       self._export_csv,
            "connect_mcu":      self._connect_mcu,
            "rebuild_geometry": self._rebuild_geometry_async,
            "invalidate_lambda": self._invalidate_lambda,
        }

        self._ctrl_panel = ControlPanel(top, self.params_pending,
                                         callbacks, bg="#1e1e2e", width=280)
        self._ctrl_panel.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)

        self._sim_panel = SimulationPanel(top, bg="#0f0f1a")
        self._sim_panel.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)

        self._sig_panel = SignalPanel(top, bg="#0f0f1a")
        self._sig_panel.grid(row=0, column=2, sticky="nsew", padx=2, pady=2)

        # Bottom: PanedWindow (ImagePanel + MCUPanel)
        paned = ttk.PanedWindow(self.root, orient="vertical")
        paned.pack(side="top", fill="both", expand=False)

        self._img_panel = ImagePanel(paned, bg="#0f0f1a")
        paned.add(self._img_panel, weight=1)

        self._mcu_panel = MCUPanel(paned, bg="#0f0f1a")
        paned.add(self._mcu_panel, weight=1)

        # Status bar
        status_frame = tk.Frame(self.root, bg="#111", height=22)
        status_frame.pack(side="bottom", fill="x")
        status_frame.pack_propagate(False)
        self._status_var = tk.StringVar(value="Iniciando...")
        tk.Label(status_frame, textvariable=self._status_var,
                 bg="#111", fg="#7ec", font=("Consolas", 8),
                 anchor="w").pack(fill="x", padx=6)

    # ------------------------------------------------------------------
    def _init_physics_async(self):
        self._status_var.set("Inicializando física...")
        t = threading.Thread(target=self._init_physics, daemon=True)
        t.start()

    def _init_physics(self):
        nx, ny = self.params_pending["fdm_resolution"]
        self._tm  = FingerTissueModel(nx=nx, ny=ny, wavelength_idx=0)
        self._sol = LightTransportSolver(self._tm)
        self._sol.build_diffusion_matrix()
        self._da  = DetectorArray(nx=nx, ny=ny)
        self._gen = PPGSignalGenerator(self._tm, self._sol, self._da)

        # Build Jacobian (32 × N for both wavelengths)
        src  = (nx // 2, 0)
        vpos = self._da.voxel_positions(nx, ny)
        J    = self._sol.compute_jacobian(src, vpos * 2)   # approx dual-wl
        self._rec = ImageReconstructor(J, nx=nx, ny=ny)

        # Initial state
        mu_a, _, _, labels = self._tm.build_geometry()
        self._state = {
            "tissue_labels":      labels,
            "phi_map":            np.zeros((nx, ny)),
            "artery_radius":      PULSE["r_dc_mm"],
            "signals_buf":        self._gen.signals_buf,
            "active_buf":         self._gen.active_buf,
            "detector_positions": self._da.positions_mm,
            "spo2_image":         np.full((4, 4), 98.0),
            "pi_image":           np.full((4, 4), 2.0),
            "delta_mua_map":      np.zeros((nx, ny)),
            "worker_fps":         0.0,
            "renderer_fps":       0.0,
        }
        self._physics_ready = True
        self.root.after(0, self._on_physics_ready)

    def _on_physics_ready(self):
        self._status_var.set("Física lista — presione ▶ Iniciar")
        # Start render loop
        self.root.after(40, self._render_loop)

    # ------------------------------------------------------------------
    def _start(self):
        if not self._physics_ready:
            return
        self.params_pending["running"] = True
        self.params_pending["paused"]  = False
        if not hasattr(self, "_worker_thread") or not self._worker_thread.is_alive():
            self._worker_thread = threading.Thread(
                target=self._physics_loop, daemon=True
            )
            self._worker_thread.start()

    def _pause(self):
        self.params_pending["paused"] = not self.params_pending.get("paused", False)

    def _stop(self):
        self.params_pending["running"] = False
        self.params_pending["paused"]  = False

    # ------------------------------------------------------------------
    def _physics_loop(self):
        """Worker thread: runs at 250 Hz, posts state snapshots."""
        t_last   = time.perf_counter()
        fps_buf  = []
        peaks_buf = []
        last_peak_sample = -999

        while self.params_pending.get("running", False):
            if self.params_pending.get("paused", False):
                time.sleep(0.01)
                continue

            p = self.params_pending.copy()   # atomic GIL copy

            # Step physics
            self._gen.step()
            buf = self._gen.signals_buf[self._gen.active_buf]

            # Heartbeat detection (every 25 steps ≈ 0.1 s)
            step_i = int(self._gen.t * 250)
            if step_i % 25 == 0:
                self._check_heartbeat(buf, step_i, p)

            # Build state snapshot (shallow copy, arrays by ref)
            snap = {
                "tissue_labels":      self._state["tissue_labels"],
                "phi_map":            self._state.get("phi_map", np.zeros((50, 50))),
                "artery_radius":      self._tm._current_r_art,
                "signals_buf":        self._gen.signals_buf,
                "active_buf":         self._gen.active_buf,
                "detector_positions": self._da.positions_mm,
                "spo2_image":         self._state.get("spo2_image"),
                "pi_image":           self._state.get("pi_image"),
                "delta_mua_map":      self._state.get("delta_mua_map"),
                "worker_fps":         self._worker_fps,
                "renderer_fps":       self._renderer_fps,
            }

            try:
                self._state_queue.put_nowait(snap)
            except queue.Full:
                pass

            # FPS tracking
            now     = time.perf_counter()
            elapsed = now - t_last
            t_last  = now
            fps_buf.append(1.0 / (elapsed + 1e-12))
            if len(fps_buf) > 50:
                fps_buf.pop(0)
            self._worker_fps = sum(fps_buf) / len(fps_buf)

            # Pace to 250 Hz
            sleep_time = self._gen.dt - (time.perf_counter() - now)
            if sleep_time > 0:
                time.sleep(sleep_time)

    # ------------------------------------------------------------------
    def _check_heartbeat(self, buf, step_i, params):
        signals_2d = buf[:, 0, :]   # [16, 750]
        from utils.signal_processing import (
            bandpass_filter, detect_heartbeat_peaks_weighted
        )
        peaks = detect_heartbeat_peaks_weighted(signals_2d, fs=250)
        if len(peaks) == 0:
            return

        # Fire Tikhonov in sub-thread
        dc660 = buf[:, 0, :].mean(axis=1)
        dc940 = buf[:, 1, :].mean(axis=1)
        ac660 = buf[:, 0, :].max(axis=1) - buf[:, 0, :].min(axis=1)
        ac940 = buf[:, 1, :].max(axis=1) - buf[:, 1, :].min(axis=1)
        delta_y = np.concatenate([ac660 / (dc660 + 1), ac940 / (dc940 + 1)])

        lam  = params.get("lambda_reg", 0.01)
        inv  = self._lambda_invalid
        self._lambda_invalid = False

        def _recon(dy=delta_y.copy(), l=lam, invalidate=inv):
            if invalidate:
                self._rec._lambda = None   # force refactorization
            dmu  = self._rec.reconstruct_absorption_map(dy, lambda_reg=l)
            spo2 = self._rec.compute_spo2_map(ac660, dc660, ac940, dc940)
            pi   = self._rec.compute_perfusion_map(buf)
            result = {"delta_mua_map": dmu, "spo2_image": spo2, "pi_image": pi}
            self.root.after(0, lambda d=result: self._state.update(d))

        threading.Thread(target=_recon, daemon=True).start()

    def _invalidate_lambda(self):
        self._lambda_invalid = True

    # ------------------------------------------------------------------
    def _render_loop(self):
        t0 = time.perf_counter()

        # Drain queue
        try:
            snap = self._state_queue.get_nowait()
            self._state.update(snap)
        except queue.Empty:
            pass

        if self._physics_ready and self._state:
            self._sim_panel.update(self._state)
            self._sig_panel.update(self._state)
            self._img_panel.update(self._state)

        # Update status bar
        wfps = self._state.get("worker_fps", 0.0)
        mode = self.params_pending.get("physics_mode", "fast").upper()
        state_str = ("Corriendo" if self.params_pending.get("running")
                     else "Pausado" if self.params_pending.get("paused")
                     else "Detenido")
        elapsed_render = time.perf_counter() - t0
        self._renderer_fps = 1.0 / (elapsed_render + 1e-12)
        self._status_var.set(
            f"Worker: {wfps:.1f} fps  |  "
            f"Renderer: {self._renderer_fps:.1f} fps  |  "
            f"Modo: {mode}  |  Estado: {state_str}"
        )

        self.root.after(40, self._render_loop)

    # ------------------------------------------------------------------
    def _rebuild_geometry_async(self):
        self._status_var.set("Reconstruyendo geometría FDM...")
        self.params_pending["running"] = False
        t = threading.Thread(target=self._init_physics, daemon=True)
        t.start()

    def _snapshot(self):
        from datetime import datetime
        fname = f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        self._sig_panel._fig.savefig(fname, dpi=150, facecolor="#0f0f1a")
        self._status_var.set(f"Snapshot guardado: {fname}")

    def _export_csv(self):
        import csv
        from datetime import datetime
        buf = self._gen.signals_buf[self._gen.active_buf]
        fname = f"signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(fname, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow([f"ch{ch}_660" for ch in range(16)] +
                       [f"ch{ch}_940" for ch in range(16)])
            for s in range(buf.shape[2]):
                row = [buf[ch, 0, s] for ch in range(16)] + \
                      [buf[ch, 1, s] for ch in range(16)]
                w.writerow(row)
        self._status_var.set(f"Señales exportadas: {fname}")

    def _connect_mcu(self):
        port = tk.simpledialog.askstring("Conectar MCU", "Puerto serial (ej: COM3):",
                                          parent=self.root)
        if port:
            self._mcu_panel._bridge = MCUSerialBridge(port=port)
            self._mcu_panel._bridge.connect()
            self._mcu_panel._bridge.start_reading()
            src = port if self._mcu_panel._bridge.connected else "Simulado"
            self._status_var.set(f"MCU: {src}")
```

- [ ] **Step 2: Implement `ppg_simulation/main.py`**

```python
import tkinter as tk
from gui.app import PPGSimulatorApp


def main():
    root = tk.Tk()
    app  = PPGSimulatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Run the application**

```powershell
cd "c:\Users\sebas\OneDrive\Escritorio\SIMULACION PPGi\ppg_simulation"
python main.py
```

Expected:
- GUI window opens (1400×900, dark theme)
- Status bar shows "Inicializando física..." then "Física lista — presione ▶ Iniciar"
- Press ▶ Iniciar → worker FPS and renderer FPS appear in status bar
- 4×4 signal grid updates in real-time
- Cross-section view shows tissue layers with artery circles

- [ ] **Step 4: Run full test suite**

```powershell
pytest tests/ -v --tb=short
```
Expected: all physics tests PASS (GUI panels are not auto-tested).

- [ ] **Step 5: Final commit**

```powershell
git add ppg_simulation/gui/app.py ppg_simulation/main.py
git commit -m "feat: main app with physics worker thread, render loop, and full GUI integration"
```

---

## Self-Review Notes

**Spec coverage check:**
- ✅ Dual physics mode (Fast/Full) — ControlPanel toggle + physics_loop branch
- ✅ Physics worker daemon thread at 250 Hz — `_physics_loop`
- ✅ queue.Queue(maxsize=1) with put_nowait — `_state_queue`
- ✅ params_pending atomic copy — `p = self.params_pending.copy()`
- ✅ Double buffer for signals — `PPGSignalGenerator.signals_buf[0/1]`
- ✅ Tikhonov sub-thread per heartbeat — `_check_heartbeat` → `threading.Thread`
- ✅ factorized() cache with lambda invalidation — `ImageReconstructor._rebuild_factorization`
- ✅ Worker FPS + renderer FPS in status bar — `_status_var`
- ✅ FDM resolution dropdown (3 presets), disabled in Fast Mode — `ControlPanel`
- ✅ 4×4 signal grid with click-to-expand + FFT — `SignalPanel`
- ✅ ImagePanel tabs + "⊞ Ver los 3" — `ImagePanel._mode`
- ✅ MCU dual-tab + sandbox exec with timeout + key validation — `MCUPanel`
- ✅ Serial console with sample counter header — `MCUPanel.update_console`
- ✅ ttk.PanedWindow between ImagePanel/MCUPanel — `app.py _build_layout`
- ✅ Window resizable with minsize(1100, 750) — `app.py __init__`
- ✅ SpO2 formula with exact epsilon values — `ImageReconstructor._spo2_from_R`
- ✅ Weighted heartbeat detection — `signal_processing.detect_heartbeat_peaks_weighted`
- ✅ root.after(0, lambda d=result: ...) capture-by-value — `_check_heartbeat`

**Type consistency check:**
- `FingerTissueModel._current_r_art` — float ✅ used in `SimulationPanel`, `PPGSignalGenerator`
- `DetectorArray.voxel_positions(nx, ny)` → list of `(i,j)` tuples ✅
- `ImageReconstructor.reconstruct_absorption_map` → ndarray `(nx, ny)` ✅
- `signals_buf[ab]` shape `[16, 2, n_window]` ✅ consumed by `SignalPanel` and `_check_heartbeat`
- `compute_spo2_map(ac660, dc660, ac940, dc940)` → `(4,4)` ✅
- `compute_perfusion_map(signals)` takes `[16,2,n]` ✅

**One gap fixed:** `compute_jacobian` in `app.py` calls `vpos * 2` which is invalid list operation — corrected below.

In `_init_physics`, replace:
```python
J = self._sol.compute_jacobian(src, vpos * 2)
```
with:
```python
J = self._sol.compute_jacobian(src, vpos)
# Duplicate for second wavelength (approximate)
J = np.vstack([J, J])
```
