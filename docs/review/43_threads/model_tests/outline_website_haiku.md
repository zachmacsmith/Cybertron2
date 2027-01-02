# Outline: the website (entries 1–165, 4 Nov to 27 Dec)

## Phases

**1. Run browser and day playing** (4–8 Nov; entries 1–7)
The site began as a browser for local and published runs, with the home page, runs page and restyled viewer built on 8 Nov. Reason not recorded [1, 3]. Playing the day went on into the next day, was lost in the restyle, and was restored [2, 5]. The day's messages were added to the viewer and held to the day's clock [6, 7].

**2. Viewer files, runs page and map speed** (10–13 Nov; entries 8–15)
Each run's viewer files were published beside its journal, so the site works with no server, and the runs page sorted newest first [8, 10]. A hunt brief on wariness, parties and caching went to another session, with far caching left to later forays [11, 12]. The map and playing day were made to hold their redraws during drags and to stop when leaving a place, because they were redrawing the whole world unseen [14, 15].

**3. Home page, showcase and explorer speed** (17–19 Nov; entries 16–22)
Publishing rebuilt only runs without viewer files unless asked to rebuild [16]. The home page gained featured peoples and maps as smaller WebP images [17, 18]. The showcase began playing after six days, and the explorer was drawn on the renderer's own thread so the page answered while a world laid out [19, 20]. The runs page counts days played [21, 22].

**4. Publishing pipeline** (23 Nov to 3 Dec; entries 23–26, 29–30)
A run published again is rebuilt, and each run is uploaded as soon as it is built, several at a time [23, 24, 25]. Journals are kept once rather than copied on each dataset revision, because the copies had filled the disk [26]. A lean mode deletes each downloaded run after building, since shared-cache deletes had broken runs [29]. Each upload has a five-minute limit so one hung upload cannot hold up the rest [30].

**5. Person card** (3 Dec; entries 27–28)
A person card in the explorer shows who someone is, their day, and their own words [27]. It was moved clear of the messages panel [28].

**6. Essay link, generated-world cells and cheaper deploys** (4–8 Dec; entries 31–36)
The method notes link to the essay on the author's site [31, 32, 33]. Generated worlds draw their places on their own cells, with the land between parcels and the rivers [34]. Netlify builds only when the site or its config changes, because every engine push had been deploying the site [35, 36].

**7. Storage in three layers** (22–24 Dec; entries 37–48)
A finished run's viewer files are built and uploaded with it, which made builds twelve times faster [37]. Storage was proposed in three layers and then decided [38, 40, 45]. Older runs' checkpoints are stored in pieces, once each, with their code and analysis tables [42]. Whether to republish older checkpoints was asked and left open [44, 46]. A bug that counted food from nets as the wrong activity was fixed [43]. Conversion keeps git history, and the behaviour check plays the merge base's engine [47, 48].

**8. Experiments and run names** (24 Dec; entries 49–57, 63–71)
The engine now names each run from its start, and runs are grouped by an experiments table that is checked and published [52, 53, 65]. Naming fixes followed: a resumed run is not a branch, and titles name only the heads that differ [54, 55]. Society Eval v0.1 became one experiment made of the headline runs of three worlds [57]. Runs stay in one flat list on the Hub, and the experiments list moved off the compare page [63, 64, 68].

**9. Model comparisons** (24 Dec; entries 58–62)
Model comparisons are built in three layers: world setups, named sets, and population ceilings published with each setup [58, 59, 60, 61, 66]. A compare page was built from the published chart files [62]. Its merge to main was left for the owner to decide [61].

**10. Four lenses and the Society Eval mock** (25 Dec; entries 72–100)
The compare page had too many options at once, so the owner asked for a redesign around questions [72, 73, 74]. The site became four lenses over the same runs: experiments, models, worlds and runs [75, 76, 77]. A clickable mock was built as a private claude.ai artifact rather than in the repository, and the owner's changes to home page, charts and colours followed [78, 79, 80, 81, 82, 84, 86, 87]. Five reviewers checked every chart against its purpose, and experiment pages now ask the question before the answer [92, 93, 94]. Essays became a list of posts [101].

**11. Worlds page and run explorer** (25–26 Dec; entries 102–112)
Worlds get a map with three numbers in place of landscape pictures [102, 103]. Exploring one run needs a join: a death's cause often sits in the journal's changes, not in the event's own line [105, 106, 107]. The run page has three views, Charts, Transcript and Map, and the map no longer changes the day on a sideways scroll [108, 109]. Opening any run in the mock waits on the real-site build, and the owner chose to leave it until later [111, 112].

**12. Run page controls, comparisons and later features** (26–27 Dec; entries 113–165)
Each run page choice got one control, and up to six people or places can be compared at once [113, 116]. Person-days, share of the ceiling and the ratio to Haiku moved to comparison pages, not the single run viewer [126, 127]. Daily senses, holdings, a profile view and offers were built in the mock, most after the owner's yes [135, 136, 139, 140, 141]. A model page was built, reduced to one chart and two choices [152, 153, 157]. Later website items were logged as open [158, 159, 160, 161, 162].

## Where it stands

The real-site build is paused on its branch, and the claude.ai mock is the working surface [111, 115]. The model page is built in the mock [156, 157]. The compare page's merge to main still waits on the owner [61]. Five website items are open and await the owner's word [158, 159, 160, 161, 162].

## Ideas set aside for later

- Better views of each world, comparing runs on the site, a wiki tab, and a better models tab and model pages [158, 159, 160, 161].
- Experiments and new chart types reaching the site from the Hub [162].
- Carrying over the old site's run explorer, run pictures, and search and filters [96, 97].
- Republishing older runs' checkpoints in pieces [46].
- Land-holder knowledge and what a person may be told of claims, treated as culture rather than a mechanic [144, 145, 146].

## Things that seem made or run but not stored

- The mock's source and build scripts exist only in a temporary session folder, not the repository [115].
- The mock itself lives in a private claude.ai artifact [78, 79].
- The world pictures use a derived landscape that is to be redrawn from the generated land [98].
- The holdings check matched the day files, but the record does not say where its output is kept [137].
- Engine deaths do not name their cause, so the cause is only in the journal's changes [106, 107].

## Questions for the owner

1. Why did the site start in early November, and what was its first goal? Reason not recorded [1, 3].
2. Why is the mock kept in a claude.ai artifact and its source left out of the repository? Reason not recorded [78, 115].
3. Why were the old site's run explorer, run pictures and search left out of the mock? Reason not recorded [96, 97].
4. Why was far caching left to later forays rather than built now? Reason not recorded [12].
