# Handoff: "Unnamed" (FF8-inspired original fangame)
Everything here is working material. `battle/` is the game (plain files, no build step), `source/` makes the models, worlds, sounds and voices.

## Where it stands
- Live on Websim: version 16. Everything new goes to **draft 17** (parent 16). Publish or merge to `main` only when the owner asks. GitHub branch for the work in progress: `claude/draft-17-wip`.
- Names in code: `hero` = Owen, `dax` = Max, `sable` = Zaria (model kind `mage`).

## How to work
- Worlds: `mkdir -p OUT; cd source; python3 AREA.py OUT` (Blender `bpy`), then `python3 tests/inst.py OUT AREA` gzips and copies into `battle/world/`. `PROPS=list.json` writes only the list of things that wobble when bumped; those lists make `battle/shake.js`.
- Characters: `WHO=x AO=1 ONLY=Idle python3 source/build.py`; monsters: `WHO=horse python3 -B source/monsters.py OUT`; compress with `source/pack_models.py`.
- Voices: `node tests/vm.mjs` lists missing lines, `source/voices.py` records them with Kokoro (cast at the top).
- Run `python3 source/offline.py` LAST after any change in `battle/` (it writes the offline file list).
- No `//` comments in the middle of a line in `battle/*.js`; the lines are long.
- Tests: Playwright scripts in `tests/` (`run.sh`), against a static server on port 8731 in `battle/`.
- Uploading needs the owner's Relay key, which is NOT in this repository. Ask the owner.

## Done for draft 17
Chase, geyser kick, victory poses, ghosts, finishers, bush lever, mountain door both ways, walk-and-talk, moving bowl fire, inn "The Second Kettle", old house door scene, key scene, giant scorpion death sting + poison + Purify, things that react when bumped, 3D pool flowers, leaded castle windows, shared XP of knocked-out members, Second Wind removed, higher camera in Sunwell.
- World menu fills the screen (`bag()` in world.js, end of style.css). Healing magic: `cures()`, `mend()`. All three save files fit on the page.
- Shops: `store()` in world.js, drawn icons in `icons.js`. Smithy (`source/smithy.py`), fruit stall with two Sunpetals ever (`F.petals`).
- Horse: `horse.js`, `hire()` in world.js, state `F.horse`, `F.riding`. Music `ride`, sounds `neigh`, `hoof`.
- Antlion: arena `source/pit.py`, model `antlion()` in monsters.py. On the map `mire()`/`swallow()` in castle.js; the fight is the block "the antlion's pit" in game.js (`p.dep` 0 edge to 1 bottom, `climb`, `chomp`, `sandThrow`, `sandSlide`). Won = `F.ant`. The stinger comes from the wild fight `scorpion`.

## Still to do
- The blue room behind the door under the mountain (the owner said: later).
- Ideas not asked for yet: none.

## Draft 17, last additions
- Mega antlion (size 4.3, 820 HP), pit rebuilt 1.6 times larger (`source/pit.py`). New moves in `game.js`: `snapAt`, `boulders`, `frenzy` (below half HP), `stream` (sand running all the time).
- Options: "Tap to move" (`fb-tap`, off by default). Path finding is `plot`/`tapAt` in `world.js`; always runs. Right click menu is blocked on the page.
- Giant catching you: `cutOff` in `flight.js`, used by `pounce` and `caught`.
- Ghost knight B in the giant fight stands beside the giant.
- tests/: tp (tap to move), gc (catch scene), kb (knights), pos (distance of foes to walls), op (options).
