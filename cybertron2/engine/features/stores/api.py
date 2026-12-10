"""Stores' public interface (DA-24, rule A): every name code outside engine/features/stores/ may use.

- the rows read through it: SPACES, SPACE_ORDER, CONTAINERS, DRY, GRAINS, VERMIN, ILLNESS, WORDS;
- the sort: where each good lies in a building (`portions`), what a space holds (`space_cap`), containers counted and their spaces,
  whether a space suits a good;
- keeping: a good's factor and rate where it lies, a store's rates, a good in the hand;
- vermin: a kind's exposure, a store's portions they reach and its exposure, the illness they bring;
- what a person sees: `store_line`.
"""
from __future__ import annotations

from cybertron2.engine.features.stores.stores import (  # noqa: F401  the interface
    CONTAINERS, DRY, drew_reset, drew_words, store_name, GRAINS, ILLNESS, SPACE_ORDER, SPACES, VERMIN, WORDS, container_spaces, containers_in, exposed, exposure, factor,
    illness, in_hand_rate, portions, rate, rates, stacked_weight, store_line, suits, vermin_portions, weight_of,
)
from cybertron2.engine.features.stores.stores import _cap as space_cap  # noqa: F401  what a space holds, in kilograms
