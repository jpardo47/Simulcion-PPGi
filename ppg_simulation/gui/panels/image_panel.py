import numpy as np
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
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

        self._fig = Figure(figsize=(9, 2.5), facecolor="#0f0f1a")
        self._axes = [self._fig.add_subplot(1, 3, i+1) for i in range(3)]
        for a in self._axes:
            a.set_facecolor("#0d0d1f")
        self._canvas = FigureCanvasTkAgg(self._fig, master=self)
        self._canvas.get_tk_widget().pack(fill="both", expand=True)
        self._cbars = []

    def _on_tab(self):
        self._map   = self._tab_var.get()
        self._mode  = "single"

    def _toggle_triple(self):
        self._mode = "triple" if self._mode == "single" else "single"

    # ------------------------------------------------------------------
    def update(self, state: dict):
        if not state:
            return

        for cb in self._cbars:
            cb.remove()
        self._cbars.clear()

        spo2_img = state.get("spo2_image")
        pi_img   = state.get("pi_image")
        dmu_img  = state.get("delta_mua_map")

        if spo2_img is None:
            return

        def up(arr):
            return zoom(arr, 4, order=3) if arr is not None else np.zeros((16, 16))

        maps = {
            "SpO2":      (up(spo2_img), "RdYlGn", 70.0,  100.0, "SpO₂ (%)"),
            "Perfusion": (up(pi_img),   "hot",     0.0,    5.0,  "PI (%)"),
            "Δμa":       (up(dmu_img),  "plasma",  None,  None,  "Δμa"),
        }

        for ax in self._axes:
            ax.clear()
            ax.set_facecolor("#0d0d1f")

        if self._mode == "single":
            data, cmap, vmin, vmax, title = maps[self._map]
            ax = self._axes[1]
            self._axes[0].set_visible(False)
            self._axes[2].set_visible(False)
            im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax,
                           origin="lower", aspect="equal")
            cb = self._fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
            self._cbars.append(cb)
            ax.set_title(title, color="#eee", fontsize=8)
            ax.set_visible(True)
        else:
            for i, (key, (data, cmap, vmin, vmax, title)) in enumerate(maps.items()):
                ax = self._axes[i]
                ax.set_visible(True)
                im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax,
                               origin="lower", aspect="equal")
                cb = self._fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
                self._cbars.append(cb)
                ax.set_title(title, color="#eee", fontsize=7)

        self._canvas.draw_idle()
