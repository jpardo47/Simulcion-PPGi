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
        self._total    = 0    # sample counter (GIL-safe for display-only reads)
        self._port_str = port or "Simulado"
        self._fs       = 250  # sample rate [Hz]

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
        while len(items) < n_samples:
            try:
                items.append(self.data_queue.get_nowait())
            except queue.Empty:
                break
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
        t       = 0.0
        dt      = 1.0 / 250
        T_hr    = 0.8   # 75 bpm
        perf_idx = 0.02
        rng     = np.random.default_rng()
        while self._running:
            A = (np.exp(-50 * (t % T_hr - 0.16)**2) +
                 0.15 * np.exp(-200 * (t % T_hr - 0.40)**2))
            dc660, dc940 = 2800, 2200
            adc660 = int(np.clip(dc660 * (1 - perf_idx * A) +
                                  rng.standard_normal() * 5, 0, 4095))
            adc940 = int(np.clip(dc940 * (1 - perf_idx * A) +
                                  rng.standard_normal() * 4, 0, 4095))
            try:
                self.data_queue.put_nowait((adc660, adc940))
                self._total += 1  # GIL makes this safe for display-only reads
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
                        self._total += 1  # GIL makes this safe for display-only reads
                    except queue.Full:
                        pass
            except Exception as exc:
                import logging
                logging.warning("Serial read error: %s", exc)
                break

    @property
    def status_string(self):
        return f"Recibidas: {self._total} muestras | {self._fs} Hz | {self._port_str}"
