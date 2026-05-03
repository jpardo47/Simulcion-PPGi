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
        self.columnconfigure(1, weight=1)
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
        self._fdm_combo.config(state="disabled")
        self._p["fdm_resolution"] = (50, 50)
        row += 1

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
        self._p["recon_method"] = "Tikhonov"
        self._recon_var.trace_add("write", lambda *_: self._p.update({"recon_method": self._recon_var.get()}))
        ttk.Combobox(self, textvariable=self._recon_var,
                     values=["Tikhonov", "ADMM", "TV"],
                     state="readonly", width=10
                     ).grid(row=row, column=1, sticky="ew", pady=2)
        row += 1

        tk.Label(self, text="Mapa activo", bg="#1e1e2e", fg="#aaa",
                 font=("Consolas", 8)).grid(row=row, column=0, sticky="w")
        self._map_var = tk.StringVar(value="SpO2")
        self._p["active_map"] = "SpO2"
        self._map_var.trace_add("write", lambda *_: self._p.update({"active_map": self._map_var.get()}))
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

        def on_slide(v, k=key, vl=val_label):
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
        self._p["fdm_resolution"] = mapping.get(self._fdm_var.get(), (50, 50))
        if "rebuild_geometry" in self._cb:
            self._cb["rebuild_geometry"]()

    def _on_check(self, key, var):
        self._p[key] = var.get()
