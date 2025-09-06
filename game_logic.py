import json
import os
import random
import asyncio
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import characters as char_db

DATA_DIR = 'player_data'
if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

def get_player_filepath(user_id):
    return os.path.join(DATA_DIR, f'{user_id}.json')

def load_player_data(user_id):
    filepath = get_player_filepath(user_id)
    if os.path.exists(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return None

def save_player_data(user_id, data):
    with open(get_player_filepath(user_id), 'w') as f:
        json.dump(data, f, indent=4)

def start_new_game(user_id, user_name):
    save_player_data(user_id, {
        'user_id': user_id, 'user_name': user_name,
        'player_hp': 100, 'player_max_hp': 100,
        'rival_king_hp': 80, 'rival_king_max_hp': 80, 'stage': 'pre_battle',
        'army': [],
        'formation': {
            'leader': None, 'side_champ_1': None, 'side_champ_2': None,
            'defender_1': None, 'defender_2': None, 'healer': None
        }
    })

# --- UI & TEXT ---
def center_align(text, width=30):
    padding = (width - len(text)) // 2
    return " " * padding + text

def get_intro_text():
    return (
        f"*{center_align('»—> FINAL DUEL <—«')}*\n\n"
        "Your rival stands before you.\n"
        "The fate of the kingdom rests on this single combat."
    )

def create_health_bar(current, maximum):
    percentage = (current / maximum)
    filled_blocks = int(percentage * 12)
    return '█' * filled_blocks + '░' * (12 - filled_blocks) + f" {int(percentage*100)}%"

def get_combat_status_text(data, action_text=""):
    player_name = data.get('user_name', 'You')
    player_bar = create_health_bar(data['player_hp'], data['player_max_hp'])
    rival_bar = create_health_bar(data['rival_king_hp'], data['rival_king_max_hp'])
    return (
        f"*{center_align('— BATTLE REPORT —')}*\n"
        "▰▱▰▱▰▱▰▱▰▱▰▱▰▱▰▱\n\n"
        f"**Opponent King**\n"
        f"HP: `{data['rival_king_hp']}/{data['rival_king_max_hp']}`\n`{rival_bar}`\n\n"
        f"**{player_name}**\n"
        f"HP: `{data['player_hp']}/{data['player_max_hp']}`\n`{player_bar}`\n\n"
        f"*{center_align('— BATTLE LOG —')}*\n"
        f"_{action_text if action_text else 'Awaiting your command...'}_"
    )

def get_victory_text():
    return f"*{center_align('»—> VICTORY <—«')}*\n\n" \
           "With a final, shattering blow, your rival falls. The throne is yours."

def get_undead_king_awakens_text():
    return "The King arises back from death...\nHe is now an **Undead**."

def get_undead_army_awakens_text():
    return "The Undead King calls for his army...\n**AWAKEN!**"

def get_flee_prompt_elements():
    text = "We must flee to the castle for now and gather our strength!"
    keyboard = InlineKeyboardMarkup([[InlineKeyboardButton("Flee to the castle!", callback_data='flee_horde')]])
    return text, keyboard

def get_castle_arrival_text():
    return "You have successfully reached your castle and escaped the undead horde."

# --- PROLOGUE LOGIC ---
async def play_text_based_cutscene(victory_message, user_id: int):
    try:
        await asyncio.sleep(2.5) 
        await victory_message.edit_text(text="Wait a second...", parse_mode='Markdown')
        await asyncio.sleep(2.0)
        await victory_message.edit_text(text="What's happening...?", parse_mode='Markdown')
        await asyncio.sleep(2.5)
        await victory_message.edit_text(text=get_undead_king_awakens_text(), parse_mode='Markdown')
        await asyncio.sleep(3.0)
        await victory_message.edit_text(text=get_undead_army_awakens_text(), parse_mode='Markdown')
        await asyncio.sleep(3.0)
        final_text, final_keyboard = get_flee_prompt_elements()
        await victory_message.edit_text(text=final_text, parse_mode='Markdown', reply_markup=final_keyboard)
        player_data = load_player_data(user_id)
        player_data['stage'] = 'undead_rising_final'
        save_player_data(user_id, player_data)
    except Exception as e:
        print(f"A critical error occurred during the cutscene: {e}")

def handle_prologue_choice(user_id, choice, user_name):
    """Handles choices ONLY for the prologue. Returns None if it's a hub choice."""
    player_data = load_player_data(user_id)
    if not player_data: return None
    
    stage = player_data.get('stage')
    prologue_stages = ['pre_battle', 'king_duel', 'undead_rising_final']

    if stage not in prologue_stages:
        return None # This is the key change: let main.py know this isn't a prologue action.

    player_data['user_name'] = user_name
    
    if stage == 'pre_battle':
        if choice == 'start_battle':
            player_data['stage'] = 'king_duel'
            save_player_data(user_id, player_data)
            return {'action': 'EDIT_CAPTION', 'text': get_combat_status_text(player_data), 'stage': 'king_duel'}

    elif stage == 'king_duel':
        if choice == 'flee_duel':
            player_data['stage'] = 'game_over'
            save_player_data(user_id, player_data)
            return {'action': 'END_GAME', 'text': "_You fled the duel... You may /start again to face your destiny._"}
        battle_log = []
        if choice == 'attack':
            if random.random() < 0.05: battle_log.append("💨 The king swiftly dodged your attack!")
            else:
                player_damage = random.randint(20, 30)
                if random.random() < 0.20:
                    player_damage *= 2; battle_log.append(f"💥 A CRITICAL HIT! You dealt *{player_damage}* damage!")
                else:
                    battle_log.append(f"⚔️ You dealt *{player_damage}* damage!")
                player_data['rival_king_hp'] -= player_damage
        elif choice == 'defend':
             battle_log.append(f"🛡️ You raise your shield, preparing for the blow.")
        if player_data['rival_king_hp'] > 0:
            if random.random() < 0.10: battle_log.append("💨 You deftly dodged the king's counter-attack!")
            else:
                king_damage = random.randint(15, 25)
                if random.random() < 0.10:
                    king_damage *= 2; battle_log.append(f"❗️ A CRITICAL HIT! The king dealt *{king_damage}* damage!")
                else:
                    battle_log.append(f"🔥 The king countered for *{king_damage}* damage!")
                if choice == 'defend':
                    king_damage //= 2; battle_log.append(f"🛡️ Your defense reduced the damage to *{king_damage}*!")
                player_data['player_hp'] -= king_damage
        if player_data['rival_king_hp'] <= 0:
            return {'action': 'START_VICTORY_CUTSCENE', 'text': get_victory_text(), 'stage': 'victory_cutscene'}
        elif player_data['player_hp'] <= 0:
            player_data['stage'] = 'game_over'
            save_player_data(user_id, player_data)
            return {'action': 'END_GAME', 'text': "_Your strength fails... You may /start again to avenge your defeat._"}
        save_player_data(user_id, player_data)
        return {'action': 'EDIT_CAPTION', 'text': get_combat_status_text(player_data, "\n".join(battle_log)), 'stage': 'king_duel'}

    elif stage == 'undead_rising_final' and choice == 'flee_horde':
        player_data['army'] = [char_db.get_character_by_id(char_id) for char_id in char_db.CHARACTER_DB.keys()]
        player_data['stage'] = 'final_escape'
        save_player_data(user_id, player_data)
        return {'action': 'TRANSITION_TO_CASTLE', 'text': get_castle_arrival_text(), 'stage': 'final_escape'}

    return None
