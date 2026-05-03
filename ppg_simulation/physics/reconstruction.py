import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
from utils.constants import EXTINCTION


class ImageReconstructor:
    def __init__(self, jacobian, nx, ny):
        self.J         = np.asarray(jacobian, dtype=np.float64)
        self.nx        = nx
        self.ny        = ny
        self._lambda   = None
        self._solve_fn = None
        self._A_mat    = None
        self._JTJ      = self.J.T @ self.J
        N              = nx * ny
        self._LTL      = np.eye(N)   # Tikhonov order-0

    # ------------------------------------------------------------------
    def _rebuild_factorization(self, lambda_reg):
        N = self.nx * self.ny
        A = self._JTJ + lambda_reg * self._LTL
        if N <= 2500:
            self._solve_fn = spla.factorized(sp.csc_matrix(A))
        else:
            self._A_mat    = A
            self._solve_fn = lambda b: spla.cg(self._A_mat, b, rtol=1e-6)[0]
        self._lambda = lambda_reg

    def reconstruct_absorption_map(self, delta_y, lambda_reg=0.01):
        if lambda_reg != self._lambda:
            self._rebuild_factorization(lambda_reg)
        JTy   = self.J.T @ np.asarray(delta_y, dtype=np.float64)
        x_sol = self._solve_fn(JTy)
        return x_sol.reshape(self.nx, self.ny)

    # ------------------------------------------------------------------
    @staticmethod
    def _spo2_from_R(R):
        # Beer-Lambert derivation from extinction coefficients (Jobsis 1977):
        # SpO2 = (E_Hb_660 - E_Hb_940·R) / ((E_Hb_660 - E_HbO2_660) - (E_Hb_940 - E_HbO2_940)·R)
        a = EXTINCTION["Hb_660nm"]    # 3.226
        b = EXTINCTION["Hb_940nm"]    # 0.665
        c = EXTINCTION["HbO2_660nm"]  # 0.319
        d = EXTINCTION["HbO2_940nm"]  # 1.168
        num      = a - b * R
        den      = (a - c) - (b - d) * R   # = 2.907 + 0.503·R (always positive)
        eps      = 1e-12
        safe_den = np.where(np.abs(den) > eps, den, 1.0)
        return np.where(np.abs(den) > eps, num / safe_den, 0.0)

    def compute_spo2_map(self, ac_660, dc_660, ac_940, dc_940):
        ac_660 = np.asarray(ac_660, dtype=np.float64)
        dc_660 = np.asarray(dc_660, dtype=np.float64) + 1e-12
        ac_940 = np.asarray(ac_940, dtype=np.float64)
        dc_940 = np.asarray(dc_940, dtype=np.float64) + 1e-12
        R_k    = (ac_660 / dc_660) / (ac_940 / dc_940 + 1e-12)
        spo2_k = self._spo2_from_R(R_k) * 100.0
        spo2_k = np.clip(spo2_k, 0.0, 100.0)
        return spo2_k.reshape(4, 4)

    def compute_perfusion_map(self, signals):
        # signals shape: [16, 2, n_samples]
        ch_660 = signals[:, 0, :]
        dc     = ch_660.mean(axis=1) + 1e-12
        ac_pp  = ch_660.max(axis=1) - ch_660.min(axis=1)
        pi_k   = (ac_pp / dc) * 100.0
        return pi_k.reshape(4, 4)
