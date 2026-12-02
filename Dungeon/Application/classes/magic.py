"""Magic engine: spell success formula, staff integration, and spell execution."""

import math
import random
import time

from ..config import config
from ..utils import style_text


# Configurable constants for the success formula
class MagicConfig:
    DIFFICULTY_PER_LEVEL = 10  # per spell level
    SPELLCASTING_WEIGHT = 2
    SCHOOL_WEIGHT = 4
    INT_WEIGHT = 3.0
    BASE_FAILURE = 69
    STAFF_SKILL_BONUS = 4.0
    STAFF_DAMAGE_MULT = 0.05
    SEVERE_MISCAST_THRESHOLD = 30
    CAST_PAUSE = 0.12  # seconds between cast announcement and impact


_MAGIC_SCHOOLS = {
    "Staff of Flame": "Fire Magic",
    "Staff of Frost": "Ice Magic",
    "Staff of Earth": "Earth Magic",
    "Staff of Venom": "Poison Magic",
    "Staff of Lightning": "Conjuration",
    "Magic Staff": "Spellcasting",
}


# Visual style + verb per damage type. The style is the rich markup tag used
# to colour the impact message; the verb is shown in the cast text.
_DAMAGE_STYLE = {
    "fire": ("fire", "sears"),
    "cold": ("ice", "freezes"),
    "lightning": ("lightning", "shocks"),
    "poison": ("poison", "corrodes"),
    "force": ("arcane", "blasts"),
}


def _cast_pause() -> None:
    """Brief pause between cast announcement and impact for a more dynamic feel."""
    time.sleep(MagicConfig.CAST_PAUSE)


def staff_school(weapon_name: str) -> str | None:
    return _MAGIC_SCHOOLS.get(weapon_name)


def virtual_skill(actual: float, has_staff: bool) -> float:
    if not has_staff:
        return max(0.0, actual)
    return max(0.0, actual) + MagicConfig.STAFF_SKILL_BONUS


def calculate_failure(spell, player) -> float:
    """Return failure percentage (0.0–99.0) for casting a spell."""
    difficulty = (spell.level * MagicConfig.DIFFICULTY_PER_LEVEL) + spell.base_difficulty

    skills = player.skills
    avg_skill = 0.0
    staff = player.equipped
    staff_s = staff_school(staff.name) if staff else None

    for school in spell.schools:
        actual = skills.get_level(school) if skills else 0.0
        boosted = virtual_skill(actual, staff_s == school)
        avg_skill += boosted
    avg_skill /= max(1, len(spell.schools))

    spellcasting = skills.get_level("Spellcasting") if skills else 0.0
    if staff_s == "Spellcasting":
        spellcasting += MagicConfig.STAFF_SKILL_BONUS
    int_val = getattr(player, "intelligence", 8)
    skill_power = (
        spellcasting * MagicConfig.SPELLCASTING_WEIGHT
        + avg_skill * MagicConfig.SCHOOL_WEIGHT
        + int_val * MagicConfig.INT_WEIGHT
    )

    raw = MagicConfig.BASE_FAILURE + difficulty - skill_power

    if raw <= 0:
        # Exponential decay: asymptotically approach 0
        failure = 2.0 ** (raw / 10.0)
        return max(0.0, min(5.0, failure))
    if raw >= 100:
        return 99.0

    return max(0.0, min(99.0, raw))


def staff_damage_multiplier(spell, player) -> float:
    """Return damage multiplier from staff synergy."""
    staff = player.equipped
    staff_s = staff_school(staff.name) if staff else None
    if not staff_s:
        return 1.0
    if staff_s == "Spellcasting":
        level = player.skills.get_level("Spellcasting") if player.skills else 0.0
        return 1.0 + (MagicConfig.STAFF_DAMAGE_MULT * level)
    if staff_s not in spell.schools:
        return 1.0
    level = player.skills.get_level(staff_s) if player.skills else 0.0
    return 1.0 + (MagicConfig.STAFF_DAMAGE_MULT * level)


