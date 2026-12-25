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

## Draft 18 (parent 17)
- Chase order (`F.chase.n`): 0 gallery, 1 cellar, 2 maze (`battle/laby.js`, `source/laby.py`), 3 roof (lane 2 of `flight.js`), then the hay jump (`flight.leap`) ends it. Lane 3 and `crash()` (front door) are not reached any more.
- The boss scene is mirrored: the giant comes from the east, the party leaves through the great doors in the west (`gal2`, back stairs to the front hall).
- Maze: 14 forks marked with red flags, dead ends start fight `mazeK` (2 knights, no running), giant close behind at the exit = back attack.
- `F.chase.gh`: ghosts of knights whose armor came off. They follow in every course and join giant fights (2 at most), never outside.
- Roof: one catch = fight there (arena `way4`). Falling costs HP and lead. A jump within 2.4 m of a hole always clears it.
- After the hay (`castle.js wake`): `F.hay`, hidden ten minutes in `F.away`; `reunite()` at the king's door, `F.gone` when late.
- Giant: 1100 HP, `scythe` (low sweep, about 60 each, timed press ducks), a perfect parry of its other hits = `reel` (thrown back, one turn lost).
- No voices during fights. Phone buttons Jump and Slide have icons.
- Offline copy: Websim rewrites index.html, so its hash is not checked any more (before, the copy never finished: "Getting ready" for ever).

## Draft 19 (parent 18; 18 was published)
- `F.slept` (castle.js `tired`): slept at an inn before meeting the king. Then `quiet()` replaces the stairs scene, `MORE` adds four patrols, no clock, `under()` replaces the rescue, no scroll, no sword.
- `lives()` / `danger()`: fled from the giant and it still stands. Outside the castle the king has ten walking minutes (`F.away`), back inside resets it. The giant waits behind the great doors (`DEN`); beating it sets `F.slain`, and the king gives his sword.
- `dawn()`: every bed must call it. `F.kday` = the king moves to the castle entrance. `battle/royal.js`: `F.esc` 1 walking along, 2 living in the village. 3000 gold.
- Quest: nothing about the desert key before the lever is pulled (`F.sdoor`). `been()` = the party knows Sunwell already.
- The king is solid (world.js `walk`), except while he walks with them.
- Fernwick (home village) stands on the world map (`battle/hamlet.js`, west of the forest road). Walk in: town west street. Out: town x < -30.6 near z 16.
