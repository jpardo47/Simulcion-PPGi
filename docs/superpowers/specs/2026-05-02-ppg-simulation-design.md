# PPG Simulation Framework — Design Spec
**Date:** 2026-05-02  
**Status:** Approved by user  
**Project:** SIMULACION PPGi  

---

## 1. Overview

Python desktop application that simulates photoplethysmography (PPG) in a realistic finger model with real optical physics, a 4×4 detector array, functional image reconstruction, and a complete Tkinter GUI. Mirrors the physics approach of COMSOL (diffusion equation / Helmholtz) in discrete form (FDM).

---

## 2. Architecture

### 2.1 Threading Model

**Physics worker thread** (`daemon=True`, 250 Hz target):
- Runs the full simulation loop independently of the GUI.
- Posts state snapshots to a `queue.Queue(maxsize=1)` using `put_nowait()`.
- On `queue.Full`, discards the new frame silently — the GUI always reads the most recent state without lag accumulation.
- Snapshot is a **shallow copy** of the internal state dict (`{**state}`) before `put_nowait()`. Arrays that the worker does NOT mutate between frames are passed by reference (Jacobian, tissue labels, detector positions). Arrays that the worker DOES mutate (phi_map, artery_radius) are copied per frame.

**GUI main thread** (25 fps via `root.after(40, _render)`):
- Reads from the queue each render cycle.
- Never blocks on physics computation.
- Receives Tikhonov results via `root.after(0, lambda d=result_dict: state.update(d))` — `result_dict` captured by value at `after()` call time to avoid late-binding race.

**Tikhonov sub-thread** (fires per heartbeat or on parameter change):
- Spawned from the physics worker when a heartbeat peak is detected or `lambda_reg` changes.
- Posts result back to main thread via `root.after(0, callback)`.

**Status bar** shows worker FPS and renderer FPS separately for diagnostics.

### 2.2 Parameter Synchronization (Lock-Free)

- GUI writes slider/button changes to `params_pending` (a small dict of primitive types: int, float, str, tuple).
- Physics worker reads `current_params = params_pending.copy()` at the start of each iteration. In CPython, `.copy()` of a small dict with primitive values is atomic at the GIL level. No explicit lock needed.
- Large numpy arrays (Jacobian, geometry) are **read-only post-init** — passed by reference safely.
- `signals_arr` uses a **double buffer**: two pre-allocated arrays `signals_buf[0]` and `signals_buf[1]`. Worker writes to the inactive buffer and flips `active_buf` (integer) when done. GUI reads `signals_buf[active_buf]`. The integer flip is atomic in CPython.

### 2.3 Global State Dict (snapshot keys)

```python
{
  # Parameters (written by GUI via params_pending, read by worker)
  "heart_rate": 75,            # bpm
  "spo2": 98,                  # %
  "pi": 0.02,                  # perfusion index fraction
  "led_power_mw": 1.0,
  "lambda_reg": 0.01,
  "physics_mode": "fast",      # "fast" | "full"
  "fdm_resolution": (50, 50),  # (nx, ny)
  "running": True,
  "paused": False,

  # Read-only post-init (reference, no copy)
  "jacobian": J,               # ndarray [32, N]
  "tissue_labels": labels_map, # ndarray [nx, ny]
  "detector_positions": det_xy,# ndarray [16, 2]

  # Mutated by worker (shallow-copied in snapshot)
  "phi_map": phi_2d,           # ndarray [nx, ny] — copied per frame
  "artery_radius": r_t,        # float scalar

  # Double buffer for signals (worker writes inactive, GUI reads active)
  "signals_buf": [             # list of two pre-allocated ndarrays [16, 2, n_samples]
      np.zeros((16, 2, 750)),  # buffer 0
      np.zeros((16, 2, 750)),  # buffer 1
  ],
  "active_buf": 0,             # int — atomic flip; GUI reads signals_buf[active_buf]

  # Written by Tikhonov sub-thread via root.after callback
  "delta_mua_map": dmu_map,    # ndarray [nx, ny]
  "spo2_image": spo2_4x4,      # ndarray [4, 4]
  "pi_image": pi_4x4,          # ndarray [4, 4]

  # Diagnostics
  "worker_fps": 0.0,
  "renderer_fps": 0.0,
}
```