def _roll_failure(failure_pct: float) -> str:
    """Return 'success', 'fizzle', or 'miscast' based on RNG."""
    roll = random.uniform(0, 100)
    if roll >= failure_pct:
        return "success"
    if roll >= failure_pct - MagicConfig.SEVERE_MISCAST_THRESHOLD:
        return "fizzle"
    return "miscast"


def resolve_cast(spell, player, game, target=None) -> bool:
    """Attempt to cast a spell. Returns True if the cast succeeded."""
    failure = calculate_failure(spell, player)
    result = _roll_failure(failure)

    if result == "success":
        _execute(spell, player, game, target)
        return True
    if result == "fizzle":
        game.message(f"[warn]You miscast {style_text(spell.name, 'item')}, wasting the magical energy.[/warn]")
        return False
    # Severe miscast
    dmg = random.randint(1, 3 + spell.level)
    player.health -= dmg
    game.message(
        f"[fail]You severely miscast {style_text(spell.name, 'item')}! "
        f"Magical backlash burns you for {dmg} damage![/fail]",
        drop=dmg,
    )
    return False


def _execute(spell, player, game, target):
    effect = spell.effect
    mult = staff_damage_multiplier(spell, player)

    if effect == "projectile":
        _projectile(spell, player, game, target, mult)
    elif effect == "touch":
        _touch(spell, player, game, target, mult)
    elif effect == "channel":
        _channel(spell, player, game, target, mult)
    elif effect == "self_teleport":
        _self_teleport(spell, player, game)
    elif effect == "summon":
        _summon(spell, player, game)
    elif effect == "ignite_flora":
        _ignite_flora(spell, player, game, mult)
    elif effect == "expanding_aoe":
        _expanding_aoe(spell, player, game, mult)
    elif effect == "explosion":
        _explosion(spell, player, game, target, mult)
    elif effect == "status_chain":
        _status_chain(spell, player, game, target)


def _projectile(spell, player, game, target, mult):
    if target is None:
        game.message("No target.")
        return
    en = style_text(target.name, "enemy")
    style_tag, verb = _DAMAGE_STYLE.get(spell.damage_type, ("arcane", "strikes"))
    game.message(f"[action]You cast {style_text(spell.name, 'item')}![/action]")
    if spell.damage:
        lo, hi = spell.damage
        raw = random.randint(lo, hi)
        dmg = max(1, int(raw * mult))
        if not spell.extra.get("bypass_mr"):
            res = target.resistances.get(spell.damage_type, 0)
            if res <= 0:
                pass
            else:
                dmg = max(1, int(dmg * (1.0 - 0.33 * res)))
                if dmg <= 0:
                    game.message(f"[{style_tag}]The {en} resists the {spell.damage_type}.[/{style_tag}]")
                    return
        if target.status.has("vulnerable"):
            dmg = int(dmg * 1.5)
        _cast_pause()
        game.message(
            f"[{style_tag}]The {en} {verb}! ({dmg} {spell.damage_type} damage)[/{style_tag}]",
            drop=dmg,
        )
        target.health -= dmg
        if target.health <= 0:
            game.on_enemy_death(target)
        elif spell.status:
            target.status.add(spell.status["effect"], spell.status.get("duration", 4), spell.status.get("potency", 1))
    else:
        _cast_pause()
        game.message(f"[{style_tag}]The {en} is struck.[/{style_tag}]")


