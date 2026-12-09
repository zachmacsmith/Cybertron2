"""The generated land's grid as the land generator writes it and the wild's land summary reads it (DA-24 item 6): the soil
texture codes, the eight neighbours of a cell, and the eight-connected pieces of a mask. Below both, so neither imports the other's
code for it (landgen keeps these names: vocab.TEXTURE, field.N8, field.components)."""
from __future__ import annotations

import numpy as np

SAND, LOAM, CLAY, CHALK, PEAT = 0, 1, 2, 3, 4
TEXTURE = {SAND: "sand", LOAM: "loam", CLAY: "clay", CHALK: "chalk", PEAT: "peat"}
N8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]      # the eight neighbours, as (drow, dcol)


def components(mask: np.ndarray) -> tuple[np.ndarray, int]:
    """Label the eight-connected pieces of a mask: (labels, 0 outside; count)."""
    lab = np.zeros(mask.shape, dtype=np.int32)
    ny, nx = mask.shape
    n = 0
    for r0, c0 in zip(*np.nonzero(mask)):
        if lab[r0, c0]:
            continue
        n += 1
        lab[r0, c0] = n
        st = [(r0, c0)]
        while st:
            r, c = st.pop()
            for dr, dc in N8:
                rr, cc = r + dr, c + dc
                if 0 <= rr < ny and 0 <= cc < nx and mask[rr, cc] and not lab[rr, cc]:
                    lab[rr, cc] = n
                    st.append((rr, cc))
    return lab, n
