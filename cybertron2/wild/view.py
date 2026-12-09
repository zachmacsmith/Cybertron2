"""The wild layer's reads at a place, for the acts, the senses and the prompt: `here.wild` (the `here` slot, engine/packages.py).
Moved from engine/here.py (W-112), where the kernel's view named the river, the weir and the mill."""
from __future__ import annotations


class View:
    def __init__(self, here, w):
        self.here, self.w = here, w

    def river_parcel(self, pid) -> bool:
        """Whether a parcel here is water on a river (brief 5 §3)."""
        from cybertron2.wild import layer as WL
        return bool(WL._river_parcel(self.w, pid))

    def run_here(self, pid) -> bool:
        """A run passes this place's water at that parcel today (Q-79 bug 1; W-97)."""
        from cybertron2.wild import layer as WL
        return WL.run_here(self.w, self.here.node, pid)

    def run_kinds(self, pid) -> list:
        """The kinds of a run passing this place's water at that parcel today (u2 §4.1's water axis)."""
        from cybertron2.wild import layer as WL
        return WL.run_kinds(self.w, self.here.node, pid)

    def flow_tonight(self) -> str:
        """The river's flow tonight at this place, from the catchment's rain (normal, high, spate, flood; normal without a river)."""
        from cybertron2.wild import layer as WL
        return WL.flow_tonight(self.w, self.here.node)

    def weir_water(self, pid) -> str:
        """A weir's water for its cost (D2-302): beck, lowland or large (wild.water_kind); lowland without the wild layer."""
        from cybertron2.wild import layer as WL
        try:
            return WL.water_kind(self.w, WL.model(self.w), pid) if WL.on(self.w) else "lowland"
        except Exception:                                                      # a world with no river network: as lowland
            return "lowland"

    def has_gap(self, b) -> bool:
        """Whether a building is a weir or a water mill with a gap (brief 5 §3, §3a)."""
        from cybertron2.wild import layer as WL
        return bool(WL.has_gap(self.w, b))

    def mill_water(self, b):
        """The water parcel a mill holds (brief 5 §3a)."""
        from cybertron2.wild import layer as WL
        return WL.mill_water(self.w, b)

    def mill_rate(self, b) -> float:
        """The water wheel's grinding rate by its gap (brief 5 §3a)."""
        from cybertron2.wild import layer as WL
        return WL.mill_rate(self.w, b)

    def ice(self, pid) -> str:
        """The ice on a water or fen parcel here today: open, edges or over (u1 §4)."""
        from cybertron2.wild import water as WT
        return WT.ice(self.w, pid)

    def water_type(self, pid):
        from cybertron2.wild import water as WT
        return WT.water_type(self.w, pid)

    def pinch(self, pid) -> float:
        from cybertron2.wild import water as WT
        return WT.pinch(self.w, pid)