def _touch(spell, player, game, target, mult):
    if target is None:
        game.message("No target in range.")
        return
    en = style_text(target.name, "enemy")
    style_tag, verb = _DAMAGE_STYLE.get(spell.damage_type, ("arcane", "strikes"))
    if spell.damage:
        lo, hi = spell.damage
        raw = random.randint(lo, hi)
        dmg = max(1, int(raw * mult))
        if not spell.extra.get("bypass_mr"):
            res = target.resistances.get(spell.damage_type, 0)
            if res > 0:
                dmg = max(1, int(dmg * (1.0 - 0.33 * res)))
                if dmg <= 0:
                    game.message(f"[{style_tag}]The {en} resists the {spell.damage_type}.[/{style_tag}]")
                    return
        game.message(f"[action]You reach for the {en} with {style_text(spell.name, 'item')}![/action]")
        _cast_pause()
        game.message(
            f"[{style_tag}]The {en} {verb}! ({dmg} {spell.damage_type} damage)[/{style_tag}]",
            drop=dmg,
        )
        target.health -= dmg
        if target.health <= 0:
            game.on_enemy_death(target)
            return
    if spell.status:
        target.status.add(spell.status["effect"], spell.status.get("duration", 4), spell.status.get("potency", 1))
        status_verb = {"slow": "slows to a crawl", "confusion": "reels in confusion", "poison": "is poisoned", "burn": "catches fire", "petrify": "begins to turn to stone"}
        sv = status_verb.get(spell.status["effect"], f"is afflicted by {spell.status['effect']}")
        game.message(f"[{style_tag}]The {en} {sv}![/{style_tag}]")


def start_channel(spell, player, game, target) -> bool:
    """Begin a new channeled spell: lock target, charge MP, roll miscast once, fire first tick."""
    player._channel_targets[spell.name] = target
    if not resolve_cast(spell, player, game, target):
        player._channel_targets.pop(spell.name, None)
        player._channeling.pop(spell.name, None)
        return False
    return True


def continue_channel(spell, player, game) -> bool:
    """Advance an active channel: no MP, no miscast, fires next tick on the locked target."""
    if spell.name not in player._channeling:
        return False
    target = player._channel_targets.get(spell.name)
    if target is None or getattr(target, "health", 0) <= 0:
        player._channeling.pop(spell.name, None)
        player._channel_targets.pop(spell.name, None)
        game.message(f"[action]Your {style_text(spell.name, 'item')} snaps off - nothing to strike.[/action]")
        return False
    py, px = player.location
    if max(abs(target.y - py), abs(target.x - px)) > spell.range \
            or not game.map._line_of_sight(py, px, target.y, target.x):
        player._channeling.pop(spell.name, None)
        player._channel_targets.pop(spell.name, None)
        game.message(f"[action]Your {style_text(spell.name, 'item')} breaks - the target slipped away.[/action]")
        return False
    player.skills.record("Spellcasting")
    for school in spell.schools:
        player.skills.record(school)
    mult = staff_damage_multiplier(spell, player)
    _channel(spell, player, game, target, mult)
    return True


def _channel(spell, player, game, target, mult):
    """Advance a channeled spell by one tick. Caller handles MP/miscast/start state."""
    key = spell.name
    total = max(1, int(spell.extra.get("channel_turns", 3)))
    tick = player._channeling.get(key, 0) + 1
    player._channeling[key] = tick
    if not target or not spell.damage:
        if target is None and tick == 1:
            game.message(f"[warn]{style_text(spell.name, 'item')} has nothing to strike.[/warn]")
        return
    en = style_text(target.name, "enemy")
    style_tag, _verb = _DAMAGE_STYLE.get(spell.damage_type, ("arcane", "strikes"))
    lo, hi = spell.damage
    raw = random.randint(lo, hi)
    bonus = tick - 1  # +0 on first tick, +1 on second, +2 on third
    dmg = max(1, int((raw + bonus) * mult))
    if not spell.extra.get("bypass_mr"):
        res = target.resistances.get(spell.damage_type, 0)
        if res > 0:
            dmg = max(1, int(dmg * (1.0 - 0.33 * res)))
    game.message(
        f"[{style_tag}]The {style_text(spell.name, 'item')} sears the {en}! "
        f"(tick {tick}/{total}, {dmg} damage)[/{style_tag}]",
        drop=dmg,
    )
    target.health -= dmg
    if target.health <= 0:
        game.on_enemy_death(target)
    if tick >= total:
        player._channeling.pop(key, None)
        player._channel_targets.pop(key, None)
        game.message(
            f"[{style_tag}]{style_text(spell.name, 'item')} flares and releases its power.[/{style_tag}]"
        )


