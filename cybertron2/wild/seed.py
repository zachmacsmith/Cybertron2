"""The wild package's steps of a world's making (the `seed` slot, after the core's "waters")."""
from __future__ import annotations


def wild(w, spec) -> None:
    """The wild layer's land summary and starting populations, with its pack."""
    from cybertron2.engine import packs as PK
    if "wild" in PK.of(w):                                              # the wild layer (wild_layer.md, D2-199): its land
        from cybertron2.wild import layer as WL                           # summary and starting populations; no other world
        WL.seed(w)                                                      # holds the key


def shallows_and_willow(w, spec) -> None:
    """The shallows on water and fen parcels, and wild willow."""
    from cybertron2.wild import water as WT, willow as WI
    WT.seed_shallows(w)                                                 # the shallows on every water and fen parcel, by its
    WI.seed(w)                                                          # water type (D2-316, D2-317); wild willow (u3 §1.1)
