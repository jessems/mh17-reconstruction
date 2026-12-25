"""Minimum square half-width for positive-depth reprojection in fixed cameras."""

import numpy as np
from scipy.optimize import linprog


def solve(M, obs, keys):
    D = np.array([M[k][2] for k in keys])
    E = np.array([M[k][:2] - np.outer(obs[k], M[k][2]) for k in keys]).reshape(-1, 4)
    R = np.vstack([E, -E])
    S = np.tile(D.repeat(2, axis=0), (2, 1))

    def test(b):
        z = R - b * S
        return linprog(
            [0.0, 0.0, 0.0],
            np.vstack([z[:, :3], -D[:, :3]]),
            np.r_[-z[:, 3], D[:, 3] - 0.000001],
            bounds=(None, None),
            method="highs",
        )

    lo, hi = 0.0, 256.0
    avail = test(hi)
    assert avail.success
    for _ in range(21):
        mid = (lo + hi) * 0.5
        res = test(mid)
        if res.success:
            hi = mid
            avail = res
        else:
            assert res.status == 2, res.message
            lo = mid
    x = np.r_[avail.x, 1.0]
    assert np.all(D @ x > 0)
    assert np.max(np.abs(E @ x) / (S[: len(E)] @ x)) < hi + 1e-4
    return hi, x