def _self_teleport(spell, player, game):
    py, px = player.location
    visible = [(y, x) for y, x in game.map.visible
               if game.map.matrix[y][x].walkable
               and (y, x) != (py, px)
               and game.map.matrix[y][x].occupant is None]
    if visible:
        game.message(f"[action]You reach out with {style_text(spell.name, 'item')}![/action]")
        _cast_pause()
        ny, nx = random.choice(visible)
        player.location = (ny, nx)
        game.map.update_fov()
        game.message(f"[action]You fold space and step through a crack in reality.[/action]")
    else:
        game.message("[warn]Nowhere to blink to![/warn]")


def _summon(spell, player, game):
    summon_type = spell.extra.get("summon_type", "canine")
    duration = spell.extra.get("duration", 81)
    py, px = player.location
    candidates = []
    for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]:
        ny, nx = py + dy, px + dx
        if game.map.in_bounds(ny, nx) and game.map.matrix[ny][nx].walkable and game.map.matrix[ny][nx].occupant is None:
            candidates.append((ny, nx))
    if not candidates:
        game.message("[warn]No space to summon![/warn]")
        return
    # Determine mob template
    mob_map = {
        "canine": "Canine",
        "small_mammal": random.choice(["Rat", "Bat", "Snake"]),
        "wolf": "Wolf",
    }
    mob_name = mob_map.get(summon_type, "Canine")
    # Enforce max active summons for THIS spell (per-spell cap, per-caster).
    max_active = spell.extra.get("max_active", 99)
    if max_active < 99:
        active = sum(
            1 for s in game.map.summon
            if s.health > 0
            and getattr(s, "_summoned_by", None) is player
            and getattr(s, "_summon_spell_name", None) == spell.name
        )
        if active >= max_active:
            game.message(f"[warn]You can't maintain any more {style_text(spell.name, 'item')} summons.[/warn]")
            return
    loader = game.db.enemy_db.search_enemy(name=mob_name)
    if not loader:
        game.message("[warn]The summon fizzles![/warn]")
        return
    d = loader.data
    # Scale stats to player level
    base_hp = (d.health_range[0] + d.health_range[1]) // 2
    scaled_hp = base_hp + player.level * 2
    scaled_attack = d.attack_base + player.level // 2
    ny, nx = random.choice(candidates)
    from .enemies import DungeonEnemy, EnemyTexts
    raw_texts = getattr(d, "texts", {})
    sum_texts = EnemyTexts(
        critical_hit=raw_texts.get("critical_hit", "The {} attacks!"),
        hit=raw_texts.get("hit", "The {} attacks!"),
        missed_hit=raw_texts.get("missed_hit", "The {} misses."),
        death=raw_texts.get("death", "The {} vanishes."),
        enemy_name=d.name,
    )
    summon = DungeonEnemy(
        name=d.name,
        symbol=d.symbol,
        tier=getattr(d, "tier", "weak"),
        health=scaled_hp,
        coin_drop=0,
        xp_drop=0,
        attack_base=scaled_attack,
        attack_range=getattr(d, "attack_range", [0, 2]),
        accuracy=getattr(d, "accuracy", 70),
        texts=sum_texts,
        game=game,
        speed=getattr(d, "speed", 10),
    )
    summon.is_enemy = False
    summon.is_summon = True
    summon.despawn_timer = duration
    summon.awake = True
    summon._summoned_by = player
    summon._summon_spell_name = spell.name
    game.map.place_occupant(summon, ny, nx)
    game.map.summon.append(summon)
    _cast_pause()
    game.message(f"[action]You trace a summoning sigil; a {style_text(d.name, 'item')} appears beside you.[/action]")


