# Unnamed

A browser RPG in the style of late 90s Final Fantasy games. Original story, characters, models, music and sounds.

Play it: https://bestrpg.on.websim.com

## Run it on your computer

The game is plain HTML and JavaScript. It has to be served, opening the file directly does not work.

```bash
cd battle && python3 -m http.server 8000
```

Then open http://localhost:8000. Cloud saves only work on Websim. Saves on this device work everywhere.

## What is where

| Folder | What it holds |
| --- | --- |
| `battle/` | The finished game. This is exactly what is uploaded to Websim |
| `source/` | Python scripts that build the worlds, characters, animations, monsters, music, sounds and voices |
| `raw/` | Worlds and models before they are packed for the web |
| `*.blend`, `*.glb` | The characters, to open in Blender |
| `viewer/` | A small page to look at the character animations |
| `exports/` | Music as mp3 |

## The main files in `battle/`

- `game.js`: fights, skills, enemies, cameras and sound
- `world.js`: walking around, talking, menus, shops and quests
- `castle.js`: the castle, the mountain trail, the dungeon and the desert
- `lines.js`: everything anybody says
- `goods.js`: weapons, armor, items, skills and levels
- `server.js`: cloud saves, runs on Websim only

## Building

The scripts need Python 3 with `bpy` (Blender as a module), `numpy`, `scipy` and `Pillow`. Voices use Kokoro.

```bash
python3 -B source/peak.py raw/world
```

Put `SPP=4` in front for a quick, rough version. Then pack the result with gzip into `battle/world/`. Run `python3 source/offline.py` last, after any change in `battle/`: it updates the list of files the game keeps for playing offline.
