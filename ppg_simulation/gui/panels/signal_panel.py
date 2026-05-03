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
        from matplotlib.figure import Figure
        self._fig = Figure(figsize=(5, 5), facecolor="#0f0f1a")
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
        from matplotlib.figure import Figure
        self._exp_fig = Figure(figsize=(5, 2), facecolor="#0f0f1a")
        self._exp_axes = [self._exp_fig.add_subplot(1, 2, i+1) for i in range(2)]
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
        if not state:
            return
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
            ax.set_title(f"ch{ch}", fontsize=5, color="#555", pad=1)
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
        if len(pwr) > 1:
            peak_f = f[np.argmax(pwr[1:]) + 1]
            ax2.axvline(peak_f, color="red", lw=0.8, alpha=0.8)
            hr_bpm = peak_f * 60
            ax2.set_title(f"FFT — {hr_bpm:.0f} bpm", color="#eee", fontsize=7)
        ax2.set_xlim(0, 5)
        ax2.tick_params(colors="#666", labelsize=6)
