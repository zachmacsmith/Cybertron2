"""The wild layer as a package (W-112; feature_packages.md §4): what it adds to the engine, slot by slot (engine/packages.py). The
core names none of this; it reads the slots."""
from __future__ import annotations

from cybertron2.engine.packages import Package

PACKAGE = Package(
    name="wild",
    rows=(("ITEMS", "add", "cybertron2.wild.rows:ITEMS"),
          ("FITTINGS", "add", "cybertron2.wild.rows:FITTINGS"),
          ("MONUMENTS", "add", "cybertron2.wild.rows:monuments"),
          ("RESOURCES", "over", "cybertron2.wild.rows:kinds"),
          ("RESOURCES", "over", "cybertron2.wild.rows:plants"),
          ("TECHNIQUES", "add", "cybertron2.wild.rows:TECHNIQUES"),
          ("TECHNIQUES", "over", "cybertron2.wild.rows:methods")),
    place_signs=tuple(f"cybertron2.wild.signs:{f}" for f in ("presence", "eaten", "mast", "loads", "sick", "when", "sites", "river",
                                                              "thaw", "wary", "rare")),
    parcel_signs=("cybertron2.wild.signs:traces",),
    night=(("wild", "cybertron2.wild.layer:night_part", "fields"),),
    dawn=("cybertron2.wild.river:dawn_events",),
    here=(("wild", "cybertron2.wild.view:View"),),
    yields=tuple((k, f"cybertron2.wild.acts:{f}") for k, f in (("wild_take", "take"), ("wild_den", "den"), ("wild_young", "young"),
                                                               ("wild_pest", "pest"), ("wild_forage", "forage"), ("wild_site", "site"),
                                                               ("wild_shut", "shut"), ("wild_guard", "guard"), ("wild_watch", "watch"))),
    work_meet=("cybertron2.wild.acts:meet",),
    work_extra=("cybertron2.wild.acts:extra",),
    work_notices=("cybertron2.wild.acts:notices",),
    builds=("cybertron2.wild.weir",),
    sites=(("river", "cybertron2.wild.weir:river_site"),),
    upgrades=("cybertron2.wild.weir:upgrade",),
    repairs=("cybertron2.wild.weir:repair",),
    sets=("cybertron2.wild.weir",),
    building_lines=("cybertron2.wild.weir:building_line",),
    bot_policies=("cybertron2.wild.bot",),
    bot_spare=("cybertron2.wild.bot:spare",),
    plans=("cybertron2.wild.parties:resolve",),
    act_cost=("cybertron2.wild.parties:cost",),
    after_acts=("cybertron2.wild.parties:settle",),
    work_lead=("cybertron2.wild.acts:lead",),
    work_check=("cybertron2.wild.acts:check",),
)
