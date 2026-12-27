# The engine's versions

One file a version that published runs were played on. A benchmark 0.x holds only engines 0.x.y (DE-6). These are the public numbers. The log kept on the
benchmark's branch used others for the same engines: `old_names` gives them.

## A version's file

| Field | |
|---|---|
| `commit`, `date` | the engine's code; tagged `engine-<version>` when the file lands on `main` |
| `worlds` | the benchmark's worlds played on it |
| `headline`, `summary`, `compare` | the changelog's opening, in a reader's words, and what to be careful of when comparing worlds |
| `files` | a hash of each engine file, as a run records them: a run is on the version whose files it recorded |
| `also` | other forms of a file that count as this version, each with why, and a `note` for readers |
| `no_effect` | what differs in the code but in no run, with why |
| `lists_world` | the world the wiki's lists are read in |

`changes/<version>.yaml` holds its changes, in the fields of a change entry (`proposals/bug_register.md` §2), until the records have that kind. One field is added:
**`touches`**, the tables and functions the change altered. It is what lets a script find a change nobody wrote down.

## A new version

1. `python3 tools/engine_versions.py release 0.1.2 --commit <sha>` writes its file and lists every value that changed with no change naming it.
2. Fill in `worlds`, `headline`, `summary`; name what is left. `check` passes when each changed value is named. Changed functions are listed too, but do not fail it.
3. `python3 tools/wiki.py lists 0.1.2` and `start 0.1.2`: its lists, its pages carried over, and `to_check.yaml`, the sections to read again.
4. When it lands on `main`, `.github/workflows/engine-release.yml` checks it and makes the tag.

A release does not wait for its pages. A section still in `to_check.yaml` is sent to the site as not checked.

## What the comparison cannot see

A number that is neither in a table nor in a function's own code (a world's file, or a language model's behaviour), and what a changed function now does: it
says that the function changed, and a person or an agent reads it.