---

## 3. Physics Engine

### 3.1 Initialization Sequence (background thread with progress bar)

1. `FingerTissueModel.build_geometry(nx, ny)` — voxelized cylinder with 7 tissue types (epidermis, dermis, hypodermis, muscle, artery ×2, vein ×2, bone). Returns `mu_a_map`, `mu_sp_map`, `n_map`, `tissue_labels`.
2. `LightTransportSolver.build_diffusion_matrix()` — builds static sparse FDM matrix with Robin boundary conditions. Uses `scipy.sparse`.
3. `LightTransportSolver.compute_jacobian()` — computes J [32×N] (16 channels × 2 wavelengths). Most expensive step; cached to disk (numpy `.npz`) keyed by `(nx, ny, fdm_resolution)`.
4. `ImageReconstructor.__init__(J)` — pre-factorizes `(J^T J + λ L^T L)` using `scipy.sparse.linalg.factorized()`. Cache invalidated when `lambda_reg` changes.

FDM resolution dropdown disables during initialization. Progress bar shown in status bar area.

### 3.2 Runtime Loop — Fast Mode (default)

```
Each iteration (250 Hz):
  t → A(t) [pulse waveform] → r_art(t) = r_dc + delta_r * A(t)
  → modulate pre-computed DC signals: I_k(t) = I_k_DC * (1 - Δμa * L_eff_k * A(t))
  → add gaussian noise (SNR = 40 dB)
  → convert to ADC counts
  → write to inactive signals_buf; flip active_buf
```

### 3.3 Runtime Loop — Full Physics Mode

```
Each iteration (250 Hz):
  t → r_art(t) → rebuild mu_a_map (only artery voxels change)
  → update sparse matrix diagonal (absorption term)
  → spsolve → phi_map [nx, ny]
  → integrate phi over detector areas → signals
  → add noise → ADC counts → double buffer
```

Resolution dropdown is enabled only in Full Physics mode. Tooltip: `'Solo relevante en modo Full Physics'`.

### 3.4 Pulse Waveform

```python
T = 60 / heart_rate  # cycle period
t_mod = t % T        # time within cycle
A(t) = exp(-50*(t_mod - 0.20*T)**2) + 0.15*exp(-200*(t_mod - 0.50*T)**2)
A_normalized = A / max(A)  # in [0, 1]
```

Parameters from Doc 1 §3: `alpha1=50`, `alpha2=200`, `beta=0.15`, `t_sys=0.20T`, `t_not=0.50T`.

### 3.5 Heartbeat Detection

Detected on the weighted average of channel signals:
```python
w_k = std(s_k[-fs:])          # updated every second
s_weighted = sum(w_k * s_k) / sum(w_k)
peaks = find_peaks(s_weighted, distance=0.4*fs)
```

Weighted by amplitude std so strong channels dominate; weak channels don't degrade peak detection.

### 3.6 Tikhonov Reconstruction

Fires on: (a) heartbeat detected, or (b) `lambda_reg` slider changed.

```python
# When lambda_reg changes (cache invalidated):
A_matrix = JTJ + lambda_reg * LTL
N = nx * ny
if N <= 2500:  # Baja or Media preset (30×30=900, 50×50=2500)
    solve_fn = scipy.sparse.linalg.factorized(A_matrix)  # direct LU, reused per heartbeat
    _use_direct = True
else:          # Alta preset (80×80=6400) — LU too memory-intensive
    solve_fn = None
    _use_direct = False

# Per heartbeat:
delta_y = vector of DeltaA_k [32]  # pulsatile absorbance change
JTy = J.T @ delta_y
if _use_direct:
    x_sol = solve_fn(JTy)                              # fast cached direct solve
else:
    x_sol, _ = scipy.sparse.linalg.cg(A_matrix, JTy)  # iterative for large N
delta_mua_map = x_sol.reshape(nx, ny)
```

