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

## Still to do (owner's requests)
1. Smithy in Sunwell: `source/smithy.py` is baked, the NPC look is casual palette 5, portrait `blacksmith.webp`. Needs: registration as an area (copy how `lodge` is done in area.js, world.js, castle.js, goods.js), door `into(4,'smith',…)`, smoke from `A.info.smoke`, voice, lines. Sells armor, weapons, gloves, scroll, supplies.
2. The stall man sells only fruit, plus Sunpetals: 1000 gold each, two in the whole game. No Sunpetals anywhere else in Sunwell.
3. New shop screen with an icon on every item, for all shops.
4. World menu: much bigger, much less clutter. Healing spells usable from it.
5. Horse (`source/monsters.py` horse): 400 gold to ride, black for a second, then you are riding just outside Sunwell. Faster on the map, own music, no enemy attacks. Get off and enter a place: the horse is back in town.
6. More dialogue for everybody in Sunwell, changing with the story.
7. Antlion pit on the map: sink, spam the walking keys to get out, else boss fight (sinking party, Run lifts you, big unblockable bite at the bottom, stuck 2 turns, half a chance to get out when a friend hits it). The stinger then comes from the giant scorpion.
8. Small things: gate flags were black, key too big in the hand, camera when leaving a house.
9. Test everything above, then record the missing voices.
