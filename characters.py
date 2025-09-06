# This file contains the character data for the Telegram RPG bot.

def calculate_power(stats):
    """A formula to calculate a character's total power from their stats."""
    power = (
        (stats.get('hp', 0) / 4) +      # Health is a key component
        (stats.get('str', 0) * 2.5) + 
        (stats.get('def', 0) * 2.5) + 
        (stats.get('speed', 0) * 1.5) +
        (stats.get('crit', 0) * 10) +
        (stats.get('dodge', 0) * 10)
    )
    return int(power)

# The master list of all characters available in the game
CHARACTERS_DATA = {
    "kaito": {
        "id": "kaito", "name": "Kaito \"The Unbroken\"", "class": "Fighter", "race": "Human", "type": "Samurai",
        "position": ["Leader", "Side Champ"],
        "stats": {"hp": 320, "str": 85, "def": 70, "speed": 75, "dodge": 30, "crit": 50},
        "skills": [
            {"name": "Way of the Shogun", "type": "Leader Ability", "description": "All 'Human' allies gain +15% Str and +10% Crit chance."},
            {"name": "Dragon's Fang", "type": "Active", "description": "Slashes a single enemy, dealing 250% of Str as damage and reducing their defense by 30% for 2 turns."},
            {"name": "Flowing Steel", "type": "Active", "description": "Unleashes a whirlwind of strikes, attacking all enemies for 150% of Str as damage."}
        ]
    },
    "zephyra": {
        "id": "zephyra", "name": "Zephyra Nightshade", "class": "Assassin", "race": "Demon", "type": "Ninja",
        "position": ["Side Champ"],
        "stats": {"hp": 240, "str": 80, "def": 30, "speed": 95, "dodge": 60, "crit": 75},
        "skills": [
            {"name": "Shadow Strike", "type": "Active", "description": "Dashes behind the enemy with the lowest health, dealing 220% of Str as damage and applying a 'Bleed' effect for 3 turns."},
            {"name": "Phantom Haze", "type": "Active", "description": "Vanishes into a black mist, increasing own Dodge and Crit chance by 40% for 2 turns."}
        ]
    },
    "grokk": {
        "id": "grokk", "name": "Grokk Ironhide", "class": "Tank", "race": "Monster", "type": "Orc Brute",
        "position": ["Defender"],
        "stats": {"hp": 550, "str": 70, "def": 95, "speed": 20, "dodge": 10, "crit": 15},
        "skills": [
            {"name": "Aegis Slam", "type": "Active", "description": "Bashes a single enemy, dealing damage based on Def and forcing them to attack Grokk for 2 turns (Taunt)."},
            {"name": "Unyielding Fortress", "type": "Active", "description": "Grants a shield to all allies equal to 25% of his own maximum Defense for 3 turns."}
        ]
    },
    "seraphina": {
        "id": "seraphina", "name": "Seraphina, the Whispering Soul", "class": "Support", "race": "Ghost", "type": "Spirit Weaver",
        "position": ["Healer"],
        "stats": {"hp": 280, "str": 20, "def": 65, "speed": 80, "dodge": 50, "crit": 10},
        "skills": [
            {"name": "Mending Light", "type": "Active", "description": "Heals a single ally for 200% of Seraphina's Def and cleanses one negative effect."},
            {"name": "Wailing Dirge", "type": "Active", "description": "Lets out an ethereal cry, with a 50% chance to Stun all enemies for 1 turn."}
        ]
    },
    "malakor": {
        "id": "malakor", "name": "Malakor, the Voidcaller", "class": "Mage", "race": "Demon", "type": "Warlock",
        "position": ["Side Champ"],
        "stats": {"hp": 260, "str": 90, "def": 25, "speed": 65, "dodge": 20, "crit": 40},
        "skills": [
            {"name": "Chaos Bolt", "type": "Active", "description": "Launches a bolt of pure chaos at one enemy, dealing 300% of Str as damage."},
            {"name": "Abyssal Rain", "type": "Active", "description": "Summons a meteor shower to strike all enemies, dealing 170% of Str as damage and reducing their Speed for 2 turns."}
        ]
    },
    "globulus": {
        "id": "globulus", "name": "Globulus Prime", "class": "Tank", "race": "Monster", "type": "Royal Slime",
        "position": ["Defender"],
        "stats": {"hp": 480, "str": 30, "def": 90, "speed": 40, "dodge": 70, "crit": 5},
        "skills": [
            {"name": "Corrosive Spit", "type": "Active", "description": "Spits acid at an enemy, dealing minor damage and reducing their Armor by 50% for 3 turns."},
            {"name": "Gelatinous Body", "type": "Active", "description": "The whole team gains a gelatinous coating, increasing their Dodge rate by 30% for 2 turns."}
        ]
    },
    "ryujin": {
        "id": "ryujin", "name": "Ryujin, Soul Reaper", "class": "Mage", "race": "Spirit", "type": "Shinigami",
        "position": ["Leader", "Side Champ"],
        "stats": {"hp": 300, "str": 80, "def": 40, "speed": 85, "dodge": 45, "crit": 45},
        "skills": [
            {"name": "Soul Pact", "type": "Leader Ability", "description": "All 'Demon' and 'Ghost' allies on the team start with a 'Soul Shroud,' which absorbs one enemy attack."},
            {"name": "Reaper's Scythe", "type": "Active", "description": "A single target attack that deals 200% of Str and ignores 50% of the target's Defense."},
            {"name": "Gate to the Underworld", "type": "Active", "description": "Damages all enemies for 140% of Str and may inflict 'Fear', preventing special skills for 1 turn."}
        ]
    },
    "elara": {
        "id": "elara", "name": "Sister Elara", "class": "Support", "race": "Human", "type": "Cleric",
        "position": ["Healer"],
        "stats": {"hp": 290, "str": 25, "def": 70, "speed": 70, "dodge": 25, "crit": 20},
        "skills": [
            {"name": "Divine Grace", "type": "Active", "description": "Fully heals the ally with the lowest health."},
            {"name": "Sanctuary", "type": "Active", "description": "Creates a holy field, granting the entire team a heal-over-time effect for 3 turns."}
        ]
    },
    "borin": {
        "id": "borin", "name": "Borin Stonefist", "class": "Fighter", "race": "Human", "type": "Berserker",
        "position": ["Side Champ"],
        "stats": {"hp": 350, "str": 88, "def": 75, "speed": 30, "dodge": 15, "crit": 40},
        "skills": [
            {"name": "Mountain Breaker", "type": "Active", "description": "A heavy punch that deals 280% of Str damage with a 30% chance to Stun the target."},
            {"name": "Unstoppable Rage", "type": "Active", "description": "Borin enrages, increasing his own Str by 50% for 3 turns but lowering his own Def by 20%."}
        ]
    },
    "vex": {
        "id": "vex", "name": "Vex, the Grinning Jester", "class": "Support", "race": "Ghost", "type": "Poltergeist",
        "position": ["Healer"],
        "stats": {"hp": 220, "str": 15, "def": 50, "speed": 90, "dodge": 65, "crit": 10},
        "skills": [
            {"name": "Mischievous Hex", "type": "Active", "description": "Curses a single enemy, decreasing their Speed and Crit chance significantly for 2 turns."},
            {"name": "Arctic Prank", "type": "Active", "description": "Unleashes a chilling wave with a 40% chance to 'Freeze' each enemy for 1 turn."}
        ]
    },
    "ignis": {
        "id": "ignis", "name": "Ignis, the Molten Core", "class": "Mage", "race": "Monster", "type": "Fire Elemental",
        "position": ["Side Champ"],
        "stats": {"hp": 330, "str": 92, "def": 60, "speed": 35, "dodge": 10, "crit": 30},
        "skills": [
            {"name": "Scorching Lash", "type": "Active", "description": "Strikes an enemy with a whip of fire, dealing 200% of Str as damage and applying a severe 'Burn' effect."},
            {"name": "Volcanic Eruption", "type": "Active", "description": "Unleashes a massive explosion hitting all enemies. The lower Ignis's health is, the more damage this skill deals."}
        ]
    },
    "lyra": {
        "id": "lyra", "name": "Lyra Swiftblade", "class": "Assassin", "race": "Human", "type": "Duelist",
        "position": ["Side Champ"],
        "stats": {"hp": 290, "str": 78, "def": 50, "speed": 82, "dodge": 55, "crit": 60},
        "skills": [
            {"name": "Riposte", "type": "Active", "description": "If attacked before her next turn, she dodges and immediately counter-attacks for 180% of her Str."},
            {"name": "Blade Dance", "type": "Active", "description": "Performs a rapid flurry, attacking a random enemy 3 times for 80% of Str damage each hit."}
        ]
    }
}

CHARACTER_DB = {
    key: {**data, 'total_power': calculate_power(data['stats'])}
    for key, data in CHARACTERS_DATA.items()
}

def get_character_by_id(char_id):
    return CHARACTER_DB.get(char_id, {}).copy()
