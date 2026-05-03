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