def _ignite_flora(spell, player, game, mult):
    burned = 0
    duration = spell.extra.get("duration", 5)
    for y, x in game.map.visible:
        cell = game.map.matrix[y][x]
        burnable = (cell.terrain in ("grass", "tree")) or (cell.feature == "shrub")
        if not burnable:
            continue
        if cell.terrain in ("grass", "tree"):
            cell.feature = "burning"
        game.map.burning_cells[(y, x)] = duration
        burned += 1
        if cell.occupant and getattr(cell.occupant, "is_enemy", False) and spell.damage:
            lo, hi = spell.damage
            dmg = max(1, int(random.randint(lo, hi) * mult))
            if not spell.extra.get("bypass_mr"):
                res = cell.occupant.resistances.get(spell.damage_type, 0)
                if res > 0:
                    dmg = max(1, int(dmg * (1.0 - 0.33 * res)))
            cell.occupant.health -= dmg
            game.message(f"[fire]{style_text(cell.occupant.name, 'enemy')} is caught in the blaze![/fire]", drop=dmg)
            if cell.occupant.health <= 0:
                game.on_enemy_death(cell.occupant)
    if burned:
        game.message(f"[fire]You cast {style_text(spell.name, 'item')}! {burned} tiles burst into flame.[/fire]")
    else:
        game.message(f"[warn]You cast {style_text(spell.name, 'item')}, but there is nothing to burn.[/warn]")


def _expanding_aoe(spell, player, game, mult):
    py, px = player.location
    r = spell.extra.get("radius", 3)
    dmg = spell.damage
    bypass = spell.extra.get("bypass_mr", False)
    for y in range(max(0, py - r), min(game.map.max_y, py + r) + 1):
        for x in range(max(0, px - r), min(game.map.max_x, px + r) + 1):
            if (y - py) ** 2 + (x - px) ** 2 > r * r:
                continue
            cell = game.map.matrix[y][x]
            if cell.occupant and getattr(cell.occupant, "is_enemy", False):
                target = cell.occupant
                lo, hi = dmg
                raw = random.randint(lo, hi)
                damage = max(1, int(raw * mult))
                if not bypass:
                    res = target.resistances.get(spell.damage_type, 0)
                    if res > 0:
                        damage = max(1, int(damage * (1.0 - 0.33 * res)))
                target.health -= damage
                game.message(f"[action]The {style_text(target.name, 'enemy')} is caught in the blast.[/action]", drop=damage)
                if target.health <= 0:
                    game.on_enemy_death(target)
                elif spell.status:
                    target.status.add(spell.status["effect"], spell.status.get("duration", 4), spell.status.get("potency", 1))
    game.message(f"[action]You cast {style_text(spell.name, 'item')}! Power ripples outward.[/action]")


def _explosion(spell, player, game, target, mult):
    if target is None:
        game.message("No target selected.")
        return
    ty, tx = (target.y, target.x) if hasattr(target, "y") else target
    r = spell.extra.get("radius", 1)
    bypass = spell.extra.get("bypass_mr", False)
    for y in range(max(0, ty - r), min(game.map.max_y, ty + r) + 1):
        for x in range(max(0, tx - r), min(game.map.max_x, tx + r) + 1):
            if (y - ty) ** 2 + (x - tx) ** 2 > r * r:
                continue
            cell = game.map.matrix[y][x]
            if cell.occupant and getattr(cell.occupant, "is_enemy", False):
                enemy = cell.occupant
                lo, hi = spell.damage
                raw = random.randint(lo, hi)
                damage = max(1, int(raw * mult))
                if not bypass:
                    res = enemy.resistances.get(spell.damage_type, 0)
                    if res > 0:
                        damage = max(1, int(damage * (1.0 - 0.33 * res)))
                enemy.health -= damage
                game.message(f"[action]The explosion engulfs the {style_text(enemy.name, 'enemy')}.[/action]", drop=damage)
                if enemy.health <= 0:
                    game.on_enemy_death(enemy)
                elif spell.status:
                    enemy.status.add(spell.status["effect"], spell.status.get("duration", 4), spell.status.get("potency", 1))
    game.message(f"[action]You cast {style_text(spell.name, 'item')}! The air cracks with power.[/action]")


def _status_chain(spell, player, game, target):
    if target is None:
        game.message("No target.")
        return
    en = style_text(target.name, "enemy")
    game.message(f"[action]You cast {style_text(spell.name, 'item')}! The {en} begins to stiffen.[/action]")
    target.status.add("slow", 2, 1)
    target.status.add("petrify", spell.status.get("duration", 5), spell.status.get("potency", 1))
    game.message(f"[earth]The {en} is turning to stone![/earth]")
