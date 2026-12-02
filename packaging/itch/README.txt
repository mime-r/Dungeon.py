Dungeon.py - a turn-based terminal roguelike
=============================================

HOW TO PLAY
-----------
1. Unzip this folder anywhere you like (keep the files together).
2. Double-click Dungeon.exe.
   - Windows may show "Windows protected your PC" because the exe is unsigned.
     Click "More info" -> "Run anyway".
3. For the best experience, make the console window at least 100 columns wide.
   Windows Terminal is recommended.

Press ? in game for the full list of controls.

YOUR FILES
----------
The game writes these next to Dungeon.exe:
  savegame.json     your saved run
  leaderboard.json  high scores
  logs\             debug logs (attach these to bug reports)

To keep your progress when updating, copy savegame.json and leaderboard.json
into the new version's folder.

OPTIONAL AI FEATURES
--------------------
AI features (biome themes, flavour text, item lore, NPC dialogue) are off by
default and the game never touches the network without them.

To enable them, rename ".env.example" to ".env" (next to Dungeon.exe) and fill
in a provider:
  - LM Studio (local, free): LLM_PROVIDER=lm_studio, start LM Studio's server
  - OpenAI:                  LLM_PROVIDER=openai and OPENAI_API_KEY=sk-...

LINKS
-----
Source code, issues and full docs: https://github.com/mime-r/Dungeon.py
License: see LICENSE.txt
