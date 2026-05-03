import queue
import threading
import time
import tkinter as tk
from tkinter import ttk, simpledialog
import numpy as np

import matplotlib
matplotlib.use("TkAgg")

from physics.tissue_model import FingerTissueModel
from physics.light_transport import LightTransportSolver
from physics.detector_array import DetectorArray
from physics.ppg_signal import PPGSignalGenerator
from physics.reconstruction import ImageReconstructor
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

        self._state_queue    = queue.Queue(maxsize=1)
        self._state          = {}
        self._worker_fps     = 0.0
        self._renderer_fps   = 0.0
        self._physics_ready  = False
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
        top = tk.Frame(self.root, bg="#1e1e2e")
        top.pack(side="top", fill="both", expand=True)
        top.columnconfigure(1, weight=1)
        top.columnconfigure(2, weight=1)
        top.rowconfigure(0, weight=1)

        callbacks = {
            "start":             self._start,
            "pause":             self._pause,
            "stop":              self._stop,
            "snapshot":          self._snapshot,
            "export_csv":        self._export_csv,
            "connect_mcu":       self._connect_mcu,
            "rebuild_geometry":  self._rebuild_geometry_async,
            "invalidate_lambda": self._invalidate_lambda,
        }

        self._ctrl_panel = ControlPanel(top, self.params_pending,
                                        callbacks, bg="#1e1e2e", width=280)
        self._ctrl_panel.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)

        self._sim_panel = SimulationPanel(top, bg="#0f0f1a")
        self._sim_panel.grid(row=0, column=1, sticky="nsew", padx=2, pady=2)

        self._sig_panel = SignalPanel(top, bg="#0f0f1a")
        self._sig_panel.grid(row=0, column=2, sticky="nsew", padx=2, pady=2)

        paned = ttk.PanedWindow(self.root, orient="vertical")
        paned.pack(side="top", fill="both", expand=False)

        self._img_panel = ImagePanel(paned, bg="#0f0f1a")
        paned.add(self._img_panel, weight=1)

        self._mcu_panel = MCUPanel(paned, bg="#0f0f1a")
        paned.add(self._mcu_panel, weight=1)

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

        # Build Jacobian (32 × N for both wavelengths — approx. duplicate)
        src  = (nx // 2, 0)
        vpos = self._da.voxel_positions(nx, ny)
        J    = self._sol.compute_jacobian(src, vpos)
        J    = np.vstack([J, J])
        self._rec = ImageReconstructor(J, nx=nx, ny=ny)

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
        t_last  = time.perf_counter()
        fps_buf = []

        while self.params_pending.get("running", False):
            if self.params_pending.get("paused", False):
                time.sleep(0.01)
                continue

            p = self.params_pending.copy()

            self._gen.step()
            buf = self._gen.signals_buf[self._gen.active_buf]

            step_i = int(self._gen.t * 250)
            if step_i % 25 == 0:
                self._check_heartbeat(buf, p)

            snap = {
                "tissue_labels":      self._state.get("tissue_labels"),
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

            now     = time.perf_counter()
            elapsed = now - t_last
            t_last  = now
            fps_buf.append(1.0 / (elapsed + 1e-12))
            if len(fps_buf) > 50:
                fps_buf.pop(0)
            self._worker_fps = sum(fps_buf) / len(fps_buf)

            sleep_time = self._gen.dt - (time.perf_counter() - now)
            if sleep_time > 0:
                time.sleep(sleep_time)

    # ------------------------------------------------------------------
    def _check_heartbeat(self, buf, params):
        from utils.signal_processing import detect_heartbeat_peaks_weighted
        peaks = detect_heartbeat_peaks_weighted(buf[:, 0, :], fs=250)
        if len(peaks) == 0:
            return

        dc660   = buf[:, 0, :].mean(axis=1)
        dc940   = buf[:, 1, :].mean(axis=1)
        ac660   = buf[:, 0, :].max(axis=1) - buf[:, 0, :].min(axis=1)
        ac940   = buf[:, 1, :].max(axis=1) - buf[:, 1, :].min(axis=1)
        delta_y = np.concatenate([ac660 / (dc660 + 1), ac940 / (dc940 + 1)])

        lam = params.get("lambda_reg", 0.01)
        inv = self._lambda_invalid
        self._lambda_invalid = False

        def _recon(dy=delta_y.copy(), l=lam, invalidate=inv,
                   _ac660=ac660, _dc660=dc660, _ac940=ac940, _dc940=dc940,
                   _buf=buf):
            if invalidate:
                self._rec._lambda = None
            dmu    = self._rec.reconstruct_absorption_map(dy, lambda_reg=l)
            spo2   = self._rec.compute_spo2_map(_ac660, _dc660, _ac940, _dc940)
            pi_map = self._rec.compute_perfusion_map(_buf)
            result = {"delta_mua_map": dmu, "spo2_image": spo2, "pi_image": pi_map}
            self.root.after(0, lambda d=result: self._state.update(d))

        threading.Thread(target=_recon, daemon=True).start()

    def _invalidate_lambda(self):
        self._lambda_invalid = True

    # ------------------------------------------------------------------
    def _render_loop(self):
        t0 = time.perf_counter()

        try:
            snap = self._state_queue.get_nowait()
            self._state.update(snap)
        except queue.Empty:
            pass

        if self._physics_ready and self._state:
            self._sim_panel.update(self._state)
            self._sig_panel.update(self._state)
            self._img_panel.update(self._state)

        wfps      = self._state.get("worker_fps", 0.0)
        mode      = self.params_pending.get("physics_mode", "fast").upper()
        state_str = ("Corriendo" if self.params_pending.get("running")
                     else "Pausado" if self.params_pending.get("paused")
                     else "Detenido")
        elapsed_render     = time.perf_counter() - t0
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
        if not hasattr(self, "_gen"):
            return
        buf   = self._gen.signals_buf[self._gen.active_buf]
        fname = f"signals_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(fname, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow([f"ch{ch}_660" for ch in range(16)] +
                       [f"ch{ch}_940" for ch in range(16)])
            for s in range(buf.shape[2]):
                row = ([buf[ch, 0, s] for ch in range(16)] +
                       [buf[ch, 1, s] for ch in range(16)])
                w.writerow(row)
        self._status_var.set(f"Señales exportadas: {fname}")

    def _connect_mcu(self):
        port = simpledialog.askstring("Conectar MCU", "Puerto serial (ej: COM3):",
                                      parent=self.root)
        if port:
            self._mcu_panel._bridge = MCUSerialBridge(port=port)
            self._mcu_panel._bridge.connect()
            self._mcu_panel._bridge.start_reading()
            src = port if self._mcu_panel._bridge.connected else "Simulado"
            self._status_var.set(f"MCU: {src}")
