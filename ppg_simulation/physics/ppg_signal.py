import numpy as np
from utils.constants import PULSE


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

        # Create RNG once (not per-sample)
        self._rng = np.random.default_rng()

    # ------------------------------------------------------------------
    def compute_dc_baseline(self):
        """Solve diffusion for static geometry at both wavelengths."""
        nx, ny = self.tm.nx, self.tm.ny
        src    = (nx // 2, 0)               # dorsal center -> LED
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

        inactive = self._inactive
        buf      = self.signals_buf[inactive]

        # Shift buffer left, append new sample at end
        buf[:, :, :-1] = self.signals_buf[self.active_buf][:, :, 1:]

        for ch in range(16):
            # 660 nm channel
            delta = self._dc_660[ch] * pi * A
            noise = self._rng.normal(0.0, self._noise_std)
            buf[ch, 0, -1] = np.clip(self._dc_660[ch] - delta + noise, 0, 4095)
            # 940 nm channel
            delta = self._dc_940[ch] * pi * A
            noise = self._rng.normal(0.0, self._noise_std)
            buf[ch, 1, -1] = np.clip(self._dc_940[ch] - delta + noise, 0, 4095)

        # Atomic buffer flip
        self.active_buf = inactive
        self._inactive  = 1 - inactive
        self.t         += self.dt
