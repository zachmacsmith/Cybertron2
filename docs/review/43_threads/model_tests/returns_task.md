Someone designing a simulated society notes ideas for later. Often an idea comes back weeks later, from other work, in different words.
notes.txt holds the old notes (N..), each with its date. The other file holds newer pieces of work (T..), with dates.
For each T, decide whether it takes up, builds on, or clashes with any OLDER note (the note's date must be before the T's date).
Rules:
- Say so only if the T is about that same idea, so that the person would want to be told "this may be your idea from that date". Sharing a topic (both about fishing) is NOT enough.
- Most Ts match nothing. At most 2 notes for one T.
- Wording may have changed completely; judge by what is meant.
- relation: same | builds | clashes. confidence: high | medium | low.
Write one JSON object a line, only for matches, to the output file named in your instructions:
{"t":"T001","n":"N01","relation":"same","confidence":"high","why":"<15 words or fewer>","note_words":"<exact words from the note>","new_words":"<exact words from the T>"}
Read only the files named. Judge by reading, not with a script or keyword search.
