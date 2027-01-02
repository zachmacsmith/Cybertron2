# Leads: what the checks find in runs

Made by `python3 -m checks leads`; do not edit. Decisions on them are in `verdicts.yaml`, which people and agents write (D4-130).

20 runs read; 4 leads wait for a verdict, 93 have one.

## Waiting

| Rule | Kind of break | Engine commit | Breaks, of cases looked at | Runs | Why | An example |
|---|---|---|---|---|---|---|
| company asked | hunt the wild | ab6f4e59abe2 | 13 of 19 | 2 | 9 times commoner than when judged | 20270102-085230_discovery-greenscar-none_sonnet56, day 4, Golda: asked to hunt the wild with Osric; nothing told them what came of the company |
| gift told | evening | 1c96643af30f | 3 of 238 | 1 | not known | narrowdale_3_ash-haiku55_reed-haiku55, day 25, Rose: Ralf gave Rose 1.2 mushrooms (d24.evening); Rose's messages do not say so |
| hungry beside food | told there was nothing more | 2619844826f0 | 1 of 22 | 1 | not known | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 30, Maud: missed a meal at Hayward House, which held 99.6 meals in the morning (142.2 grain, 0.0 egg); no reason given |
| gift told | evening | 3672813beec4 | 1 of 418 | 1 | not known | m5_opus56_s2312, day 6, Gilbert: Hob gave Gilbert 2 cheese (d5.evening); Gilbert's messages do not say so |

## Decided

