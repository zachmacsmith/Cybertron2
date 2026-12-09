"""The wild package's steps of a world's making (the `seed` slot, after the core's "waters")."""
from __future__ import annotations
from cybertron2.engine import packs as PK
from cybertron2.engine.features.wild import layer as WL
from cybertron2.engine.features.wild import water as WT
from cybertron2.engine.features.wild import willow as WI


def wild(w, spec) -> None:
    """The wild layer's land summary and starting populations, with its pack."""
    if "wild" in PK.of(w):                                              # the wild layer (wild_layer.md, D2-199): its land
        WL.seed(w)                                                      # holds the key


def shallows_and_willow(w, spec) -> None:
    """The shallows on water and fen parcels, and wild willow."""
    WT.seed_shallows(w)                                                 # the shallows on every water and fen parcel, by its
    WI.seed(w)                                                          # water type (D2-316, D2-317); wild willow (u3 §1.1)
