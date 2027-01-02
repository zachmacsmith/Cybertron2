"""The signs of a body: what others can sense of it, as sign rows read by the one noticing rule. Each row reads `x.body`, which is
body.shows, and the weather of the place (`x.wet`). A new condition adds a group here and nothing in signs.py, which weaves the groups it
names in their places (the order of a person's rows is the order their chances are drawn in) and puts any other group last.

A sign shows the body, never a feeling or an act the person did not choose (D4-72; guides/senses.md)."""

GROUPS = {
    "hunger": [
        dict(when=lambda x: x.body.hunger == 0, sense="sight", p=0.08, tags=[], text=lambda x: f"{x.who} looks well enough fed"),
        dict(when=lambda x: x.body.hunger == -1, sense="sight", p=0.35, tags=["food"], text=lambda x: f"{x.who} looks drawn and hungry"),
        dict(when=lambda x: x.body.hunger == -2, sense="sight", p=0.6, tags=["food", "danger"],
             text=lambda x: f"{x.who} is gaunt and unsteady on their feet"),
        dict(when=lambda x: x.body.hunger == -2, sense="sight", p=0.3, tags=["food"], text=lambda x: f"{x.who} sat down twice in the day's work"),
    ],
    "wound": [
        dict(when=lambda x: x.body.wounded, sense="sight", p=0.5, tags=["danger"], text=lambda x: f"{x.who} moves stiffly, bruised about the face"),
        dict(when=lambda x: x.body.wounded, sense="sight", p=0.2, tags=["danger"], text=lambda x: f"{x.who} winces at every lift and bend"),
    ],
    "near her time": [
        dict(when=lambda x: x.body.near_time, sense="sight", p=0.5, tags=["family"],
             text=lambda x: f"{x.who} moves slowly, heavy with child: her time is near"),
    ],
    "ate raw": [
        dict(when=lambda x: x.body.ate_raw, sense="sight", p=0.3, tags=["food", "fuel"],
             text=lambda x: f"{x.who} was chewing raw grain: no fire to cook it on"),
    ],
    "slept out": [
        dict(when=lambda x: x.body.slept_out and x.body.slept_out.get("cold"), sense="sight", own=0.8, tags=["shelter", "season"],
             text=lambda x: f"{x.who} slept out in the frost: grey-lipped and stiff this morning"),
        dict(when=lambda x: x.body.slept_out and not x.body.slept_out.get("cold") and x.wet, sense="sight", own=0.6, tags=["shelter"],
             text=lambda x: f"{x.who} slept out in the rain and is soaked through"),
        dict(when=lambda x: x.body.slept_out and not x.body.slept_out.get("cold") and not x.wet, sense="sight", own=0.3, tags=["shelter"],
             text=lambda x: f"{x.who} slept in the open last night, with no roof over them"),
    ],
}
