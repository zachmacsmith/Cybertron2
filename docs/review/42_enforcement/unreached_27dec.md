# Engine code no test world reaches: the first list (27 Dec 2026)

**Thread:** WR-7. Made by `python3 tools/unreached.py`; the nightly run makes it again each night in its summary.

**Of 1,893 functions, 411 (22%) are reached by nothing, and 178 only when every act is tried on purpose.** What stands out:

- **Travel by road:** 60 of 69 functions in `roads.py`, and driving herds along one. The test bots almost never set out, so road travel is hardly tested by any world.
- **Fighting, defending, fleeing:** most of `settle.py` and the within-day alarms in `fuse.py`.
- **Hunting parties** (`parties.py`), 10 of 13: the same feature that never forms in real runs (BC-9).
- **Births:** six days are too short for one.
- **24 functions are named nowhere else in the code,** so they are probably dead; the nightly list marks each.

**Read it with care:** bots are not models, so "no bot does it" does not mean no model would. Tests may reach some of these. A longer run, or a bot that travels, would shrink the list.

6 worlds (world0b, m1, m5, w4, runs_models, eelmouth), 6 days of bots each. Of 1893 functions: 1304 reached in play, 178 only by the act tour, **411 by nothing**, of which 24 are named nowhere else in the code.

| File | Functions | By nothing | Only by the tour |
|---|---|---|---|
| engine/capacity.py | 3 | 3: hearth_heat, wood_flow, node |  |
| engine/roads.py | 69 | 60: active, stretch_of, position, stretch, stretch_name, landmark_key, challenge, experience ... |  |
| engine/parties.py | 13 | 10: _names, _person, _alone, _better, _better.key, resolve.root, member_of, cost ... |  |
| engine/craft_lines.py | 3 | 2: lines, version |  |
| engine/settle.py | 12 | 8: _strength, settle_fights.wear_weapon, _break_in_to_hurt, duel, duel.wear_weapon, _teach_day, _teach_days, _set_theft_seen |  |
| engine/outcomes.py | 23 | 15: Dist.sample, Dist.mean, Const.mean, Uniform.mean, Bern.__init__, Bern.sample, Bern.mean, If.__init__ ... | 2: Uniform.sample, Scaled.sample |
| engine/strips.py | 14 | 7: area_of, is_strip, sow, _share_words, pull, dig, words |  |
| engine/yields.py | 2 | 1: density |  |
| engine/fuse.py | 19 | 9: acts_for, answer, _event_for, _detect_raid, _defend (named nowhere else), _flee (named nowhere else), _alarm (named nowhere else), _hand_over (named nowhere else) ... |  |
| engine/clocks.py | 13 | 6: clock_of, days_a_year, lifespan_days, per_night, held, capital_units |  |
| engine/agreements.py | 22 | 10: _season_days.sub, leg_text, _plots_short, offer_text, _leg_short, _pay, _met, _due ... | 3: accept, withdraw, release |
| engine/converse.py | 9 | 4: Conversations.system, Conversations.message, Conversations.after, Conversations.end |  |
| wild/gear.py | 17 | 7: most_added, _add, upgrade_cost, _kinds_of, _share_of, _order, _pass |  |
| engine/herds.py | 32 | 13: onto_road, off_road, _on_road, _road_carcass, on_stretch, drive_stretch, accompany, arrive_with ... |  |
| engine/evening.py | 13 | 5: answer_prompt, split_plan, needs_morning, meeting_prompt, witness |  |
| engine/process.py | 44 | 16: row, waiting, waiting_kg, done_kg, _left_words, what_of, full_words, take_down ... | 15: process_of, nights_of, held_kg, fuel_cids, fuel_tonight, fuel_have, bundles, _n ... |
| engine/layout.py | 29 | 10: height, opened, way_own, learn_way, wear_way, side_words, height_words, layout_lines ... |  |
| engine/book.py | 79 | 22: key_of, state_of, _state_of, state_words, _state_bare, _home, _goods_field, _whose ... | 1: _wrote |
| engine/journal.py | 29 | 8: Journal.applied, Journal.resume, Journal.abandon_day, Journal.check_message, read, unblob, unslim, checkpoint | 1: differences |
| engine/buildings.py | 45 | 11: places, camp_weight, upgrade_cost, base_cost, tier_cost, tier_up, spot_words, line_words ... | 2: ground_free, free_floor |
| engine/run.py | 46 | 11: bot_fuse, HumanTurn.__init__, _recorded, _guardian, arrive, morning_departures, fuse_calls, fuse_calls.ask ... |  |
| engine/signs.py | 56 | 13: _thin, _folk, _old, fence_context, carcass_context, _kill_reading, _expert_kill, slaughter_context ... |  |
| wild/methods.py | 13 | 3: kin, teach_familiar, familiar_line | 1: raise_familiar |
| engine/climate.py | 22 | 5: _positions, region, storms, spell, summary |  |
| engine/tags.py | 14 | 3: _learn, give_name, herd_by_tag |  |
| engine/prompt.py | 38 | 8: _craft_note, _fence_words, _cap, fuse_prompt, meeting_wave_prompt, road_opening, talk_prompt, memory_prompt | 3: _known, schema_for, _drop_empty_enums |
| engine/renewal.py | 19 | 4: finite, population, endless, accrues |  |
| engine/scheduler.py | 5 | 1: time_of |  |
| engine/learning.py | 11 | 2: share, taught |  |
| engine/farm.py | 85 | 15: soil_word, holdings, field_fertility, short_words, possessive, owner, scale_crop, merge_crop ... | 7: beasts_note, fence_need, fence_word, _fence, _sow, _slaughter, drive |
| engine/here.py | 154 | 25: Here.wear, Here.pack_ox, Here.led, Here.someone, Here.levels_on, Here.place_name, Here.tagged_here, Here.give_name ... | 18: Here.weapon, Here.hands_of, Here.tag_of, Here.herd, Here.may_grant, Here.can_enter, Here.house_of, Here.lot_room ... |
| engine/gear.py | 37 | 6: on_destroy, p_unlay, tear, mend_cost, mended, p_mend | 5: craft_of, on_create, on_transfer, wear, named |
| engine/night.py | 25 | 4: weather_fuel, fire_goes_out, _kept_words, _carcass_night |  |
| wild/river.py | 19 | 3: band, year_basis, _fishers_with_traps |  |
| engine/perceive.py | 32 | 5: eye, _shut_gate, _named, named_in, own_memory |  |
| engine/verbs.py | 131 | 19: _burn, _holding_people, _n1, _how, _new_building, _monument, _add_room, _upgrade ... | 63: _load_units, build_units, _build_left, _build_cost, _build_act, _bury, _dead_kinds, _grave_left ... |
| engine/memory.py | 21 | 3: cut, is_goal, inherit_goal |  |
| engine/world.py | 116 | 16: World.holders, p_new_herd, p_end_claim, p_plots, p_depart, p_arrive, p_transit, p_traces ... | 6: World.may_grant, p_admit, p_leave, p_found, p_partner, p_learn |
| engine/things.py | 60 | 8: carcass_size, carcass_fresh, carcass_bones, leave_carcass, hidden_factor, known, search_chance, graves | 5: set_words, search, grave_left, bury_units, bury_need |
| engine/shapes.py | 23 | 3: _nearest, _set_gear, _containers | 4: craft_in, _lesson, _door, _sleep |
| engine/knowledge.py | 39 | 5: named, thing_titled, inputs_words, card, craft_line | 3: skill_of_practice, practice_x, _set |
| engine/life.py | 40 | 5: pregnancy_days, may_conceive, chance, _birth, plot_heirs |  |
| engine/lore.py | 8 | 1: best_seasons |  |
| engine/modifiers.py | 8 | 1: lines |  |
| engine/wear.py | 8 | 1: worn_words | 2: _rec, mend |
| wild/water.py | 16 | 2: froze_over, fen_wreck | 1: pinch |
| engine/placed.py | 19 | 2: _standing_words, _iced_words | 2: tend_weir, named_alone |
| engine/forests.py | 11 | 1: brash |  |
| wild/runs.py | 27 | 2: cued, take_one |  |
| engine/wild.py | 157 | 7: set_work, _head_goods, _snare_untended, _answer, range_count, within_range, _catch_into | 33: guard, _thin, site_work, _site_at, den_work, young, pest, pest.fits ... |
| engine/packs.py | 5 |  | 1: items |
