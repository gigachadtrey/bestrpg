# Handoff: "Unnamed" (FF8-inspired original fangame)
Everything here is working material. `battle/` is the game (plain files; only `old.js` for old computers is built, see draft 20), `source/` makes the models, worlds, sounds and voices.

## Where it stands
- Live on Websim: version 19. Everything new goes to **draft 20** (parent 19). Publish or merge to `main` only when the owner asks. GitHub branch for the work in progress: `claude/draft-20-wip`.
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
- Chase order (`F.chase.n`): 0 gallery, 1 cellar, 2 maze (`source/laby.py`), 3 roof (lane 2 of `flight.js`), then the hay jump (`flight.leap`) ends it. Lane 3 and `crash()` (front door) are not reached any more.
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

## Draft 20 (parent 19, rev 01a2af80-a90c-7651-9edd-d1a757f1fc53, site nKh0qUrObsNIb94qM). PUBLISHED 2026-12-26
- Preview https://websim.com/p/a8m33siz63ella1553o6/20
- Home village is off the world map again (`hamlet.js` deleted). It is reached from the crystal dungeon: `F.home`. The king is escorted to Sunwell (`royal.js`).
- `cave` = crystal dungeon (`source/cave.py`, `battle/cavern.js`): goblin bands `F.gk`, golem (`battle/golem.js`: spikes, shards, unparryable fist, 10 s of lasers), `F.golem`, `F.prism` = who learned Prism (magic hits do 25% for 3 turns), floating crystal -> shrine on `trail` -> village.
- Graphics levels in `battle/quality.js` (0..3, Auto/High/Low/Lowest in Options, `?gfx=low`), `pace_` in game.js lowers them when it lags.
- Old computers: index.html picks `old.js` (three r162, WebGL 1, ES2017) when WebGL 2, import maps or newer JavaScript are missing, and `oldcss.js` when `:has`/`translate` are. `?forcegl=1` = no WebGL 2, `?old=1` = old build. After ANY change to battle/*.js: `MODULES=<node_modules with esbuild, three@0.162.0, fflate> node source/old/build.mjs`, THEN `source/offline.py`, then upload.
- Tested in real Firefox 78 (`tests/firefox78/drive.py`), with and without WebGL 2. Never on a real 2009 iMac.
- Cloud saves load ahead (`ahead()` in cloud.js: title screen, opening the menu), Refresh button in `cloudNote`.
- Maze (chase n=2, area `laby`) is now a high-speed run in battle/flight.js (`run.n===4`, `MAZE` = what lies in the way, `grow(id)` adds the chosen piece, `fork()`, `trap()`). battle/laby.js is gone. The pieces and forks (`EDGES`: way, l, r, ok) come from source/laby.py. Red flag = right way, blue = wrong. Dead ends (since draft 22): the giant alone (`giantR`, `cornered` in castle.js), no running; win ends the chase, lose is game over. Piece 5 is a loop back to the same fork.
- Enemy MP is never shown (target menu had it). Siphon is a guess.
- Finishers: `doom()` slows the attack clip of whoever did it (`held`), `rest()` does nothing while somebody is `slain`, `letGo_()` ends that.
- Glacier Lances: three lances orbit over Zaria and launch 0.3 s apart, three rings at once.
- Hollow giant: own clips `LowSweep` (fight, blade in the middle on frame 34) and `RunSweep` (while running, frame 28), source/castle_moves.py.
- Chase rooms (`way1`..`way4`): `HALL` / `HALLT` camera list, another view after every move, close shots allowed there. `ways_()`.
- Voices play in fights only for real dialogue (`world.chatting`), random shouts stay off.
- Fixed: Geyser Kick and Thunderstorm froze the fight against enemies without a weapon (`topOf`), and two undefined names in Geyser Kick. `oops()` in act(): a broken move no longer stops a fight. Lint for undefined names: eslint `no-undef`.
- tests/moves.js (every move, MV="who:Move"), tests/maze.js and maze2.js (automatic runner).
- Title screen: Options is a page of its own (`PAGE()` in game.js, drawn by battle/settings.js): quality, resolution (`fb-res`), retro look, frame rate (`#fps`), full screen, volumes (`fb-vol-mus|vox|snd`), tap to move, wait mode. The pause panel keeps its short list.
- No "Play offline" button. On the game's own page the download runs by itself; after it is complete, the first change of place shows `savedBox` once (`fb-offtold`, `entered` / `saved_` in game.js). Tests: tests/options.js, offpop.js, offt.js.
- Sign-in window has "Copy code". The "sideways" hint goes after 5 s (`#title.told`).
- Door knocks: source/knock.py cuts them from raw/knock/door-s0015.mp3 (BigSoundBank #0015, Joseph Sardin, CC0): doorknock, rattle, bang. `hits_` in world.js jolts the door on each hit. `knock` is still the plain wooden bump.
- A draft can be opened on the full-screen address with ?app=1&v=N, in a private window (otherwise the live copy on the device is shown).

## Draft 21 (parent 20, rev 01a2afb1-1705-7faf-801f-b809bcaebd61, site Ppv3h020T2U4B14do). PUBLISHED 2026-12-26
- "Delete game files" (I don't want to play offline) on the title screen's Options page and in the in-game options (`o-off`), only on the game's own page. `wipe()` / `want()` in offline.js, `filesBox` in settings.js, flag `fb-nooff`. sw.js keeps nothing once its cache is gone. Saves stay. Test: tests/delfiles.js.

## Draft 22 (parent 21, rev 01a2afc0-76d5-725e-a13c-c2750c253a14, site djF61PWyyt3WfYELs)
- Giant fights: `lift()` in game.js raises and pulls back the camera in the big rooms (`ways_()`) until every ring, and the chest of a giant close by, is inside the picture. `tests/rings.js` measures it (MV=who:Move,.. or DEF=n; off = rings off screen). Low hall views raised.
- Maze dead ends: the giant alone (`giantR`, `cornered()` in castle.js), no Run command. Win = it is beaten and the chase ends; lose = game over. The old two-knight trap (`mazeK`, `chase.dk`) is no longer used. `tests/deadend.js`.
- Max's arms: `natural()` in animate.py gives shoulder and wrist limits to clips with `lim=1` (`LIMB` in dax_moves.py). New clip `Haymaker` = his attack finisher (finish.js Attack_dax). `source/clips.py` rebuilds single clips: `WHO=dax ONLY=Haymaker python3 source/clips.py`, then `python3 source/pack_models.py dax`. `tests/finisher.js`, `tests/clips.js` photograph them.
- King's room: `KINGS` in `steady()` (world.js) brings the camera inside once he is 2 m past the door, and any talk in the castle never leaves it behind a doorway; `sideView()` in castle.js films his talk from the side. `tests/kingroom.js` (P=x,z,yaw;.. TALK=1).
- Zaria's stalking (spy.js rewritten): never on walkable ground, 10 m or more away, 60% behind/beside the player and 40% at the edge of the picture; she slides round her cover as they move (`look()`: head visible, shoulder covered). `tests/stalker.js` (on = frames on the path, min = nearest distance, bare = frames without cover).
- Quest after the king: lever -> noise -> mountain -> end of the hall -> locked door -> ask around the desert village -> elder. `start()` in world.js repairs saves with `sdoor` but no pulled lever; `tell()` resets those flags. `tests/quest.js`.
- King's door: `kswing()` in castle.js moves the hinge forward as it opens, so the leaf clears the frame. `tests/kingdoor.js`.

## Added in version 22
- `battle/wear.js`: armor drawn on the characters (`a.wear(index)`, one look per ARMOR index). Items with `old:1` in `goods.js` still work in saves but are not sold.
- `battle/portal.js`: small previews of the rooms behind town doors, both ways. `nextroom.js` does the same for the chase.
- `battle/castle.js`: antlion pit on the world map (`gather, struggle, antUp, caught, carry, jump_, leap_`), forge close-up, king's room scene, warning before the calm walk, rematch (`FIGHTS.giantF`), walk home (`homeward`).
- `battle/flight.js`: pause, slipping past the giant, friends dodging, maze hints (right 75% of the time), calm mode.
- `source/deaths.py`: defeat sounds `d_<enemy>.mp3`. `source/smithy.py`: the forge.
- An actor on the world map is pulled to the ground every frame unless `a.lift` is set.
- After any change in `battle/`: bundle `old.js`, lint, then `source/offline.py` last.
- Tests: `ca3.js` calm walk and rematch, `it.js` items, `hn.js` hornets, `pc.js` chase pause, `sh2.js` shop and talks, `pi.js` map pit, `an.js`/`ank.js` antlion fight, `fo.js` forge, `ar.js` armor.

## Added in version 23
- `battle/index.html` opens the real drawing context (WebGL 2, then 1, each with simpler and simpler settings, four rounds) and passes it to three as `window.GLX`. No throwaway test contexts. Old chips (`weak`) always get `old.js`. A crash or lost context before the title reloads once or twice in a simpler mode (`sessionStorage fb-glold`). If all fails, the details are shown on screen. Tests: `tests/webgl.js` (P=0..2), `?badgl=1|2`, `?forcegl=1`.

## Added in version 24
- Old chips (`OLD_PC===2`: WebGL 1, a chip name in `weak`, or macOS 10.13 and older) misread the bone texture, bodies came out stretched. `window.SKIN_CPU` makes `old.js` pose the characters on the processor (`cpuSkin` in `source/old/build.mjs`). `?skin=0|1` compares.

## Added in version 25
- Tap to move (world.js `tapAt`, `goTo`, `arrive`): a tap that is not on floor goes to the closest free floor. `nearFloor()` handles sky and ceiling. From a room in the house, a tap at the bottom edge or the `#hall` button goes out (`leaveRoom`). A tap on a thing or person walks there and uses it (`pend`, blue ring). White arrows along the way: `trailTo`, `trailStep`.
- Volume rows for music, voices, effects in the pause box and the in-game options (`VOLS`, `volRow` in game.js). Music base .36, voices 1.9 through a limiter, music drops to .30 while somebody speaks.
- `sitDown('chair'|'desk')`: the green armchair (ask Mom if she is in it) and the chair in his room.
- Tests: `tm.js` taps, `st.js` sitting and volumes.
