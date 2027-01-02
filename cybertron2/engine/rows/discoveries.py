"""The findings and what makes up each craft (engine/discovery.py; proposals/new_ideas.md): every craft in TECHNIQUES that not everyone
knows, with its aim, pieces and knack, and what may bring each. Written to the engine's own recipes: a craft's pieces are what its row
takes, where it is done and the trick of it. Shared pieces serve several crafts. All chances are first guesses.

Reading a row: `A` an act, broad unless it has a chance (then niche); `X` an experiment ("heat:copper ore" is heating that);
`S` something noticed; `G` a finished thing before one's eyes; `H` findings already held; `W` the world stopped one."""
from __future__ import annotations


def fill(F, C, Finding, Craft, Trigger, Lead):
    def A(of, words, rep="grows", when=(), near=(), p=None, sense=""):
        tags = tuple(x if x.split(":")[0] in ("do", "item", "cover", "act") else f"act:{x}" for x in of.split("|"))
        return Trigger("act", tags, tuple(when), sense, tuple(near), p, rep, words)

    def X(of):
        return Trigger("try", tuple(of.split("|")), repeat="fades")

    def S(sense, words, p=None, rep="same", when=(), near=()):
        return Trigger("sense", (), tuple(when), sense, tuple(near), p, rep, words)

    def G(of, words="Looking closely at the thing itself"):
        return Trigger("see", tuple(f"item:{x}" for x in of.split("|")), repeat="fades", words=words)

    def H(of, p, words="One thing you knew led to another"):
        return Trigger("held", tuple(of.split("|")), chance=p, repeat="same", words=words)

    def W(of, words, p=None):
        return Trigger("stopped", tuple(f"do:{x}" for x in of.split("|") if x), chance=p, repeat="grows", words=words)

    def put(kind, i, name, says, about, rarity, *trig, always=(), one_of=(), helps=(), leads=()):
        if i in F:
            raise ValueError(f"finding {i!r} twice")
        F[i] = Finding(i, kind, name, says, about, rarity, tuple(trig), tuple(always), tuple(one_of), tuple(helps),
                       tuple(Lead(w, k) for w, k in leads))

    piece = lambda *a, **k: put("piece", *a, **k)
    aim = lambda *a, **k: put("aim", *a, **k)
    knack = lambda *a, **k: put("knack", *a, **k)

    def craft(tech, aim_, *always, one_of=(), knack=None, lands="rough"):
        C[tech] = Craft(tech, aim_, tuple(always), tuple(one_of), knack, lands)

    # ================================================================== willow, cord and weaving
    piece("rods_weave", "green rods hold a weave", "Green willow rods wound over and under each other hold their shape once they dry.",
          "thin green willow or hazel rods can be woven over and under one another and set firm when dry; weaving wattle, bending withies", "plain",
          A("cut withies|fence|small room|smoke racks|twist cord|camp", "As you handled the green rods"), X("shape:withies|join:withies|break:basket"),
          G("basket|hurdle|wicker trap|creel"), S(r"withies|willow|osier", "You passed the willows, bent and not broken by the wind", p=.04),
          leads=(("do these green rods stay bent, if I wind one over another?", "shape"),))
    piece("funnel", "in is easy, out is not", "What pushes in through a narrowing mouth of points does not find its way out again.",
          "a funnel mouth, points turned inward: a fish, eel or bird goes in and cannot get out; how a trap holds what enters it by itself", "usual",
          A("fish by hand|angle|snare|herd|fence", "As you watched how a creature turns when it is hemmed in"), G("wicker trap"),
          A("fish by hand|item:fish", "You saw a fish nose into a gap in the roots and fail to back out", rep="same", when=("cover:water",), p=.12),
          X("shape:withies|try:the river|try:fish|try:water|break:wicker trap|join:withies"),
          leads=(("a thing goes in at a gap easily enough; what would stop it coming out?", "shape"), ("where does a fish turn, when it meets sticks?", "try")))
    piece("fish_edges", "fish run by the bank at night", "Fish and eels move at night, close along the bank and through the narrow places.",
          "where and when fish or eels move: at night, along the banks, through narrows and gaps; where to put something to meet them", "plain",
          A("fish by hand|angle|cut withies|hay|guard the field", "As you stood by the water"), X("try:the river|try:water|leave:the river|leave:fish"),
          S(r"fish|eel|river|water", "You marked the rings on the water toward dusk", p=.05), A("do:guard|do:gather", "In the half light by the water", when=("cover:water",), p=.08),
          leads=(("where do the fish go, when nobody is at the water?", "leave"),))
    aim("aim_basket", "a basket", "Something to carry and keep things in could be woven out of rods.",
        "a container woven of rods to carry or hold loose things such as berries, fish, eggs; something better than arms full", "plain",
        A("forage|gather wild food|fish by hand|reap|firewood", "With your arms full"), W("", "When you could carry no more"), G("basket"),
        H("rods_weave", .12), leads=(("what would hold loose things, and be light to carry?", "shape"),))
    craft("basket", "aim_basket", "rods_weave", lands="rough")
    aim("aim_creel", "a creel", "A woven basket could ride on the back, and leave both hands free.",
        "a basket worn on the back with straps to carry fish or loads hands free", "plain",
        A("fish by hand|angle|forage|cut withies", "Walking home with your catch in your hands"), W("", "When the load was more than your arms could take", .1),
        G("creel"), H("aim_basket", .05))
    craft("creel", "aim_creel", "rods_weave")
    aim("aim_hurdle", "hurdles", "A panel of woven rods could be made flat, and moved about to fence a place for a day.",
        "light movable fence panels woven of rods, to pen sheep or cattle or close a gap for a while", "plain",
        A("fence|herd|cut withies|open the gate|shut the gate", "As you worked at the fence"), G("hurdle"), H("rods_weave", .05),
        S(r"stray|broke (in|out)|trampled", "You saw where the beasts had been", p=.1))
    craft("hurdle", "aim_hurdle", "rods_weave")
    aim("aim_wicker_trap", "a fish trap", "Something could lie in the water by itself and catch fish while everyone sleeps.",
        "a trap left in the water which catches fish or eels on its own, overnight, with nobody there; fishing without standing at it", "usual",
        A("fish by hand|angle|snare|cut withies|guard the field", "After a long wait at the water for little"), G("wicker trap"), H("fish_edges", .03), H("rods_weave|funnel", .1),
        X("try:the river|try:water|leave:the river"), S(r"few fish|no fish|fish are (thin|few)", "You heard how poor the fishing was", p=.08),
        leads=(("must someone stand here all day for every fish?", "leave"),))
    knack("knack_wicker", "the turn of a trap's mouth", "You have the way of it: the inner mouth is woven tight and springy, its points just closing.",
          "how tight or springy to weave the funnel mouth of a fish trap so that it works; trying out a woven trap", "usual", X("shape:withies|try:water|join:withies"))
    craft("wicker trap", "aim_wicker_trap", "rods_weave", "funnel", knack="knack_wicker")
    aim("aim_trap_water", "leaving traps in the water", "A trap could be sunk where the fish run, left for the night, and emptied by day.",
        "setting a fish or eel trap in the water at the right spot overnight and coming back for what is in it", "plain",
        A("wicker trap|fish by hand|snare|cut withies", "With the water before you"), G("wicker trap"), H("aim_wicker_trap", .15), H("fish_edges", .05))
    craft("trap in water", "aim_trap_water", "fish_edges", "funnel")
    aim("aim_keep_box", "a keep box", "Fish could be kept alive in the water, in a box of wicker, until they are wanted.",
        "a wicker box sunk in the water to keep caught fish alive and fresh", "usual",
        A("fish by hand|salt fish|angle", "With more fish than could be eaten"), A("fish by hand", "You left a fish penned in a pool, and found it living the next day", rep="same", p=.06),
        S(r"rot|spoil|stink|stench", "With the smell of spoilt fish about", p=.08), H("aim_basket|rods_weave", .04), G("keep box"), X("leave:fish|wet:fish"))
    craft("keep box", "aim_keep_box", "rods_weave")
    piece("narrows_gather", "a narrow place gathers what passes", "If most of a river is closed, all that swims must go by the gap that is left.",
          "closing off most of a river or stream so that all the fish must pass one gap; a fence of stakes across water", "rare",
          A("fence|herd|fish by hand|clear the leat", "As you drove things toward a gap"), S(r"beaver|dam|flood|drift", "You saw how the drift piled against a fallen tree and the water ran at one side", p=.1),
          X("try:the river|try:water|join:stakes"), leads=(("if half the water were shut, where would they all go?", "try"),))
    aim("aim_weir", "a fish weir", "A fence across the river could turn all the fish into traps at its gap.",
        "a great fence of stakes and wattle across the river with traps in its gap to take the whole run of fish", "rare",
        A("fish by hand|trap in water|fence", "Looking across the water"), H("narrows_gather", .06), H("aim_trap_water|fish_edges", .02), X("try:the river|try:water"))
    knack("knack_weir", "staking a river bed", "You have the way of it: the stakes go in leaning upstream, close set, the wattle let down to the bed.",
          "how to set stakes firmly in a river bed against the current for a weir", "rare", X("try:the river|try:water|join:timber|join:stakes"))
    craft("weir", "aim_weir", "narrows_gather", "funnel", "rods_weave", knack="knack_weir")

    piece("mesh", "a mesh stops what is too big for it", "Cord knotted in squares lets the water by, and stops whatever is bigger than the squares.",
          "knotting cord into an open mesh or net which lets water or air through but holds fish or birds", "usual",
          A("twist cord|snares|mend gear|fish by hand", "With cord in your fingers"), G("gill net|dip net"), X("join:cord|shape:cord|break:gill net"),
          S(r"spider|web", "You saw a web with a fly in it", p=.3), A("twist cord", "Your cord fell in a tangle, and a stick would not go through it", rep="same", p=.05),
          leads=(("what would cord hold, if it were tied across itself?", "join"),))
    piece("sinks_floats", "a stone keeps the foot down", "A stone tied to the foot of a thing keeps it standing in the water.",
          "weights of stone at the lower edge to hold a net or line down in water", "plain",
          A("fish by hand|angle|trap in water|twist cord", "As the water took your line"), X("wet:stone|join:stone|join:cord|try:water"), G("gill net|set line"),
          leads=(("how would a slack thing be made to hang straight in the water?", "join"),))
    aim("aim_gill_make", "a standing net", "A wall of mesh hung in open water would hold the fish that swim into it.",
        "a net hung in open water that fish swim into and stick in by the gills", "rare",
        A("fish by hand|angle|twist cord|trap in water", "Watching fish you could not reach"), H("mesh", .05), H("mesh|sinks_floats", .1), G("gill net"), X("try:water|try:the river"))
    knack("knack_net", "an even mesh", "You have the way of it: every knot over the same flat stick, so all the squares are of one size.",
          "how to knot a net evenly, all meshes the same size, with a gauge", "usual", X("join:cord|shape:cord"))
    craft("gill nets", "aim_gill_make", "mesh", "sinks_floats", knack="knack_net")
    aim("aim_gill_set", "setting a net by night", "A net could stand in the open water from dusk to morning.",
        "setting a net across open water at dusk and lifting it in the morning", "usual",
        A("gill nets|trap in water|fish by hand", "At the edge of the deep water"), H("aim_gill_make", .1), H("fish_edges", .02), G("gill net"))
    craft("gill net", "aim_gill_set", "fish_edges", "sinks_floats")
    aim("aim_dip_net", "a dip net", "A bag of mesh on a pole could lift fish out at the bank.",
        "a small hoop net on a pole for scooping fish up at the edge", "plain",
        A("fish by hand|angle|cut withies", "As a fish slid through your fingers"), H("mesh", .15), G("dip net"), X("join:cord|try:water"))
    craft("dip net", "aim_dip_net", "mesh", "rods_weave")
    aim("aim_set_line", "a line left overnight", "A long line with many baited hooks could be left in the water while one sleeps.",
        "a line with many hooks or baits set in the water overnight and lifted in the morning", "plain",
        A("angle|hand line|bone hook|fish by hand", "Sitting over one hook"), G("set line"), H("fish_edges", .06), X("leave:hand line|leave:the river|try:water"))
    craft("set line", "aim_set_line", "fish_edges")
    aim("aim_bird_net", "netting birds", "Birds come down to others of their kind, and a net could be lying there.",
        "catching birds or wildfowl with nets spread where they land, and decoys", "rare",
        A("fish by hand|hunt the wild|pest work|guard the field", "As the birds came down together"), H("mesh", .03), S(r"duck|geese|goose|fowl|flock|birds", "You watched a flock settle", p=.03), X("try:birds|leave:bread|leave:grain"))
    piece("birds_to_birds", "birds come down to birds", "A flock lands where it sees others of its kind already feeding.",
          "wild birds land where they see other birds feeding; a decoy draws them", "usual",
          A("hunt the wild|pest work|sow|guard the field|forage", "As you watched the birds"), S(r"duck|geese|goose|fowl|flock|birds", "You saw a second flock come down to the first", p=.06), X("leave:grain|leave:bread|try:birds"))
    craft("net", "aim_bird_net", "mesh", "birds_to_birds")
    aim("aim_sack", "a sack", "Cord could be woven close like wattle, into a bag that holds grain.",
        "weaving cord or thread into cloth or a bag to hold grain and loose goods", "usual",
        A("twist cord|reap|mill|grind|dress and spin", "As the grain ran through your fingers"), W("", "When the grain was more than you could carry", .05), G("sack"), H("rods_weave", .05), X("shape:cord|join:cord"))
    craft("sack", "aim_sack", "rods_weave")
    piece("flax_threads", "rotted flax comes to threads", "Flax that has lain and rotted breaks away to long fine threads when it is beaten.",
          "retted or rotted flax stalks, beaten and combed, leave long strong fibres fit for thread", "usual",
          A("pull flax|ret flax|twist cord|hay", "As you turned the wet stalks"), A("ret flax", "A forgotten bundle fell to threads in your hands", rep="same", p=.2), X("break:retted flax|break:flax|wet:flax|shape:retted flax"), S(r"flax", "You passed the flax where it lay", p=.06),
          leads=(("what is left of this stalk, when the soft of it is gone?", "break"),))
    aim("aim_spin", "cord from flax", "Thread as long as one likes could be had from flax, twisted as it is drawn out.",
        "making cord or thread out of flax rather than from bark or withies; spinning fibres", "usual",
        A("twist cord|pull flax|ret flax", "As your cord ran short"), H("flax_threads", .2), X("shape:retted flax|shape:flax"), W("make", "When there was not cord enough", .06))
    craft("dress and spin", "aim_spin", "flax_threads")

    # ================================================================== stone, fire and metal
    piece("green_stone", "green stone", "The green in the rock is a stone of its own, heavy, and comes away from the grey.",
          "a green or blue heavy stone in the cliff or rocks, different from common stone: copper ore in the seam", "plain",
          A("do:gather", "As you passed under the rock", when=("cover:rock",)), S(r"green|stained|copper in the rock|seam|scar", "The green stain on the rock caught your eye", p=.15), G("copper ore"),
          A("bury|cairn|clear for building|dig a strip", "As your tool struck stone"), X("break:stone|break:rock|break:scar|break:cliff|heat:stone"),
          leads=(("what is the green in that rock?", "break"),))
    aim("aim_mine", "getting out the green stone", "The green stone could be dug out of the rock, and brought home.",
        "digging or breaking ore, green stone, out of the cliff or rock face: mining", "plain",
        H("green_stone", .25), A("do:gather", "Standing before the rock", when=("cover:rock",)), X("break:rock|break:stone|break:scar|break:cliff"), G("copper ore"))
    craft("mine", "aim_mine", "green_stone")
    piece("rock_beds", "rock parts along its beds", "Rock lies in beds, and splits flat along them where a crack is opened.",
          "stone splits along its natural layers or cracks if one drives something in", "plain",
          A("do:gather|cairn|bury|clear for building", "As you shifted the stones"), S(r"frost|crack|rockfall|scar|cliff", "You saw where the frost had split the rock", p=.1), X("break:stone|break:rock|break:cliff|break:scar|wet:stone"), G("stone"),
          leads=(("where does a stone break, if one lets it choose?", "break"),))
    aim("aim_quarry", "getting stone", "Good flat stone could be split out of the rock, as much as one wants.",
        "getting building stone by splitting it out of the rock: quarrying", "plain",
        A("repair|cairn|clear for building|small room", "As you looked for stone to build with"), H("rock_beds", .25), W("build", "When there was no stone to build with", .2), X("break:rock|break:cliff"), G("stone"))
    craft("quarry", "aim_quarry", "rock_beds")
    piece("dry_bond", "each stone over two", "Stones laid flat, each across the joint of the two below, stand with nothing between them.",
          "building with stones without mortar, each overlapping the joint beneath; how a dry wall stands up", "plain",
          A("cairn|bury|clear for building|repair|quarry", "As you set one stone on another"), X("join:stone|break:wall"), S(r"wall|cairn|ruin", "You looked at how the old stones lay", p=.05), A("clear for building", "A heap you threw down leaned, and did not fall", rep="same", p=.08),
          leads=(("why does this heap stand, and that one slide?", "join"),))
    aim("aim_wall", "a wall of stone", "A whole field could be closed with stones from its own ground.",
        "a dry stone wall round a field in place of a fence", "plain",
        A("fence|clear|dig a strip|herd|clear for building", "As you threw the stones aside again"), H("dry_bond", .12), S(r"stray|broke in|trampled|fence", "You saw the fence down again", p=.06))
    craft("wall", "aim_wall", "dry_bond")
    piece("stone_holds_heat", "stone holds the heat", "Stone about a fire is warm long after the fire is out.",
          "stones round a fire keep and give back its heat; a stone hearth or oven stays hot", "plain",
          A("camp|fire ring|bread|dry meat|hot smoke meat|make tallow lights", "As you sat by the embers"), X("heat:stone"), S(r"cold|frost|embers|hearth|fire", "On a cold night, your hand found a stone still warm", p=.05),
          leads=(("why is this stone warm yet, and the ash cold?", "heat"),))
    aim("aim_hearth", "a hearth of stone", "A fire could live in the house, on a bed of stone, and not burn it down.",
        "a safe stone fireplace inside the house for warmth and cooking", "plain",
        A("fire ring|small room|bread|camp", "As you carried your pot out to the fire"), S(r"cold|frost|snow|smoke", "On a cold night", p=.06), H("stone_holds_heat", .2), X("join:stone|heat:stone"))
    craft("hearth", "aim_hearth", "stone_holds_heat")
    piece("closed_heat", "heat kept in bakes all round", "A fire shut in with stone, then raked out, bakes what is put in its place from every side.",
          "a closed chamber heated by a fire and then used to bake; heat from all sides", "usual",
          A("bread|hearth|dry meat|hot smoke meat|fire ring", "As you turned the bread in the ashes"), A("bread", "A loaf slid under a hot stone, and came out risen", rep="same", p=.06), X("heat:stone|heat:bread|heat:grain|heat:meal|heat:flour"), H("stone_holds_heat", .03),
          leads=(("what if the heat could not get out?", "heat"),))
    aim("aim_oven", "an oven", "A chamber of stone could bake many loaves at once, on one firing.",
        "a stone oven to bake much bread at one time and save wood", "usual",
        A("bread|grind|hearth|firewood", "Baking one loaf after another"), S(r"firewood|wood is|hungry", "Counting the wood left", p=.03), H("closed_heat", .12), H("aim_hearth|dry_bond", .03))
    craft("oven", "aim_oven", "closed_heat", "dry_bond")
    piece("smothered_wood", "smothered wood goes black, not to ash", "Wood that burns covered, with hardly any air, turns black and light and does not burn away.",
          "wood covered with earth or turf while it burns chars to charcoal instead of ash", "usual",
          A("firewood|fire ring|tend the smoke|burn|clear|camp", "As you raked out an old fire"), A("burn|clear|burn the stubble", "Under the turf where the brush had burned, you turned up black wood, light as straw", rep="same", p=.2), G("charcoal"), X("heat:timber|heat:firewood|heat:wood|leave:timber|leave:firewood"),
          S(r"house fire|burnt|burned", "In the burnt place you found beams gone black and not to ash", p=.3),
          leads=(("what would wood do, if its fire were starved?", "heat"),))
    piece("char_hot", "black wood burns hotter", "Black, charred wood gives a fierce small fire, hotter than any of fresh wood, with no smoke.",
          "charcoal burns hotter and cleaner than wood; a fuel for a fierce heat, to melt or harden things", "usual",
          A("charcoal|firewood|fire ring|hearth|tend the smoke", "As you fed the fire the last black ends"), X("heat:charcoal|heat:charred wood"), S(r"charcoal", "You warmed your hands at a fire of black wood", p=.05), H("smothered_wood", .08),
          helps=(("craft:charcoal", 2.0),), leads=(("how hot does the black wood burn, by itself?", "heat"),))
    aim("aim_charcoal", "charcoal", "Wood could be charred on purpose, in a covered heap, and kept for a hotter fire.",
        "making charcoal: burning a heap of wood slowly under cover to get a better, lighter fuel", "usual",
        A("fell|firewood|clear|burn", "As you looked at how much wood a fire eats"), H("smothered_wood", .12), H("char_hot", .1), G("charcoal"), X("heat:timber|heat:wood"))
    knack("knack_clamp", "tending a covered heap", "You have the way of it: the heap is closed wherever it breaks, and opened only when the smoke runs thin and blue.",
          "how to keep a covered wood fire smouldering without letting it burn up, when to open it", "usual", X("heat:timber|heat:firewood|heat:wood"))
    craft("charcoal", "aim_charcoal", "smothered_wood", knack="knack_clamp")
    piece("blown_fire", "a blown fire whitens", "A fire that is blown on goes from red to white.",
          "blowing air into a fire, with breath, wind or a skin bag, makes it much hotter: bellows", "usual",
          A("fire ring|hearth|bread|tend the smoke|hot smoke meat|make tallow lights", "As you blew up the fire"), S(r"wind|gale|storm", "The wind got into the fire and it roared white", p=.08), X("heat:hide|join:hide|heat:firewood|heat:timber|heat:charcoal"), A("slaughter", "You trod on a bladder by the fire, and the embers leapt", rep="same", p=.04),
          leads=(("how is it that my breath makes the ember white?", "heat"),))
    piece("metal_in_stone", "the green stone sweats metal", "In a fierce enough heat the green stone gives up red drops that are not stone.",
          "heating green ore strongly makes red metal, copper, come out of the stone", "rare",
          A("mine|hearth|oven|fire ring", "As you looked into the fire"), A("fire ring|hearth|oven|camp", "A green stone had lain in the fire; in the ash was a red bead", rep="same", near=("act:mine", "item:copper ore"), p=.1), X("heat:copper ore|heat:green stone|heat:ore"), G("copper"), H("green_stone|char_hot", .01),
          helps=(("craft:mine", 1.5), ("char_hot", 2.0), ("blown_fire", 2.0)), leads=(("could this green stone burn, or melt?", "heat"), ("what would a hotter fire do to it?", "heat")))
    aim("aim_smelt", "getting metal out of stone", "Metal could be got out of the green stone.",
        "copper or metal could be obtained from stone or ore, by any means: smelting", "rare",
        A("mine|crude tool|quarry", "As the green dust stained your hands"), H("metal_in_stone", .3), G("copper|copper tool|coin", "Wondering what the red metal was made from"), X("heat:copper ore|heat:green stone|heat:ore"))
    knack("knack_smelt", "when to draw the metal", "You have the way of it: when the fire's edge burns green and the slag runs, it is time.",
          "how long to heat the ore and when to draw the metal; signs in the fire that copper is ready", "rare", X("heat:copper ore|heat:green stone|heat:ore"))
    craft("smelt", "aim_smelt", "craft:mine", "metal_in_stone", "blown_fire", one_of=(("char_hot",), ("smothered_wood", "closed_heat")), knack="knack_smelt")
    piece("metal_beats", "metal spreads under a blow", "The red metal does not break when it is struck: it spreads, and grows hard.",
          "copper can be hammered into shape on a stone and hardens as it is beaten", "usual",
          A("smelt|crude tool|mine", "As your tool struck the metal"), X("shape:copper|break:copper|heat:copper|break:coin|shape:coin"), G("copper tool|copper hook|coin"), S(r"copper", "You turned the red metal over in your hand", p=.05),
          leads=(("does it break, or bend?", "break"),))
    aim("aim_anvil", "a place to work metal", "A block to beat on beside a blown fire would be a place to work in metal.",
        "a smithy: a heavy block and a bellows by the hearth for melting and hammering metal", "rare",
        A("crude tool|mine|hearth|smelt", "As you looked for somewhere to beat"), H("blown_fire|metal_in_stone", .1), H("metal_beats", .1), X("heat:copper ore|heat:green stone|heat:ore|shape:copper|join:hide"))
    craft("anvil", "aim_anvil", "blown_fire", "stone_holds_heat")
    aim("aim_copper_tool", "a tool of metal", "A tool could be made of metal, and would keep an edge that stone does not.",
        "a hand tool, axe, knife or blade made of copper metal instead of stone", "usual",
        A("crude tool|fell|reap|crude weapon|mine", "As your tool went blunt again"), S(r"worn|blunt|broke", "You looked at your worn tool", p=.05), G("copper tool|copper"), H("metal_beats", .15), X("shape:copper"))
    knack("knack_edge", "drawing out an edge", "You have the way of it: beat, warm, beat again, and the edge last of all.",
          "how to hammer and re-heat copper without it cracking, to make a good edge", "usual", X("shape:copper|heat:copper"))
    craft("copper tool", "aim_copper_tool", "metal_beats", "craft:smelt", knack="knack_edge")
    aim("aim_copper_hook", "hooks of metal", "A fish hook could be bent out of a sliver of metal, and not snap.",
        "fish hooks made of copper instead of bone", "plain",
        A("bone hook|angle|set lines|hand line", "As another hook snapped"), G("copper hook"), H("metal_beats", .1), X("shape:copper"))
    craft("copper hook", "aim_copper_hook", "metal_beats", "craft:smelt")
    aim("aim_coin", "tokens all will take", "Small pieces of metal, all alike, could stand for what is owed, if everyone would take them.",
        "coins or tokens of metal used for trade, accepted by everyone as payment", "rare",
        A("do:accept|do:give|do:release|copper tool", "As you reckoned up who owed what"), S(r"owe|owed|debt|offer", "You heard again of what was owed", p=.03), G("coin"), H("metal_beats", .03))
    craft("coin", "aim_coin", "metal_beats", "craft:smelt")

    # ================================================================== milk, salt and keeping
    piece("udder", "a cow lets down her milk to a hand", "A cow with a calf lets down her milk to a quiet hand as she does to the calf.",
          "milk can be drawn from a cow by hand, like a calf sucking, if she is calm and has calved", "plain",
          A("herd|care|shut|slaughter|dry fodder", "As you stood among the cows with their calves"), S(r"calf|calves|in milk|udder|cow", "You watched a calf at its mother", p=.15), G("milk"), X("try:cow|try:cows|try:the cow|try:cattle|try:herd|shape:cow"),
          leads=(("would she give it to a hand, as she does to the calf?", "try"),))
    aim("aim_milk", "milk from the cows", "The cows' milk could feed people too.",
        "people could drink or use the milk of cows: milking", "plain",
        A("herd|care|shut|hay", "As you saw the calf drink its fill"), S(r"hungry|little food|calf|in milk", "You thought of the children", p=.1), H("udder", .3), G("milk|cheese"), X("try:cow|try:cows|try:cattle|try:herd"))
    craft("milk", "aim_milk", "udder", lands="capable")
    piece("curd", "old milk parts in two", "Milk left standing in the warm thickens, and parts into white curd and thin water.",
          "milk that stands goes sour and thick, and separates into curds and whey", "plain",
          A("milk|slaughter|care", "As you looked into yesterday's milk"), A("milk", "A pail left by the fire had set like jelly", rep="same", p=.25), S(r"sour|milk", "You smelt the sour milk", p=.15), X("leave:milk|heat:milk|join:milk|wet:milk"), G("cheese"),
          leads=(("what becomes of milk, if nobody drinks it?", "leave"),))
    piece("press_dry", "what is pressed dry keeps", "A thing with the water pressed or drawn out of it keeps long after the wet is rotten.",
          "removing water, by pressing, drying or salt, keeps food from rotting", "plain",
          A("dry meat|salt meat|salt fish|hay|dry fodder|smoke meat", "As you put the dry by for winter"), S(r"rot|spoil|mould|stink", "The wet was rotten, and the dry was not", p=.12), X("break:milk|join:salt|join:milk|break:curd|leave:milk|shape:curd"), G("dried meat|salt meat|cheese"),
          leads=(("what is it in a thing that rots: the thing, or its wet?", "break"),))
    piece("cool_ground", "it is cool under the floor", "Below the ground it is cool all summer, and does not freeze in winter.",
          "underground or below the floor the air stays cool, good for keeping food", "plain",
          A("bury|dig a strip|clear for building|ret flax", "As you stood in the hole you had dug"), S(r"heat|hot|summer|warm", "In the heat, you put your hand in a hole and found it cold", p=.05), X("leave:milk|leave:meat|leave:fish|leave:cheese|leave:roots"), A("do:give", "What you had buried came up as fresh as it went in", rep="same", p=.1, near=("act:bury",)),
          leads=(("where does it stay cool, when all the house is hot?", "leave"),))
    aim("aim_cellar", "a room under the floor", "A room dug under the house would keep food cool.",
        "a cellar: a cool store dug below the floor to keep food longer", "usual",
        A("bury|salt meat|dry meat|bins|small room|dig a strip", "As you looked for somewhere to keep the food"), S(r"rot|spoil|mould|heat", "With the food going off in the heat", p=.1), H("cool_ground", .15), X("leave:milk|leave:meat"))
    craft("cellar", "aim_cellar", "cool_ground")
    aim("aim_cheese", "milk that keeps", "Milk could be made into something that keeps for months.",
        "turning milk into a solid food which can be stored a long time: cheese", "usual",
        A("milk|salt meat|dry meat|care", "As the milk went to waste again"), S(r"sour|milk|rot", "You poured away the spoilt milk", p=.12), H("curd", .06), H("curd|press_dry", .12), G("cheese"), X("leave:milk|join:milk|heat:milk"),
        leads=(("must it all be drunk the day it is drawn?", "leave"),))
    knack("knack_cheese", "turning the curd", "You have the way of it: the curd is cut small and warmed slowly, pressed, salted and turned every day.",
          "how to treat curd: cutting, warming, pressing, salting and turning it so it does not go bad", "usual", X("break:milk|heat:milk|join:milk|join:salt|leave:milk|break:curd|shape:curd|join:curd"))
    craft("cheese", "aim_cheese", "craft:milk", "curd", "press_dry", "craft:cellar", knack="knack_cheese")
    piece("brine_dries", "the spring leaves white when it dries", "Where the bitter spring dries, or is boiled off, a white crust of salt is left.",
          "boiling or drying salty spring water or sea water leaves salt", "usual",
          A("do:gather|salt meat|bread|hearth", "As you wiped the white from the pot"), S(r"brine|salt spring|white crust|salt", "You licked your fingers by the spring", p=.1), X("heat:brine|heat:water|heat:spring|leave:brine|leave:water|heat:sea"), G("salt"),
          leads=(("what is the white that is left when this water is gone?", "heat"),))
    piece("metal_pan", "metal stands the fire", "A dish of metal stands over a fire day after day, and lets the heat through.",
          "a pan or vessel of copper does not crack over the fire, and heats what is in it", "usual",
          A("copper tool|smelt|hearth|bread", "As a pot cracked over the fire"), X("heat:copper|shape:copper"), H("metal_beats", .06), G("copper"))
    aim("aim_boil_salt", "salt from the spring", "All the salt one wants could be boiled out of the bitter spring.",
        "getting salt by boiling down brine or spring water over a fire", "usual",
        A("salt meat|salt fish|do:accept", "As you counted the salt left"), W("make", "When there was no salt", .1), H("brine_dries", .2), G("salt"), X("heat:brine|heat:water|heat:spring"))
    craft("boil salt", "aim_boil_salt", "brine_dries")
    aim("aim_brine_pan", "a great pan for brine", "A broad flat pan over a long fire would boil off a whole spring's water.",
        "a wide shallow metal pan over a furnace for boiling much brine at once", "rare",
        A("boil salt|hearth|smelt|salt meat", "Boiling one small pot after another"), H("brine_dries|metal_pan", .12), H("aim_boil_salt", .03), X("heat:brine|heat:copper"))
    craft("brine pan", "aim_brine_pan", "brine_dries", "metal_pan", "craft:smelt")

    # ================================================================== wood and carrying
    piece("boards", "a log splits along its grain", "A straight log opened at the end splits all the way down into boards.",
          "splitting timber along its grain with wedges to make flat boards or planks", "plain",
          A("fell|firewood|small room|fence|beds", "As the log opened under your tool"), X("break:timber|break:log|break:wood|shape:timber"), G("chest|barrel|handcart"), S(r"lightning|split|storm", "You saw a tree the storm had split from crown to root", p=.15),
          leads=(("if this log will open at the end, will it open all the way?", "break"),))
    piece("hoop_holds", "a tight band holds all together", "A band driven tight about a ring of boards holds every one of them.",
          "a hoop pulled tight round staves or a hollowed log keeps them together and watertight", "usual",
          A("twist cord|cut withies|firewood|small room", "As you bound a bundle tight"), X("join:timber|join:withies|wet:timber|join:boards|shape:withies"), G("barrel|salting tub"), A("firewood", "A bundle bound green would not come apart when it dried", rep="same", p=.06),
          leads=(("what would hold many boards as one?", "join"),))
    aim("aim_chest", "a chest", "Boards could make a box with a lid, to keep things safe and dry.",
        "a wooden box with a lid for storing goods", "plain",
        A("bins|beds|small room|fell", "As you looked for a place to put things"), S(r"theft|stole|missing|damp|mice|rats", "You thought of what had been got at", p=.08), H("boards", .12), G("chest"), X("join:timber|join:boards"))
    craft("chest", "aim_chest", "boards")
    aim("aim_tub", "a tub for salting", "A tub that holds its wet would salt meat and fish better than a heap does.",
        "a wooden tub to hold meat or fish in salt and brine", "plain",
        A("salt meat|salt fish|slaughter", "As the brine ran away through the floor"), H("hoop_holds", .12), H("boards", .03), G("salting tub"), X("wet:timber|join:timber"))
    craft("salting tub", "aim_tub", "hoop_holds", "boards")
    aim("aim_barrel", "a barrel", "Shaped boards hooped at both ends would hold anything, wet or dry, and roll.",
        "a barrel of staves and hoops to store and carry wet or dry goods", "usual",
        A("salt meat|salt fish|boil salt|salting tub", "As you wished the tub had a second end"), W("", "When the load was too much to lift", .05), H("hoop_holds|boards", .05), G("barrel"), X("join:boards|join:timber"))
    knack("knack_staves", "the belly of a stave", "You have the way of it: each board wide at the waist and narrow at the ends, bent over a fire.",
          "how to shape and bend staves so that a barrel closes tightly", "usual", X("shape:timber|heat:timber|shape:boards|join:timber"))
    craft("barrel", "aim_barrel", "hoop_holds", "boards", knack="knack_staves")
    piece("rollers", "what rolls is light to push", "A heavy thing set on something round goes along at a push.",
          "a load on rollers or wheels moves easily; round logs under a load", "usual",
          A("fell|clear for building|quarry|small room|repair", "As a log got away from you down the slope"), W("", "As you strained at a load that would not move", None), X("try:timber|try:log|try:stone|shape:timber|join:timber"), G("handcart"), A("fell", "A stone you were dragging rode up on a round branch, and ran", rep="same", p=.05),
          leads=(("why does the log run, and the stone stay?", "try"),))
    aim("aim_handcart", "a cart to push", "A box on something that rolls would carry in one go what takes many trips.",
        "a cart with wheels pushed by hand, to carry heavy loads", "usual",
        A("dung|manure|hay|reap|repair", "On the third trip with the same load"), W("", "When you could carry no more", None), H("rollers", .1), G("handcart"), X("join:timber|try:timber"))
    craft("handcart", "aim_handcart", "rollers", "boards")
    piece("beam_post", "a beam tied both ways stands", "Uprights with a beam across, pinned and braced at a slant, do not lean.",
          "a timber frame: posts, beams and slanting braces make a big roof stand", "usual",
          A("small room|fell|granary|stalls|repair|woodshed", "As you set up the posts"), S(r"roof|leak|storm|fell in|damage", "You looked at what the storm had left standing", p=.08), X("join:timber"), leads=(("what stops a post from leaning?", "join"),))
    aim("aim_medium", "a bigger house", "A house could be framed large enough for two families' beds and stores.",
        "building a larger room or house with a timber frame on stone", "plain",
        A("small room|beds|bins|repair|care", "As you stepped over each other in the house"), S(r"crowd|no bed|born|child", "You thought of how many slept in one room", p=.08), H("beam_post", .1))
    craft("medium room", "aim_medium", "beam_post", "dry_bond")
    aim("aim_hall", "a hall", "One roof could be raised wide enough for everyone at once.",
        "a great hall for the whole village to meet, eat or store in", "rare",
        A("medium room|do:meet|do:come|granary", "As you stood talking in the cold"), H("aim_medium|beam_post", .03), S(r"meeting|gather", "When there was nowhere for all to sit", p=.05), X("join:timber"))
    knack("knack_truss", "raising a wide frame", "You have the way of it: the frames are pinned flat on the ground, and reared one by one.",
          "how to lift and join big roof frames over a wide span", "rare", X("join:timber|try:timber"))
    craft("hall", "aim_hall", "craft:medium room", "beam_post", knack="knack_truss")
    piece("arch", "stones leaning together hold each other up", "Stones set leaning to one another over a gap hold one another up, and bear weight.",
          "an arch or vault: wedge shaped stones over an opening support each other", "rare",
          A("wall|oven|quarry|cairn", "As you closed the top of it"), X("join:stone"), S(r"cave|ruin|rockfall", "You stood under two great stones that had fallen together", p=.1), H("dry_bond|closed_heat", .01), leads=(("what holds a stone up, with nothing beneath it?", "join"),))
    aim("aim_vault", "a roof of stone", "A room could be roofed in stone, that no fire or thief gets through.",
        "a stone vault: a strong room or roof made of stone", "rare",
        A("wall|cellar|medium room", "As you looked up at the thatch"), S(r"theft|stole|house fire|burnt", "After what was lost", p=.1), H("arch", .1), X("join:stone"))
    craft("vault", "aim_vault", "arch", "craft:quarry")
    aim("aim_standing", "a standing stone", "One great stone set on end would be seen and remembered by those not yet born.",
        "raising a big upright stone as a monument or marker", "plain",
        A("bury|cairn|carved post|quarry", "As you thought of the dead"), S(r"grave|died|death|boundary", "You passed the graves", p=.08), X("try:stone"))
    craft("standing stone", "aim_standing", "rock_beds")

    # ================================================================== beasts at work, and the fields
    piece("shoulder_pull", "an ox pulls with its shoulders", "An ox leans into whatever lies across its shoulders, and will draw it all day.",
          "an ox can pull a weight if a yoke or harness bears on its shoulders", "usual",
          A("herd|care|fence|shut|dry fodder", "As the ox leaned on the rail and it gave"), X("try:ox|try:oxen|try:the ox|join:hide|try:cattle"), G("harness"), S(r"\box\b|oxen|bull", "You watched the ox shoulder the gate", p=.06),
          leads=(("what could that beast not move, if it chose to lean?", "try"),))
    aim("aim_harness", "a harness", "Straps and a bar could set an ox to carry or pull.",
        "a harness or yoke so an ox can carry packs or pull loads", "usual",
        A("herd|dung|hay|fell|manure", "As you carried what the ox could have"), W("", "When the load was too heavy for you", None), H("shoulder_pull", .15), G("harness"), X("try:ox|join:hide"))
    craft("harness", "aim_harness", "shoulder_pull")
    piece("turned_soil", "turned ground is clean ground", "Where the ground is turned right over, the weeds are buried and the corn comes thick.",
          "turning the soil over buries weeds and loosens the ground so crops grow better", "plain",
          A("dig a strip|hoe|weed|sow|clear|pull flax", "As you turned the clods"), S(r"weed|thin crop|poor crop", "You saw how the weeds stopped where the digging began", p=.08), X("break:field|break:soil|break:ground|try:field"), leads=(("where do the weeds go, if the ground is laid upside down?", "break"),))
    aim("aim_plough", "a plough", "A great hoe could be dragged through the ground by beasts, and turn it over as it went.",
        "a plough: a tool pulled by oxen that turns the soil", "rare",
        A("dig a strip|hoe|sow|harness", "At the end of a long row"), H("turned_soil|shoulder_pull", .1), G("wooden plough"), X("try:ox|try:field|shape:timber"))
    knack("knack_share", "the set of the blade", "You have the way of it: the blade goes in at a slant, and a board behind it lays the sod over.",
          "the angle and shape of a plough's blade and board", "rare", X("shape:timber|try:field|shape:copper"))
    craft("wooden plough", "aim_plough", "turned_soil", "metal_beats", "craft:smelt", knack="knack_share")
    aim("aim_ploughing", "ploughing with oxen", "Two oxen side by side could draw a plough, and do in a day what takes a week.",
        "working a field with a pair of yoked oxen and a plough", "usual",
        A("wooden plough|dig a strip|harness|herd", "As you looked from the oxen to the field"), H("aim_plough", .1), H("shoulder_pull|turned_soil", .05), G("wooden plough"), X("try:ox|try:oxen"))
    craft("plough", "aim_ploughing", "shoulder_pull", "turned_soil")
    piece("water_falls", "water goes by the lowest way", "Standing water leaves by any cut lower than itself.",
          "water drains away through a ditch or channel dug lower than it", "plain",
          A("dig a strip|clear the leat|weed|hoe", "As your trench filled and ran"), S(r"flood|wet ground|standing water|waterlogged|rain", "You saw where the puddle found its way out", p=.08), X("try:field|break:ground|try:water|wet:ground"), leads=(("where would this water go, if it were let?", "try"),))
    aim("aim_ditch", "draining a field", "Wet ground could be made good by cutting a way for its water.",
        "ditching to drain a wet or waterlogged field", "plain",
        A("sow|weed|dig a strip|reap", "As your feet sank in the field"), S(r"flood|waterlogged|wet ground|drowned", "You saw the corn standing in water", p=.12), H("water_falls", .15))
    craft("ditch", "aim_ditch", "water_falls")
    piece("soil_slides", "a bank stops the soil", "On a slope the good soil washes down, and stops wherever something lies across.",
          "soil washes downhill and gathers behind a wall or bank across the slope", "usual",
          A("wall|hoe|sow|fence|dig a strip", "As you saw the earth heaped above the stones"), S(r"washed|rain|slope|hill", "After the rain you saw the soil lying against the fence", p=.07), X("try:field|join:stone"))
    aim("aim_terrace", "steps on a hillside", "A hillside could be made into steps, each of them level and deep.",
        "terracing a hill into level fields with banks or walls", "rare",
        A("wall|dig a strip|hoe|clear", "As you worked the slope with one foot below the other"), H("soil_slides", .1), S(r"washed|slope", "You saw the soil gone from the top of the field", p=.04))
    craft("terrace", "aim_terrace", "soil_slides", "dry_bond")
    piece("like_from_like", "like comes of like", "The fattest ears come from the seed of fat ears.",
          "seed from the best plants grows better plants; offspring are like their parents", "usual",
          A("sow|reap|weed|grind|herd", "As you rubbed out an ear in your palm"), X("try:grain|break:grain|leave:grain|try:seed|try:rye"), S(r"calf|ear|ripe|harvest", "You saw how like its mother it was", p=.04))
    aim("aim_seed", "choosing the seed", "One could keep the best of the crop to sow, and not the rest.",
        "selecting seed corn from the best plants to improve the crop", "usual",
        A("reap|sow|grind", "As you took seed from the common heap"), H("like_from_like", .15), S(r"poor crop|thin crop|harvest", "After a thin harvest", p=.05), X("try:grain|try:seed"))
    craft("select seed", "aim_seed", "like_from_like")
    aim("aim_dibble", "setting seed one by one", "Seed put into holes one by one would waste none of it.",
        "dibbling: planting each seed by hand in a hole to save seed", "plain",
        A("sow|hoe|weed|dig a strip", "As the birds took what you had cast"), S(r"birds|crows|rook|seed", "You saw the birds at the new sown ground", p=.08), X("try:seed|try:grain|try:beans|try:field"))
    craft("method: dibble", "aim_dibble", lands="known")

    # ================================================================== mills
    piece("grooves_cut", "a grooved stone cuts", "Grain goes to meal faster between stones that are grooved than between smooth ones.",
          "cutting furrows in grinding stones makes them grind better", "usual",
          A("grind|hand mill|quarry|dress millstones", "As you ground the day's meal"), X("break:stone|shape:stone|break:grain"), G("flour|meal"), leads=(("why does the new stone grind, and the old one only slide?", "break"),))
    aim("aim_millstones", "great millstones", "Stones too heavy for a hand could be turned by a beast, and grind for everyone.",
        "big millstones turned by an ox to grind much grain", "usual",
        A("grind|hand mill|bread|mill", "With your arms aching from the quern"), H("grooves_cut|shoulder_pull", .1), S(r"grind|flour|meal", "As you heard the querns going at every door", p=.03), X("shape:stone|try:ox"))
    craft("millstones", "aim_millstones", "grooves_cut", "shoulder_pull", "craft:quarry")
    piece("water_pushes", "running water does not tire", "Running water pushes at a board all day and all night.",
          "a river's current pushes on a paddle or board; water power can do work", "usual",
          A("fish by hand|clear the leat|ret flax|cut withies", "As the river pulled at your legs"), X("try:the river|try:river|try:water|wet:timber|join:timber"), S(r"flood|current|river", "You watched the river carry a tree away", p=.05), leads=(("if it can push me over, what else would it push?", "try"),))
    aim("aim_wheel", "a wheel the river turns", "The river could turn the millstones.",
        "a water wheel: using a river to turn a mill", "very rare",
        A("millstones|mill", "As the ox went round and round"), H("water_pushes|rollers", .03), H("aim_millstones|water_pushes", .08), X("try:the river|try:river|try:water"))
    knack("knack_gear", "turning a turn on its side", "You have the way of it: pegs in one wheel catch the pegs of another set across it.",
          "gears: pegs on wheels to carry the turning of a wheel round to the millstone", "very rare", X("join:timber|shape:timber"))
    craft("water wheel", "aim_wheel", "water_pushes", "rollers", "craft:millstones", "craft:smelt", knack="knack_gear")

    # ================================================================== the hunt, and hiding
    piece("downwind", "beasts smell before they see", "A beast that has the wind of you is gone; one that has not will let you come close.",
          "approach animals from downwind, quietly, so they do not smell or hear you", "plain",
          A("hunt the wild|herd|snare|guard the field", "As the deer lifted its head"), S(r"deer|boar|tracks|fled", "You saw the deer go, and felt the wind on your neck", p=.08), X("try:deer|try:beast|try:game"), leads=(("what told it I was there?", "try"),))
    aim("aim_stalk", "stalking", "One person could come close enough to a deer to be sure of it, by going slowly.",
        "hunting by creeping quietly up to a deer", "usual",
        A("hunt the wild|snare|crude weapon|herd", "After the deer had gone again"), H("downwind", .12), S(r"deer", "You saw the deer at the wood's edge", p=.04), X("try:deer|try:game"))
    craft("stalk", "aim_stalk", "downwind")
    piece("noise_drives", "noise sends them all one way", "A herd runs from noise, all together, and away from it.",
          "driving animals with noise so that they run in one direction, toward a place one chooses", "usual",
          A("herd|guard the field|make clappers|hunt the wild", "As the beasts ran from your shout"), X("try:deer|try:cattle|try:beast|try:herd"), S(r"fled|stampede|ran|scared", "You saw how they all ran together", p=.08))
    aim("aim_drive", "a hunting drive", "Some could drive the beasts, and others wait for them with spears.",
        "a group hunt: beaters drive game on to waiting hunters", "usual",
        A("hunt the wild|hunt with|herd|stalk", "As the deer broke past you"), H("noise_drives", .1), H("aim_stalk", .02), X("try:deer|try:game"))
    craft("hunting drive", "aim_drive", "noise_drives")
    aim("aim_den", "digging out a den", "A beast asleep in its hole could be dug for.",
        "digging out or trapping animals at their burrow, den or lodge", "plain",
        A("hunt the wild|snare|dig a strip|forage", "As you came on a hole with fresh earth at it"), S(r"\bden\b|burrow|lodge|sett|holt|earth", "You marked where it went to ground", p=.12), X("break:den|break:burrow|try:den|break:lodge"))
    craft("den work", "aim_den")
    aim("aim_young", "taking from the nests", "Where many birds nest together, their young could be had for the climbing.",
        "taking young birds from the nests of a colony to eat", "plain",
        A("hunt the wild|forage|fell|gather wild food", "As the birds cried over your head"), S(r"colony|nest|heron|rook", "You heard the young in the nests", p=.12), X("try:nest|try:birds"))
    craft("gather young", "aim_young")
    aim("aim_break_dam", "opening a dam", "If the beasts' dam were opened, the meadow would drain.",
        "breaking a beaver dam to let the flood off a meadow", "plain",
        A("hay|herd|ditch|fell", "As you looked at the drowned meadow"), S(r"beaver|\bdam\b|flooded", "You saw the beavers' dam", p=.2), H("water_falls", .03), X("break:dam|break:beaver dam"))
    craft("break a dam", "aim_break_dam")
    aim("aim_brush", "hiding under brush", "A thing under cut brush would be walked past.",
        "hiding goods under branches and brush", "plain",
        A("firewood|clear|fell|forage", "As you lost your own tool under the cuttings"), S(r"theft|stole|missing|raid", "You thought of what had been taken", p=.15), X("leave:brush|join:brush|leave:grain|leave:salt"))
    craft("hidden: under brush", "aim_brush", lands="known")
    aim("aim_bury_goods", "hiding in the ground", "Goods could be put in the ground where only you would know.",
        "burying goods or food in the ground to hide them", "plain",
        A("bury|dig a strip|clear for building", "As you filled the hole again"), S(r"theft|stole|missing|raid", "You thought of what had been taken", p=.15), X("leave:grain|leave:salt|leave:coin"))
    craft("hidden: buried", "aim_bury_goods", lands="known")
