import numpy as np
from utils.constants import DETECTOR_ARRAY, FINGER


class DetectorArray:
    """4x4 array of photodetectors on the palmar (bottom) surface."""

    # Responsivity per wavelength index [A/W]: 660nm, 940nm
    _RESPONSIVITY = [0.40, 0.65]

    def __init__(self, nx=None, ny=None):
        self.cfg = DETECTOR_ARRAY
        self._build_positions()

    def _build_positions(self):
        pitch = self.cfg["pitch_mm"]
        rows  = self.cfg["rows"]
        cols  = self.cfg["cols"]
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
        h   = FINGER["total_diameter_mm"] / nx
        cx  = (nx - 1) / 2.0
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
