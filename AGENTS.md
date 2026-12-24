# Rules for whoever builds here

**Order of work:** README.md, HOW_WE_BUILD.md, the page of the thing under `orders/`, JUDGING.md. Run `python look.py chair` and `python check.py chair` first. Then: measure, split into parts, joints, rounded edges, wear, look at it large in three lights, mend the worst fault first, look again. Do not stop at the first version that runs.

**One thing, one pull request.** It holds only:
- `NAME.py` in the shape of `stool.py`: KNOBS, WIDEST, TRY, STUFF, `form(**knobs) -> (parts, joints)`
- `pictures/NAME_day.jpg`, `_evening.jpg`, `_night.jpg`, `_close.jpg` and one for each setting in TRY, 1920 wide, each under 1 MB
- `notes/NAME.md`: sources and licences; what is measured and what is "ours"; what you tried that failed; the three worst faults you still see; how long it took; the output of check.py

**Do not**
- merge, push to `main`, or change another thing's files
- change `base.py`, `work.py`, `look.py`, `check.py`, `chair.py`, `stool.py`, the rules or the workflow. If one of them stands in your way, say in the pull request which line and why, and put your own version of that function into your own file
- add a package. If you believe you need one, ask in the pull request first and give its licence
- use the network, read or write outside this folder, or start other programs from the code
- add keys, secrets, or a workflow that needs them
- copy anybody's 3D model, texture, photograph or code
- switch off or loosen a check to get through it
- paint light, shadow or shine into the thing

**Always**
- every measure has a source with its address and the day you read it, or the word "ours". Never invent a source. If two disagree, write down both
- the same knobs and the same seed give exactly the same thing
- if something is unclear, take the most sensible reading, write it into the notes, and go on
