# Dungeon.py

Welcome to the Dungeon: a turn-based roguelike for the terminal, inspired by **Dungeon Crawl Stone Soup**.
Descend through eight floors of an ever-shifting dungeon, fight monsters that hunt you across
the map, collect the **three shards of the Broken Sigil** from the deep floors, and escape
back to the surface alive.

> **Status: alpha (v2.8.1-alpha).** The full game is playable from start to victory. Balance is
> still being tuned and some systems are rough. Bug reports and feedback are welcome via
> [GitHub issues](https://github.com/mime-r/Dungeon.py/issues).

<p align="center"><img src="/resources/Dungeon.gif?raw=true"/></p>

## Quick start

```bash
pip install -r requirements.txt
cd Dungeon
python Dungeon.py
```

You need Python 3.10+ and a real terminal at least 100 columns wide. Windows players can
double-click a launcher in the `Run` folder. See [INSTRUCTIONS.md](INSTRUCTIONS.md) for
details, launchers, building an `.exe`, and the optional AI setup.

## What's new in v2.8.1-alpha

- **Biomes look like their names**: flooded floors are flooded, burning halls have lava and no trees, mushroom grottos are full of mushrooms, and caves now get scenery too - with or without AI
- **Monsters match the biome**: most spawns come from the floor's theme (water and undead in Flooded Catacombs, fire creatures in Burning Halls, fungi in a Mushroom Grotto)
- **Gentler start**: floor 1 no longer throws Alligators or Crocodiles at a fresh character; difficulty now ramps up with depth (and two more monsters per floor)

## v2.8.0-alpha

A full polish pass to get the game ready for alpha players:

- **Crash fixes**: resuming a save, enemy spell kills, vault loot, aimed Fireballs, chain explosions, and Linux `Esc` handling
- **Monsters play fair, and play properly**: their area spells and breath now actually hit you (with line of sight), they open doors, never stack onto your tile, and their summons fight for them instead of for you
- **Effects that did nothing now work**: Fear, Vulnerable, Blind, Corrosion, Petrify and constriction
- **Every floor is guaranteed winnable**: stairs are never sealed behind secret doors, and every shard floor holds its shard
- **Items**: using or equipping items costs a turn, menus page past 9 entries, save/load keeps your gear linked, and enchanting no longer changes every future copy of an item
- **Balance**: early death explosions are capped, natural regeneration is faster, and resting can be interrupted
- **Quality of life**: no AI prompt without a `.env`, "save & quit" never loses progress, and the in-game manual has been rewritten to match the game

For the full list (and older releases), see [CHANGELOG.md](CHANGELOG.md).

## How to play

Your goal: **collect all three shards of the Broken Sigil**, one each on depths 6, 7 and 8,
then **climb back out of depth 1**. Each shard is guarded by a boss: the Flame Guardian,
the Stone Guardian and the Shadow Guardian. The exit only opens once you carry the complete
sigil. Death is permanent: your save is erased when you fall.

At the start you choose one of **12 classes**, each with its own starting kit, spells, skill
aptitudes and health:

| Melee & ranged | Casters |
| --- | --- |
| Fighter, Hunter, Wanderer, Shadowblade, Crusader, Acolyte | Pyrelord, Shaman, Frostbringer, Venomancer, Stormcaller, Arcanist |

Killing monsters grants **XP and levels** (more HP and better attacks). Your skills improve as you use them.

Items spawn with a natural enchantment that grows with depth. Early enchantments are wasted
on weak bases, so save your Scrolls of Enchant Weapon/Armour for a +3 or better item and
push it to the +9 cap. Scrolls of Brand Weapon ignore the depth tiers, so use them on your
endgame weapon and hope for Speed or Vampiric.

### Controls

| Key | Action |
| --- | --- |
| arrow keys or `h` `j` `k` `l` | move; walk into a monster to attack it |
| `y` `u` `b` `n` | diagonal movement (NW / NE / SW / SE); numpad Home/PgUp/End/PgDn also work |
| `f` | fire a ranged weapon or throw (aim, then `f`/`enter`; `tab` cycles targets) |
| `z` | cast a spell |
| `o` | autoexplore (stops when a monster or new stairs appear, or on any key) |
| `5` | rest until healed (stops on enemies, damage, or any key) |
| `g` | pick up items and gold on your tile |
| `i` / `d` | open your pack: use, equip, unequip, drop (`s` inside auto-sorts) |
| `A` | armour overview |
| `m` | skills screen (toggle training, set targets) |
| `>` / `<` | take stairs down / up |
| `G` | travel to the nearest known staircase |
| `[` / `]` | pan the view to the known up / down stairs |
| `X` | exclude the staircase under you from autoexplore |
| `\` | auto-pickup settings |
| `s` | search adjacent tiles for secret doors and traps |
| `x` | examine mode (move the cursor over any tile for details) |
| `.` or space | wait one turn |
| `S` | save game (press `r` on the title screen to resume) |
| `p` | pause |
| `?` | in-game manual |
| `esc` | quit (with an option to save first) |

Using, equipping or dropping an item takes a turn, and so does a failed spell.

### Map symbols

| Glyph | Meaning | Glyph | Meaning |
| --- | --- | --- | --- |
| `@` | you | `+` / `'` | closed / open door |
| `#` | wall | `>` / `<` | stairs down / up |
| `$` | gold | `!` | potion |
| `?` | scroll | `=` | spellbook |
| `)` | weapon or staff | `[` | armour |
| `/` | throwable | `*` | sigil shard |
| `^` | revealed trap | `_` | altar (heals and blesses once) |
| `~` / `≈` | shallow / deep water | `▒` / `░` | lava / chasm |
| `♣` | tree | `%` `"` `:` | shrub, mushroom, rubble |

Letters and other glyphs are monsters. Use `x` to examine one before you fight it.

## Features

### Gameplay
- **8 procedurally generated floors** with up and down stairs; every floor is checked to be fully connected
- **Boss fights** for each of the three sigil shards
- **Character classes**: 12 classes with distinct kits, spells and aptitudes
- **Skills**: DCSS-style training by use, with manual or automatic modes and target levels
- **Ranged combat**: bows, crossbows and slings, plus stackable throwing weapons, all aimed with an on-map cursor
- **Spellcasting**: 21 spells across 8 schools (Conjuration, Fire, Ice, Earth, Poison, Summoning, Translocation, Transmutation); staves boost matching schools
- **Attack delay**: DCSS-style swing times (daggers are fast, battleaxes slow); weapon skill shortens the delay
- **Status effects**: poison, burning, bleeding, regeneration, might, haste, slow, confusion, fear, silence, vulnerability, blindness, corrosion, paralysis, petrification, constriction, invisibility, see-invisible, inner flame, and max-HP/MP drain
- **Traps**: hidden dart, poison, teleport and alarm traps, revealed by searching (`s`)
- **Item identification**: potions and scrolls start unidentified and are discovered by use
- **Autoexplore** and **stair travel** to cut down on walking

### Monsters (531)
- **Themed floors**: 8 curated biomes (Surface Lair, Early Dungeon, Winding Depths, Deep Halls, Lair of Drakes, Murk & Brine, Vaults of Hell, Pandemonium) shape the spawn mix
- **Smart-ish AI**: monsters wake when they see you, chase you through doors, flee when afraid or badly hurt, and guard or hold position
- **Spellcasters**: 113 casters with weighted spell choice, cooldowns and summon caps; their summons fade when the caster dies
- **Breath weapons**: cone-shaped fire, frost, lightning, poison, steam and acid with cooldowns
- **Death effects**: exploding beetles, spore clouds, splitting jellies, shrieking bees, rallying allies, and demon spawns

### Items, brands and enchantment
- **56 weapons** (including 5 magic staves and a legendary blade), **28 armour pieces** across 6 slots, **5 throwables**, **7 potions**, **19 scrolls** and **9 spellbooks**
- **15 weapon brands** that unlock with depth (Venom/Protection early, then Flaming/Freezing/Electrocution, then Vampiric/Spectral/Heavy, and finally Speed/Antimagic/Chaos)
- **7 armour egos**: Stealth, rF+, rC+, Will+, See Invisible, Archery and Parrying
- **Enchantment**: weapons and armour spawn at +0 to +5 depending on depth, and each scroll adds +1 up to +9 (shield enchantment adds SH)
- **Holy weapons**: the Sacred Scourge and the Holy Wrath brand deal bonus damage to undead and demonic foes

### Scrolls (19)
- **Very common:** Identification
- **Common:** Teleportation
- **Uncommon:** Amnesia, Blinking, Butterflies, Enchant Armour, Enchant Weapon, Fear, Fog, Immolation, Noise, Revelation, Silence, Summoning, Vulnerability
- **Rare:** Brand Weapon, Poison, Torment
- **Very rare:** Acquirement
- A scroll is used up when read, unless it had no valid target (or you cancelled Acquirement)

### World generation
- **Three level generators**: rooms and corridors, cellular-automata caves, and BSP layouts
- **Scrolling maps** averaging about 70x70, viewed through a player-centred window
- **Scenery**: water, lava, chasms, trees, grass, mud, shrubs, mushrooms and rubble
- **Secret vaults** holding treasure (and, on depths 6-8, the shards)
- **Temples**: pillared halls with guardians, loot, and a healing altar

### NPCs
- **5 NPC types**: the Chemist, Blacksmith, Fletcher and Merchant sell goods, and the Healer mends wounds for gold
- Stock is randomised each game. Traders show true item names, and buying an item identifies it
- Bump into an NPC to trade, or press `space` to swap places with them

### Optional AI features
*All AI features are opt-in. Without a `.env` file, the game never contacts the network.*

- **Biome themes**: each floor gets a generated setting that shapes enemies, loot, traps, terrain and structures. Hand-made themes are used when AI is off
- **DM-style hints**: atmospheric flavour text when you're badly hurt and during quiet moments
- **Item lore**: one-sentence backstories for items you pick up
- **NPC dialogue**: traders and healers greet you in character

Supports LM Studio (local), OpenAI, and OpenCode Zen. See [INSTRUCTIONS.md](INSTRUCTIONS.md#llm-configuration-optional).

### Save and restore
- **Save anytime** with `S`, and resume from the title screen with `r`
- Saves keep the full game state: every visited floor, monsters (including cooldowns and summons), NPC stock, identification, status effects, skills and spells
- The save is written to `savegame.json` in the game folder and **deleted when the run ends** (death or victory)
- Finished runs are recorded in a local Hall of Champions (`leaderboard.json`)

## Known issues and alpha caveats

- Traders sell but don't buy, so there is no selling yet
- The Air Magic skill exists but no spell uses it yet (lightning spells are Conjuration)
- Balance past depth 5 has had the least testing, so the guardians may be too easy or too hard depending on your class
- AI-generated text depends on your model and can be slow on local hardware

## Instructions

Download, run, build and AI setup instructions are in [INSTRUCTIONS.md](INSTRUCTIONS.md).

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for the full version history.

## Credits

- [@mime-r](https://github.com/mime-r)
- [@NJ889](https://github.com/NicholasJohansan)
- [@duckupus](https://github.com/duckupus)
- [@Mini-Ware](https://github.com/Mini-Ware)