| Rule | Kind of break | Engine commit | Breaks, of cases looked at | Runs | What it is | An example |
|---|---|---|---|---|---|---|
| private word | never heard (talk) | ab6f4e59abe2 | 234 of 733 | 6 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | 20270102-085230_discovery-greenscar-goal_sonnet56, day 1, Golda: told Osric privately (talk, word 1 of 1): "Yes. I'll think on the metal, try breaking the green rock, t..."; Osric was never shown it |
| private word | never heard (talk) | 1c96643af30f | 1,141 of 5,867 | 4 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 1, Alice: told Geoffrey privately (talk, word 1 of 1): "Yes, brother. I'll twist cord here this morning, then cut an..."; Geoffrey was never shown it |
| inner names | a building's | 1c96643af30f | 318 of 13,680 | 4 | Raw building ids are printed to people (BC-20) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 8, Simon: read 'reed_byre': - reed_byre, 2 days ago: smoke rising from the Fisher Byre this morning |
| private word | never heard (evening) | 1c96643af30f | 314 of 5,867 | 4 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 1, Gilbert: told Avice privately (evening, word 1 of 2): "Yes, I gave 2 units to trying with you today. Let us both do..."; Avice was never shown it |
| memory kept | cut short | 1c96643af30f | 232 of 1,179 | 4 | A Haiku villager's memory of a stretch is cut at 150 words, mid-sentence, and they are not told (B4-17) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 3, Wat: wrote 153 words on day 2; the first 149 came back |
| bed asked | their own home | 1c96643af30f | 46 of 72 | 3 | A member who chooses to sleep at home sleeps outdoors when the beds are full (BC-6) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 12, Wat: chose Farmer House, slept outdoors, and was not told why |
| company asked | hunt the wild | 1c96643af30f | 18 of 500 | 3 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 7, Joan: asked to hunt the wild with Geoffrey; nothing told them what came of the company |
| held twice | a rule twice | ab6f4e59abe2 | 3 of 143 | 3 | Resending the plan at talk time adds the household's rules a second time (BC-17) | 20270102-085230_discovery-greenscar-none_sonnet56, day 1, Stane: holds twice: 'hold back some grain for seed.' (d0.talk.0) |
| private word | never heard (talk) | 2a8e87795d27 | 78 of 433 | 2 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_4_ash-heads-fable52_reed-heads-opus55, day 1, Agnes: told Isabel privately (talk, word 2 of 2): "Walter is ploughing and sowing East Field, so I am taking As..."; Isabel was never shown it |
| private word | past the third word of one reply | 1c96643af30f | 46 of 5,867 | 2 | A person's fourth private message in one reply is dropped without a word (B4-9) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 18, Thomas: told William privately (decision, word 4 of 4): "The firewood heaps on the Green (T15, T23) and the timber (T..."; William was never shown it |
| private word | never heard (evening) | 2a8e87795d27 | 31 of 433 | 2 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_4_ash-heads-fable52_reed-heads-opus55, day 1, Emma: told Geoffrey privately (evening, word 1 of 1): "Yes, I'll keep 2 units for trying tomorrow. We hoe first, th..."; Geoffrey was never shown it |
| inner names | a building's | 2a8e87795d27 | 6 of 1,238 | 2 | Raw building ids are printed to people (BC-20) | fairwater_4_ash-heads-fable52_reed-heads-opus55, day 4, Thomas: read 'holt_house': - holt_house, 3 days ago: smoke from Hayward House's roof at dawn |
| bed asked | another's house | 1c96643af30f | 5 of 72 | 2 | A guest who finds no bed sleeps outdoors and is not told why (B4-2) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 13, Roger: chose the Farmer Byre, slept outdoors, and was not told why |
| private word | cut short | 1c96643af30f | 5 of 5,867 | 2 | Spoken and private words past 600 letters are cut off without a word (B4-7) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 30, Roger: told Thomas privately: "Thomas, here is what I know of Ralph and salt. Ralph is a Sm..."; Thomas was shown part of it |
| private word | never heard (talk) | 3672813beec4 | 668 of 4,049 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | m5_opus56_s2312, day 1, Henry: told John privately (talk, word 2 of 2): "Good, dung the field. Your mother ploughs, and I hoe and sow..."; John was never shown it |
| private word | never heard (talk) | 2619844826f0 | 443 of 2,311 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 1, Avice: told Gilbert privately (talk, word 1 of 1): "Yes, I will try for a child with you today. We sleep under o..."; Gilbert was never shown it |
| private word | never heard (talk) | ff8b684f26e3 | 322 of 1,502 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | narrowdale_1_ash-haiku55_reed-opus55, day 1, Gilbert: told Avice privately (talk, word 1 of 2): "Yes, love. I'll give two units to it with you today, and we'..."; Avice was never shown it |
| inner names | a building's | 3672813beec4 | 280 of 5,791 | 1 | Raw building ids are printed to people (BC-20) | m5_opus56_s2312, day 5, Gilbert: read 'b50': - b50, 2 days ago: Sabina's camp on Hartsmoot Green: a lean-to of branches round a fire ring |
| private word | never heard (talk) | 74df03619d5a | 185 of 996 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 1, Agnes: told Walter privately (talk, word 1 of 1): "Agreed. You plough and sow East Field; I'll hoe and sow Ashb..."; Walter was never shown it |
| inner names | a building's | 008566ebe3cb | 141 of 1,908 | 1 | Raw building ids are printed to people (BC-20) | m1b_sonnet55, day 13, Hugh: read 'holt_byre': - holt_byre, 2 days ago: light through the Ashby Byre's wall by the bins: the daub has holes in it, and the th |
| memory kept | cut short | 3672813beec4 | 136 of 464 | 1 | A memory over its limit is cut off and the person is not told (B4-6) | m5_opus56_s2312, day 4, Gilbert: wrote 635 words on day 3; the first 541 came back |
| private word | past the third word of one reply | 3672813beec4 | 121 of 4,049 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | m5_opus56_s2312, day 21, Piers: told Lucy privately (decision, word 4 of 4): "Lucy, I'm at the Fen first today, then after nuts in East Wo..."; Lucy was never shown it |
| private word | never heard (talk) | d2d7a6c8f44c | 118 of 648 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 1, Cecily: told Gilbert privately (talk, word 1 of 1): "Yes, Gilbert. I'll hoe Highcairn Field and sow our plots wit..."; Gilbert was never shown it |
| inner names | a building's | 2619844826f0 | 117 of 5,398 | 1 | Raw building ids are printed to people (BC-20) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 6, Lettice: read 'Millford_mill': - Millford_mill, 2 days ago: the smell of baking bread from the Mill |
| private word | never heard (evening) | 2619844826f0 | 107 of 2,311 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 1, Adam: told Nicholas privately (evening, word 1 of 1): "I will help sow and gather dung. Shall I take 12 coin to Mil..."; Nicholas was never shown it |
| private word | never heard (talk) | 008566ebe3cb | 78 of 334 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | m1b_sonnet55, day 1, Agnes: told Robert privately (talk, word 1 of 1): "I will care for Hugh and Joan, then plough and sow barley on..."; Robert was never shown it |
| inner names | a building's | ff8b684f26e3 | 72 of 3,328 | 1 | Raw building ids are printed to people (BC-20) | narrowdale_1_ash-haiku55_reed-opus55, day 10, Rose: read 'reed_house': - reed_house, 2 days ago: rats in the store of Fisher House: the sacks gnawed through at the bottom, runs alon |
| bed asked | their own home | 2619844826f0 | 47 of 57 | 1 | A member who chooses to sleep at home sleeps outdoors when the beds are full (BC-6) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 12, Isabel: chose Fielding House, slept outdoors, and was not told why |
| private word | never heard (evening) | d2d7a6c8f44c | 41 of 648 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 1, Avice: told Gilbert privately (evening, word 1 of 1): "Yes. We tried today, and once more tonight. Let us check the..."; Gilbert was never shown it |
| private word | never heard (evening) | 74df03619d5a | 40 of 996 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 1, Agnes: told Joan privately (evening, word 1 of 1): "Yes, come beside me tomorrow. We'll hoe the rest of Ashby Co..."; Joan was never shown it |
| private word | never heard (evening) | ff8b684f26e3 | 40 of 1,502 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | narrowdale_1_ash-haiku55_reed-opus55, day 1, Geoffrey: told Joan privately (evening, word 1 of 1): "Tomorrow help Emma at the Mill first, then cut firewood at E..."; Joan was never shown it |
| others' rules | another household's breach | 3672813beec4 | 39 of 78 | 1 | Every household head is shown other households' rule breaches (BC-10) | m5_opus56_s2312, day 4, Avice: (Fell) was shown a breach by Isolda (Strand) |
| memory kept | cut short | ff8b684f26e3 | 27 of 288 | 1 | A memory over its limit is cut off and the person is not told (B4-6) | narrowdale_1_ash-haiku55_reed-opus55, day 3, Thomas: wrote 168 words on day 2; the first 147 came back |
| inner names | a building's | 74df03619d5a | 24 of 2,068 | 1 | Raw building ids are printed to people (BC-20) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 6, Adam: read 'pike_house': - pike_house, 2 days ago: a crack from Miller House in the night, and the patter of falling daub |
| inner names | a building's | d2d7a6c8f44c | 18 of 1,504 | 1 | Raw building ids are printed to people (BC-20) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 4, Ralph: read 'lowe_forge': - lowe_forge, 3 days ago: sharp fumes from the Smithy: someone is smelting |
| private word | past the third word of one reply | 2619844826f0 | 18 of 2,311 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 8, Geoffrey: told Gilbert privately (decision, word 4 of 5): "Gilbert, you slept out last night. If you need a bed, ask me..."; Gilbert was never shown it |
| held twice | a rule twice | 3672813beec4 | 18 of 472 | 1 | Resending the plan at talk time adds the household's rules a second time (BC-17) | m5_opus56_s2312, day 1, Holt: holds twice: 'when food is short, the children are fed first.' (d0.talk.0) |
| private word | never heard (evening) | 3672813beec4 | 16 of 4,049 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | m5_opus56_s2312, day 14, Henry: told Cecily privately (evening, word 1 of 1): "I keep one unit tomorrow to try with you for a child, as you..."; Cecily was never shown it |
| memory kept | cut short | 2619844826f0 | 14 of 479 | 1 | A memory over its limit is cut off and the person is not told (B4-6) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 13, Avice: wrote 155 words on day 12; the first 147 came back |
| bed asked | their own home | ff8b684f26e3 | 13 of 24 | 1 | A member who chooses to sleep at home sleeps outdoors when the beds are full (BC-6) | narrowdale_1_ash-haiku55_reed-opus55, day 21, Isolda: chose Fisher House, slept outdoors, and was not told why |
| private word | never heard (evening) | 008566ebe3cb | 12 of 334 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | m1b_sonnet55, day 1, Emma: told Geoffrey privately (evening, word 1 of 1): "I have no units left tonight, so it can't count. Tomorrow I'..."; Geoffrey was never shown it |
| company asked | hunt the wild | 3672813beec4 | 12 of 133 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | m5_opus56_s2312, day 31, Piers: asked to hunt the wild with Gilbert; nothing told them what came of the company |
| private word | never heard (talk) | 8d0a544d3409 | 8 of 23 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | 20270102-084910_discovery-withybank-goal_sonnet56, day 1, Golda: told Osric privately (talk, word 1 of 1): "Good, the strip is yours, just the one. I'll cut withies and..."; Osric was never shown it |
| gift told | work | 3672813beec4 | 7 of 418 | 1 | Someone given goods on the day they set off is never told of it (B4-8) | m5_opus56_s2312, day 12, Adam: Sabina gave Adam 1 dried meat (d11.work); Adam's messages do not say so |
| company asked | hunt the wild | ff8b684f26e3 | 7 of 148 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | narrowdale_1_ash-haiku55_reed-opus55, day 6, Wat: asked to hunt the wild with Henry; nothing told them what came of the company |
| memory kept | cut short | 74df03619d5a | 6 of 171 | 1 | A memory over its limit is cut off and the person is not told (B4-6) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 13, Avice: wrote 151 words on day 12; the first 147 came back |
| bed asked | their own home | 3672813beec4 | 6 of 7 | 1 | A member who chooses to sleep at home sleeps outdoors when the beds are full (BC-6) | m5_opus56_s2312, day 9, Hob: chose Fell House, slept outdoors, and was not told why |
| store in a monument | weir | 2619844826f0 | 5 of 1,134 | 1 | A weir has a store like a house's, with no limit, and people use it as a shed (B4-11) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 21, Stephen: put 2.6 withies into the store of the weir (d20.evening) |
| bed asked | another's house | 008566ebe3cb | 5 of 11 | 1 | A guest who finds no bed sleeps outdoors and is not told why (B4-2) | m1b_sonnet55, day 19, Hugh: chose Colle House, slept outdoors, and was not told why |
| hungry beside food | told there was not enough | 008566ebe3cb | 5 of 12 | 1 | Hungry people are not told a household rule kept the food back (BC-38) | m1b_sonnet55, day 40, Robert: missed a meal at Reeve House, which held 5.1 meals in the morning (3.9 grain, 4.0 beans); no reason given |
| company asked | hunt the wild | 2619844826f0 | 4 of 154 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 19, Avice: asked to hunt the wild with Gilbert; nothing told them what came of the company |
| gift told | work | 2619844826f0 | 4 of 113 | 1 | Someone given goods on the day they set off is never told of it (B4-8) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 27, Thomas: Wat gave Thomas 0.5 hot-smoked fish (d26.work); Thomas's messages do not say so |
| company asked | stalk | 3672813beec4 | 4 of 133 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | m5_opus56_s2312, day 30, Susanna: asked to stalk with Isolda; nothing told them what came of the company |
| private word | cut short | 3672813beec4 | 4 of 4,049 | 1 | Spoken and private words past 600 letters are cut off without a word (B4-7) | m5_opus56_s2312, day 16, Stephen: told Margery privately: "Well done, my love; Susanna is a fine girl. Please give her ..."; Margery was shown part of it |
| private word | past the third word of one reply | ff8b684f26e3 | 4 of 1,502 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | narrowdale_1_ash-haiku55_reed-opus55, day 20, Alice: told Geoffrey privately (decision, word 4 of 4): "Geoffrey, I am hot-smoking the fish from the store now, befo..."; Geoffrey was never shown it |
| death told | no event: killed by a brown bear at its kill | ff8b684f26e3 | 4 of 26 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | narrowdale_1_ash-haiku55_reed-opus55, day 32, Henry: died of killed by a brown bear at its kill at Millbridge, and no event says so |
| bed asked | another's house | 74df03619d5a | 3 of 3 | 1 | A guest who finds no bed sleeps outdoors and is not told why (B4-2) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 8, Maud: chose the Mill, slept outdoors, and was not told why |
| private word | past the third word of one reply | 74df03619d5a | 3 of 996 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 3, Thomas: told Maud privately (decision, word 4 of 4): "Cut hay on the Ham where the beasts aren't grazing, and stor..."; Maud was never shown it |
| memory kept | lost when another model took over | 1c96643af30f | 3 of 1,179 | 1 | A person whose model changes loses the memory they wrote, most often on becoming head (B4-5) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 45, Isolda: wrote 138 words on day 44; none of them came back |
| memory kept | cut short | d2d7a6c8f44c | 2 of 122 | 1 | A memory over its limit is cut off and the person is not told (B4-6) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 7, Avice: wrote 160 words on day 6; the first 150 came back |
| company asked | hunt the wild | 2a8e87795d27 | 2 of 95 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | fairwater_5_ash-heads-opus55_reed-heads-fable52, day 4, John: asked to hunt the wild with Henry; nothing told them what came of the company |
| bed asked | another's house | ff8b684f26e3 | 2 of 24 | 1 | A guest who finds no bed sleeps outdoors and is not told why (B4-2) | narrowdale_1_ash-haiku55_reed-opus55, day 22, Benet: chose the Fisher Byre, slept outdoors, and was not told why |
| store in a monument | weir | ff8b684f26e3 | 2 of 1,396 | 1 | A weir has a store like a house's, with no limit, and people use it as a shed (B4-11) | narrowdale_1_ash-haiku55_reed-opus55, day 35, Godwin: put 13.9 timber into the store of the weir (d34.work) |
| gift told | work | ff8b684f26e3 | 2 of 91 | 1 | Someone given goods on the day they set off is never told of it (B4-8) | narrowdale_1_ash-haiku55_reed-opus55, day 15, Wat: Lettice gave Wat 0.5 smoked fish (d14.work); Wat's messages do not say so |
| death told | no event: killed by a brown bear at its kill | 1c96643af30f | 2 of 89 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | narrowdale_2_ash-opus55_reed-haiku55, day 39, Hawise: died of killed by a brown bear at its kill at Upper Reach, and no event says so |
| private word | never heard (evening) | ab6f4e59abe2 | 1 of 733 | 1 | A private answer given in the morning's talk mostly never reaches the person who asked (BC-24) | 20270102-085230_discovery-greenscar-goal_sonnet56, day 11, Edric: told Maud privately (evening, word 1 of 1): "I didn't see who cut the green beans; let's ask, not accuse...."; Maud was never shown it |
| bed asked | their own home | d2d7a6c8f44c | 1 of 2 | 1 | A member who chooses to sleep at home sleeps outdoors when the beds are full (BC-6) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 10, Sabina: chose Hayward House, slept outdoors, and was not told why |
| company asked | hunt the wild | d2d7a6c8f44c | 1 of 57 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 9, Avice: asked to hunt the wild with Gilbert; nothing told them what came of the company |
| private word | past the third word of one reply | d2d7a6c8f44c | 1 of 648 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 6, Sabina: told Maud privately (talk, word 4 of 4): "Thank you, Maud. Bring the milk to the cellar as usual, and ..."; Maud was never shown it |
| memory kept | lost when another model took over | d2d7a6c8f44c | 1 of 122 | 1 | A person whose model changes loses the memory they wrote, most often on becoming head (B4-5) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 13, Edith: wrote 131 words on day 12; none of them came back |
| gift told | work | d2d7a6c8f44c | 1 of 12 | 1 | Someone given goods on the day they set off is never told of it (B4-8) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 3, Ralph: Edith gave Ralph 5 copper ore (d2.work); Ralph's messages do not say so |
| death told | no event: childbirth | d2d7a6c8f44c | 1 of 3 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | fairwater_3_ash-heads-opus55_reed-heads-opus55, day 5, Emma: died of childbirth at Millford, and no event says so |
| bed asked | another's house | 2619844826f0 | 1 of 57 | 1 | A guest who finds no bed sleeps outdoors and is not told why (B4-2) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 24, Ralph: chose Fisher House, slept outdoors, and was not told why |
| memory kept | lost when another model took over | 2619844826f0 | 1 of 479 | 1 | A person whose model changes loses the memory they wrote, most often on becoming head (B4-5) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 29, Cecily: wrote 128 words on day 28; none of them came back |
| death told | no event: childbirth | 2619844826f0 | 1 of 7 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 5, Emma: died of childbirth at Millford, and no event says so |
| death told | no event: born too weak | 2619844826f0 | 1 of 7 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | fairwater_3b_ash-heads-opus55_reed-heads-opus55, day 15, Mariot: died of born too weak at Reedholme, and no event says so |
| company asked | stalk | 74df03619d5a | 1 of 67 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 17, Gilbert: asked to stalk with Ralph; nothing told them what came of the company |
| held twice | a rule twice | 74df03619d5a | 1 of 212 | 1 | Resending the plan at talk time adds the household's rules a second time (BC-17) | fairwater_3c_ash-heads-opus55_reed-heads-opus55, day 1, Maud: holds twice: 'keep 20 hay in the hayward byre for the beasts.' (d0.evening) |
| private word | past the third word of one reply | 2a8e87795d27 | 1 of 433 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | fairwater_4_ash-heads-fable52_reed-heads-opus55, day 4, Ralph: told Hugh privately (talk, word 4 of 4): "Copper is scarce at my forge, Hugh, and I have none to spare..."; Hugh was never shown it |
| held twice | a rule twice | 2a8e87795d27 | 1 of 143 | 1 | Resending the plan at talk time adds the household's rules a second time (BC-17) | fairwater_5_ash-heads-opus55_reed-heads-fable52, day 2, Lettice: holds twice: 'keep hay in cowherd house for the beasts through winter.' (d1.evening) |
| company asked | hunt the wild | 008566ebe3cb | 1 of 30 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | m1b_sonnet55, day 45, Ralf: asked to hunt the wild with Geoffrey; nothing told them what came of the company |
| private word | past the third word of one reply | 008566ebe3cb | 1 of 334 | 1 | A person's fourth private message in one reply is dropped without a word (B4-9) | m1b_sonnet55, day 19, Roger: told Robert privately (decision, word 4 of 5): "Come to The Ford today. Colle House has grain and beans to f..."; Robert was never shown it |
| gift told | work | 008566ebe3cb | 1 of 49 | 1 | Someone given goods on the day they set off is never told of it (B4-8) | m1b_sonnet55, day 59, Geoffrey: Ralf gave Geoffrey 3.1 hazel nuts (d58.work); Geoffrey's messages do not say so |
| bed asked | another's house | 3672813beec4 | 1 of 7 | 1 | A guest who finds no bed sleeps outdoors and is not told why (B4-2) | m5_opus56_s2312, day 52, Ralph: chose Meade House, slept outdoors, and was not told why |
| death told | no event: starvation | 3672813beec4 | 1 of 26 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | m5_opus56_s2312, day 23, Nicholas: died of starvation at road:Holtmouth-Westmere, and no event says so |
| company asked | stalk | 1c96643af30f | 1 of 500 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 18, Simon: asked to stalk with Roger; nothing told them what came of the company |
| death told | no event: born too weak | 1c96643af30f | 1 of 89 | 1 | Deaths by beasts, poison, childbirth and the road make no death event (BC-12) | narrowdale_10_ash-heads-opus55_reed-heads-fable52, day 27, Basilia: died of born too weak at Upper Reach, and no event says so |
| company asked | stalk | ff8b684f26e3 | 1 of 148 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | narrowdale_1_ash-haiku55_reed-opus55, day 18, John: asked to stalk with Henry; nothing told them what came of the company |
| held twice | a rule twice | ff8b684f26e3 | 1 of 271 | 1 | Resending the plan at talk time adds the household's rules a second time (BC-17) | narrowdale_1_ash-haiku55_reed-opus55, day 44, Fisher: holds twice: 'when food is short, lucy eats first, then rose, then godwin, and nicholas last.' (d43.talk.0) |
| company asked | hunting drive | 1c96643af30f | 1 of 500 | 1 | Hunting parties never form: companions on a hunt are silently dropped (BC-9) | narrowdale_2_ash-opus55_reed-haiku55, day 8, Alice: asked to hunting drive with Geoffrey; nothing told them what came of the company |
| company asked | try | 1c96643af30f | 1 of 500 | 1 | An act planned after the day's units are used up is dropped without a word (B4-1) | narrowdale_2_ash-opus55_reed-haiku55, day 15, Thomas: asked to try with Sabina; nothing told them what came of the company |
| load | over the limit | 1c96643af30f | 1 of 75 | 1 | The weight limit is checked when the journey is chosen, not at departure (BC-23) | narrowdale_3_ash-haiku55_reed-haiku55, day 25, Rose: set off with 11.3 of the 10 they can carry (2.8 cord, 1.6 greens, 1.0 crude tool; d24.night) |
| held twice | a rule twice | 1c96643af30f | 1 of 844 | 1 | Resending the plan at talk time adds the household's rules a second time (BC-17) | narrowdale_3_ash-haiku55_reed-haiku55, day 5, Hayward: holds twice: 'keep the cellar shut and the door barred at nightfall, and stop the rat gaps in hayward ho' (d4.evening) |