Result posted to main thread: `root.after(0, lambda d={"delta_mua_map": ..., "spo2_image": ..., "pi_image": ...}: state.update(d))`.

### 3.7 SpO2 and PI Maps

Per channel k (from Doc 3 §5.4):
```python
R_k = (DeltaA_k_660 / A_k_DC_660) / (DeltaA_k_940 / A_k_DC_940)
SpO2_k = (0.665 - 0.319*R_k) / (-0.503 - 2.907*R_k)  # fraction → *100 for %
PI_k   = peak_to_peak(I_k_AC) / mean(I_k_DC) * 100    # %
```

Reshaped to [4, 4] images.

### 3.8 Optical Constants

From Doc 1 §1 and Doc 2 (constants.py):

| Tissue | μa 660 | μs 660 | g 660 | μa 940 | μs 940 | g 940 |
|---|---|---|---|---|---|---|
| Epidermis | 0.23 | 20.00 | 0.80 | 0.06 | 16.00 | 0.80 |
| Dermis | 0.14 | 14.00 | 0.80 | 0.08 | 9.70 | 0.80 |
| Hypodermis | 0.36 | 11.90 | 0.80 | 0.08 | 8.90 | 0.80 |
| Muscle | 0.28 | 17.00 | 0.90 | 0.16 | 7.60 | 0.90 |
| Artery | 1.70 | 732.0 | 0.94 | 5.96 | 700.0 | 0.96 |
| Vein | 3.84 | 730.0 | 0.94 | 5.50 | 695.0 | 0.96 |
| Bone | 0.08 | 22.00 | 0.90 | 0.06 | 19.00 | 0.90 |

Extinction coefficients [mM⁻¹ cm⁻¹]: `ε_HbO2(660)=0.319`, `ε_Hb(660)=3.226`, `ε_HbO2(940)=1.168`, `ε_Hb(940)=0.665`.

---

## 4. GUI Layout

### 4.1 Window

- `root.geometry("1400x900")`, `root.minsize(1100, 750)`, `root.resizable(True, True)`
- `columnconfigure(weight=1)` on SimulationPanel and SignalPanel columns so they absorb extra space.
- Bottom sections (ImagePanel, MCUPanel) separated by a vertical `ttk.PanedWindow` — user-draggable. ImagePanel and MCUPanel have fixed minimum heights but scroll if window is too small.

### 4.2 Layout Grid

```
Row 0: [ControlPanel ~280px] [SimulationPanel flex] [SignalPanel flex]
Row 1: [ImagePanel — full width, tabs for SpO2/PI/Δμa + "⊞ Ver los 3" button]
       ↕ ttk.PanedWindow separator (draggable)
Row 2: [MCUPanel — min 280px, dual-tab editor + serial console]
Row 3: [StatusBar — worker FPS | renderer FPS | mode | state]
```

### 4.3 ControlPanel

Widgets (left panel, ~280px wide):

**Sliders:**
- Heart Rate: 40–180 bpm (default 75)
- SpO2: 70–100% (default 98)
- Perfusion Index: 0.1–10% (default 2%)
- LED Power: 0.1–10 mW (default 1.0)
- Wavelength 1: 600–700 nm (default 660)
- Wavelength 2: 850–1000 nm (default 940)
- λ regularización: 0.0001–1.0 log-scale (default 0.01)

**Dropdown:**
- Resolución FDM: `['Baja (30×30)', 'Media (50×50)', 'Alta (80×80)']` — default 'Media'. Disabled in Fast Mode. Tooltip: `'Solo relevante en modo Full Physics'`. On change: rebuild geometry + Jacobian in background thread with progress bar.

**Buttons:**
- ▶ Iniciar / ⏸ Pausar / ⏹ Detener y Resetear
- 📷 Capturar Snapshot / 💾 Exportar Señales CSV
- 🔌 Conectar MCU / ⚡ Cargar Firmware MCU
- 🔬 Ver Propiedades Tejido (popup table) / 🗺️ Ver Jacobiana
- 📐 Modo: Transmisión / Reflexión (toggle)

