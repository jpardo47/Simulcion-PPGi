import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla


class LightTransportSolver:
    """2-D FDM diffusion solver on the finger cross-section.

    Solves: -D * nabla^2(Phi) + mu_a * Phi = S
    with Robin boundary conditions at tissue-air interfaces.
    """

    def __init__(self, tissue_model):
        self.tm  = tissue_model
        self._A  = None           # sparse system matrix (built once)

    @property
    def _h(self):
        return self.tm.h

    # ------------------------------------------------------------------
    def build_diffusion_matrix(self):
        tm = self.tm
        mu_a, mu_sp, _, _ = tm.build_geometry()

        nx, ny = tm.nx, tm.ny
        h  = self._h
        N  = nx * ny

        D = 1.0 / (3.0 * (mu_a + mu_sp) + 1e-12)

        # Robin BC coefficient for tissue-air boundary
        # A_robin = (1 + R_eff) / (1 - R_eff), averaged over tissue n
        n_avg   = 1.4
        R_eff   = 0.0636 * n_avg + 0.668 + 0.710 / n_avg - 1.440 / n_avg**2
        A_robin = (1.0 + R_eff) / (1.0 - R_eff)

        row_idx, col_idx, data = [], [], []

        def idx(i, j):
            return i * ny + j

        def add(r, c, v):
            row_idx.append(r)
            col_idx.append(c)
            data.append(v)

        for i in range(nx):
            for j in range(ny):
                k = idx(i, j)
                d = D[i, j]
                a = mu_a[i, j]

                # Absorption term (scaled by h^2 for FDM)
                coeff_center = a * h * h

                # Diffusion stencil: 5-point Laplacian
                for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < nx and 0 <= nj < ny:
                        d_nb   = D[ni, nj]
                        d_face = 0.5 * (d + d_nb)
                        coeff_center += d_face
                        add(k, idx(ni, nj), -d_face)
                    else:
                        # Robin BC: outward flux = Phi / (2 * A_robin * D)
                        coeff_center += d / (2.0 * A_robin * h)

                add(k, k, coeff_center)

        self._A = sp.csr_matrix(
            (data, (row_idx, col_idx)), shape=(N, N), dtype=np.float64
        )

    # ------------------------------------------------------------------
    def solve(self, source_position, source_power_mW=1.0):
        if self._A is None:
            raise RuntimeError("Call build_diffusion_matrix() before solve().")
        nx, ny = self.tm.nx, self.tm.ny
        h = self._h
        N = nx * ny

        si, sj = source_position
        S = np.zeros(N)
        S[si * ny + sj] = source_power_mW / (h * h)

        phi_vec, info = spla.cg(self._A, S, rtol=1e-6, maxiter=3000)
        if info != 0:
            raise RuntimeError(f"CG solver did not converge (info={info}). Increase maxiter or add a preconditioner.")
        phi_vec = np.clip(phi_vec, 0.0, None)
        return phi_vec.reshape(nx, ny)

    # ------------------------------------------------------------------
    def compute_detector_signals(self, phi_map, detector_positions):
        h    = self._h
        area = h * h
        return [
            float(phi_map[
                int(np.clip(di, 0, self.tm.nx - 1)),
                int(np.clip(dj, 0, self.tm.ny - 1))
            ]) * area
            for (di, dj) in detector_positions
        ]

    # ------------------------------------------------------------------
    def compute_jacobian(self, source_position, detector_positions):
        nx, ny = self.tm.nx, self.tm.ny
        N  = nx * ny
        M  = len(detector_positions)
        J  = np.zeros((M, N))

        phi_s     = self.solve(source_position)
        phi_s_vec = phi_s.ravel()

        for m, det_pos in enumerate(detector_positions):
            phi_d     = self.solve(det_pos)          # adjoint by reciprocity
            phi_d_vec = phi_d.ravel()
            norm      = np.dot(phi_s_vec, phi_d_vec) + 1e-30
            # Relative sensitivity (dimensionless): normalised by global inner product
            # to decouple absolute source power from Jacobian shape.
            J[m, :]   = -(phi_s_vec * phi_d_vec) / norm

        return J