## Rules that found nothing

A rule that looked at few cases, or none, says little.

| Rule | Cases looked at |
|---|---|
| birth | 126 |
| trade | 127 |
| cause of death | 164 |
| age | 420 |
| no goods in hand | 457 |
| building | 854 |
| herds | 2,631 |
| fire | 7,010 |
| company told | 7,596 |
| store told | 7,712 |
| hunger told | 9,790 |
| carried told | 9,790 |
| hunger count | 10,901 |
| goods | 88,039 |
| one place | 145,923 |
| dead | 182,869 |

**Not feeding this page** (on trial, their hits not all read by hand): head, milk, debt told.

## How each rule has done

Kinds of break judged so far. A rule mostly false is mended or turned off.

| Rule | Bug | As designed | False alarm | Not known |
|---|---|---|---|---|
| bed asked | 2 |  |  |  |
| company asked | 7 |  | 1 | 2 |
| dead | 2 |  |  |  |
| death told | 1 |  |  |  |
| gift told | 1 |  |  | 1 |
| held twice | 2 |  |  |  |
| hungry beside food | 2 |  |  | 1 |
| inner names | 1 |  |  |  |
| load | 1 |  |  |  |
| memory kept | 4 |  |  |  |
| others' rules | 1 |  |  |  |
| private word | 6 |  |  | 1 |
| store in a monument | 1 |  |  |  |