**Checkboxes:** Mostrar trayecto de fotones | Mostrar arterias en 3D | Ruido realista

**Dropdowns:** Reconstrucción (Tikhonov / ADMM / TV) | Mapa activo (SpO2 / Perfusion / Δμa)

**Toggle:** Fast Mode ⟷ Full Physics (prominente, cambia color del frame)

### 4.4 SimulationPanel

Main view: 2D cross-section matplotlib figure embedded via `FigureCanvasTkAgg`.

**Cross-section view (default):**
- `imshow` of tissue_labels with custom colormap (epidermis=wheat, dermis=salmon, hypodermis=goldenrod, muscle=firebrick, bone=lightgray)
- Overlay: `imshow` of phi_map with colormap `hot`, alpha=0.5
- Animated patches: two red circles (arteries) that pulse with `artery_radius`; two blue circles (veins); gray circle (bone)
- White dots at detector positions
- Updated each render frame (25 fps)

**Longitudinal profile (toggle button):**
- Side view showing layer thicknesses as horizontal bands
- Photon trajectory overlay if checkbox active (sampled random walks)

Toggle button switches between views; only one active at a time.

### 4.5 SignalPanel

4×4 grid of mini matplotlib subplots (16 subplots in one figure).

- Each cell shows AC signal of detector k, 3-second sliding window
- Y-axis normalized per channel
- Cell border color: colormap `hot` mapped to PI_k (higher PI = more red/orange)
- Toggle button above grid: `660 nm / 940 nm` — switches which wavelength is displayed in all 16 cells
- Updated each render frame

**Click to expand:** clicking any cell opens an expanded subplot below the grid showing:
- Full signal (AC + DC components)
- FFT with cardiac peak marked and labeled (bpm)
- Numeric readout: `PI = X.XX% | SpO2 = XX.X%`
- Button `✕ Cerrar` to return to grid-only view

### 4.6 ImagePanel

Full-width panel with tab selector: `[SpO2] [Perfusion] [Δμa] [⊞ Ver los 3]`

- **Single map mode** (default): active tab map fills full panel width (~840px), `imshow` 4×4 with ×4 cubic upsampling for display.
  - SpO2: colormap `RdYlGn`, range 70–100%, colorbar, numeric labels per cell
  - PI: colormap `hot`, range 0–10%, colorbar
  - Δμa: colormap `plasma`, range auto, colorbar
- **"⊞ Ver los 3" mode**: three equal subplots side by side (original layout)
- Updated per heartbeat (not per frame). Tikhonov map only when sub-thread result arrives.

### 4.7 MCUPanel

Two tabs + serial console.

**Tab 1 — Python ejecutable:**
- `tk.Text` widget, monospace font, editable
- Pre-loaded with `user_mcu_code(raw_660, raw_940, fs)` template (from Doc 2)
- Button `▶ Ejecutar`: runs code via `exec()` in sandbox:
  ```python
  sandbox = {
    "numpy": numpy, "np": numpy,
    "__builtins__": {
      "print": print, "len": len, "range": range,
      "int": int, "float": float, "list": list, "dict": dict,
      "min": min, "max": max, "abs": abs, "sum": sum,
      "round": round, "enumerate": enumerate, "zip": zip
    }
  }
  exec(code, sandbox)
  ```
- Execution runs in a `Thread` with `join(timeout=2.0)`. If timeout: show `'Timeout: código tardó más de 2s'` in red.
- Result validation: must be `dict` with exactly keys `{dc_660, ac_660, dc_940, ac_940, spo2, pi}`, all numeric. Missing or non-numeric keys show specific error in console. Error does NOT propagate to physics worker.
- Button `↺ Restaurar default`: reloads original template.

**Tab 2 — .ino referencia:**
- `tk.Text` read-only, monospace, loads `mcu/esp32_firmware_template.ino`
- Visual reference only, not executable

**Serial console:**
- `tk.Text` read-only, black background, green text, red for errors
- Fixed header line (non-scrolling): `[Recibidas: XXXX muestras | 250 Hz | COM3]` (or `Simulado` if no MCU)
- Body: data subsampled to 10 Hz for display, format `ADC_660, ADC_940`
- Scrollbar, minimum 4 lines height
- Separated from tabs by draggable `ttk.PanedWindow`

