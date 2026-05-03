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
