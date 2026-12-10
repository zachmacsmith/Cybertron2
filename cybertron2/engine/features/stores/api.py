"""Stores' public interface (DA-24, rule A): every name code outside engine/features/stores/ may use.

- the rows read through it: SPACES, SPACE_ORDER, CONTAINERS, DRY, GRAINS, VERMIN, WORDS;
- the sort: where each good lies in a building (`portions`), what a space holds (`space_cap`), containers counted and their spaces,
  whether a space suits a good;
- keeping: a store's rates, a good in the hand;
- vermin: a kind's exposure, a store's portions they reach and its exposure, the illness they bring;
- what a person sees: `store_line`.
"""
from __future__ import annotations

from cybertron2.engine.features.stores.stores import (  # noqa: F401  the interface
    CONTAINERS, DRY, drew_reset, drew_words, store_name, GRAINS, SPACE_ORDER, SPACES, VERMIN, WORDS, container_spaces, containers_in, exposed, exposure,
    illness, in_hand_rate, portions, rates, stacked_weight, store_line, suits, vermin_portions,
)
from cybertron2.engine.features.stores.stores import _cap as space_cap  # noqa: F401  what a space holds, in kilograms