### 4.8 StatusBar

Persistent bottom bar:
```
Worker: XX.X fps  |  Renderer: XX.X fps  |  Modo: Fast/Full  |  Estado: Corriendo/Pausado/Detenido
```

---

## 5. MCU Serial Bridge

`MCUSerialBridge` (`mcu/serial_bridge.py`):
- Tries to connect on given port at 115200 baud via `pyserial`.
- On failure: silently falls back to simulated mode (physics worker generates identical format).
- Background read thread (`daemon=True`) pushes parsed `(adc660, adc940)` tuples to `queue.Queue(maxsize=2000)`.
- `get_latest(n)`: returns last n samples from queue.
- `send_command(cmd)`: writes `cmd + '\n'` to serial.
- Protocol: `"ADC_660,ADC_940\n"` per sample at 250 Hz; commands `SET_HR:N`, `SET_LED:NNN`, `GET_PARAMS`.

---

## 6. File Structure

```
ppg_simulation/
├── main.py
├── gui/
│   ├── __init__.py
│   ├── app.py
│   └── panels/
│       ├── __init__.py
│       ├── control_panel.py
│       ├── simulation_panel.py
│       ├── signal_panel.py
│       ├── image_panel.py
│       └── mcu_panel.py
├── physics/
│   ├── __init__.py
│   ├── tissue_model.py
│   ├── light_transport.py
│   ├── ppg_signal.py
│   ├── detector_array.py
│   └── reconstruction.py
├── mcu/
│   ├── __init__.py
│   ├── esp32_firmware_template.ino
│   ├── stm32_firmware_template.c
│   └── serial_bridge.py
├── utils/
│   ├── __init__.py
│   ├── constants.py
│   └── signal_processing.py
├── requirements.txt
└── README.md
```

Note: `physics/constants.py` from Doc 2 maps to `utils/constants.py` in the actual structure.

---

## 7. Implementation Order

1. `utils/constants.py` — all optical properties, geometry, extinction coefficients
2. `physics/tissue_model.py` — geometry builder, pulse waveform
3. `physics/light_transport.py` — FDM matrix, spsolve, Jacobian
4. `physics/ppg_signal.py` — signal generator, double buffer
5. `physics/detector_array.py` — 4×4 array geometry, ADC conversion (R_λ, R_TIA, 12-bit quantization)
6. `physics/reconstruction.py` — Tikhonov, SpO2 map, PI map
7. `utils/signal_processing.py` — bandpass filter, peak detection (weighted)
8. `mcu/serial_bridge.py` — serial bridge with simulated fallback
9. `gui/panels/control_panel.py`
10. `gui/panels/simulation_panel.py`
11. `gui/panels/signal_panel.py`
12. `gui/panels/image_panel.py`
13. `gui/panels/mcu_panel.py`
14. `gui/app.py` — main window, layout, physics worker thread, render loop
15. `main.py` — entry point

---

## 8. Dependencies

```
numpy>=1.24
scipy>=1.11
matplotlib>=3.7
pyserial>=3.5
ttkbootstrap>=1.10
numba>=0.57
```

`tkinter` is Python stdlib (no install needed).

---

## 9. Verification Criteria

- `python main.py` opens GUI without errors
- Iniciar/Pausar/Detener buttons function correctly
- Plots update at ~25 fps (renderer FPS shown in status bar)
- Fast Mode and Full Physics mode both run; toggle switches smoothly
- FDM resolution dropdown disabled in Fast Mode
- 4×4 signal grid updates in real-time; click-to-expand works
- ImagePanel tabs switch between SpO2/PI/Δμa; "⊞ Ver los 3" works
- MCU panel exec sandbox: timeout enforced, key validation works
- Serial console header counter increments; falls back to simulated if no MCU
- Tikhonov map updates per heartbeat; forced update on lambda_reg slider change
- Window resizes correctly; PanedWindow separator is draggable
