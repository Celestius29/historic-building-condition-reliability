"""Crack morphology indices (pixels).

Copied from projects/p1_crack_index_reliability/P1_crack_index_reliability.ipynb (section with the index
unit tests and the spur-pruning cell). The only change is that the notebook's CFG["min_size"] (20) is the
module constant MIN_SIZE.

Small-object removal is the notebook's own remove_small (4-connected components, kept when they have at least
min_size pixels) and not skimage.morphology.remove_small_objects, whose behaviour changed in scikit-image 0.26.
"""
import warnings

import numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from skan import Skeleton, summarize

warnings.filterwarnings("ignore", message=".*separator.*")

MIN_SIZE = 20


def remove_small(mask, min_size):
    # keep 4-connected components with at least min_size pixels
    lab, n = ndi.label(mask)
    if n == 0:
        return mask
    keep = np.bincount(lab.ravel()) >= min_size; keep[0] = False
    return keep[lab]


def branch_table(skel):
    d = summarize(Skeleton(skel), separator="_")
    d.columns = [c.replace("-", "_") for c in d.columns]
    return d


def crack_indices(mask, min_size=None):
    # returns a dict of indices, or None if the mask holds no measurable crack
    m = remove_small(np.asarray(mask, bool), MIN_SIZE if min_size is None else min_size)
    if m.sum() == 0:
        return None
    H, W = m.shape; skel = skeletonize(m)
    try:
        d = branch_table(skel)
    except Exception:
        return None
    bl, el = d["branch_distance"].to_numpy(), d["euclidean_distance"].to_numpy()
    if len(d) == 0 or bl.sum() <= 0:
        return None
    w = np.clip(2 * ndi.distance_transform_edt(m)[skel] - 1, 1, None)
    nb = ndi.convolve(skel.astype(int), np.ones((3, 3), int), mode="constant") - 1
    n_junc = ndi.label(skel & (nb >= 3), structure=np.ones((3, 3)))[1]
    return dict(length_px=float(bl.sum()), mean_width_px=float(w.mean()),
                tortuosity=float(bl.sum() / max(el.sum(), 1e-6)), n_branches=int(len(d)),
                n_junctions=int(n_junc), density=float(bl.sum() / (H * W)), area_ratio=float(m.sum() / (H * W)))


def prune_spurs(skel, min_len, passes=2):
    skel = skel.copy()
    for _ in range(passes):
        if skel.sum() < 2:
            break
        nb = ndi.convolve(skel.astype(int), np.ones((3, 3), int), mode="constant") - 1
        try:
            sk = Skeleton(skel); d = summarize(sk, separator="_")
        except Exception:
            break
        short = d[(d["branch_type"] == 1) & (d["branch_distance"] < min_len)].index
        if len(short) == 0:
            break
        for i in short:
            c = sk.path_coordinates(i).astype(int)
            c = c[nb[c[:, 0], c[:, 1]] < 3]                # keep the junction pixel
            skel[c[:, 0], c[:, 1]] = False
        skel = skeletonize(skel)
    return skel


def branch_stats(mask, min_len):
    m = remove_small(np.asarray(mask, bool), MIN_SIZE)
    if m.sum() == 0:
        return None
    sk = skeletonize(m)
    if min_len > 0:
        sk = prune_spurs(sk, min_len)
    if sk.sum() < 2:
        return None
    try:
        nbr = len(summarize(Skeleton(sk), separator="_"))
    except Exception:
        return None
    nb = ndi.convolve(sk.astype(int), np.ones((3, 3), int), mode="constant") - 1
    return dict(n_branches=nbr, n_junctions=ndi.label(sk & (nb >= 3), structure=np.ones((3, 3)))[1])
