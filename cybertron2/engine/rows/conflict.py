"""Fuse events (moved from data.py, build plan 1.4)."""

# ---------------------------------------------------------------------------------------------- fuse events (conflict/fuse_events.md)
# Each kind: its sense, who can detect it and with what chance, how long the fuse is by the building's structure (acts in the call),
# the choices offered, and what happens with no call. Road kinds (meetings, finds, crossings) are added by the roads package.
FUSE = {
    "raid": {"sense": "sound", "label": "a break-in",
             "detect": {"watcher": 0.9, "dog": 0.6, "inside": {"wattle": 0.3, "timber": 0.3, "stone": 0.5, "camp": 0.3},
                        "neighbour": 0.3},                      # D4-75: own, read by the rule at night
             "acts": {"camp": 0, "wattle": 0, "timber": 1, "stone": 3},     # hut: none; timber: 1; stone: up to 3 (D2-81)
             "riders": {"detect": 0.5, "acts": 1},                          # D2-83
             "choices": ["defend", "flee", "hand over", "alarm", "stay"],
             "also": ["move", "take", "give"]},
}
