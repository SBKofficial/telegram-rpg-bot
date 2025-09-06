import game_logic
import characters as char_db
from telegram import InlineKeyboardButton, InlineKeyboardMarkup

# --- DATA MIGRATION & SAFE LOADING ---
def get_player_data_with_defaults(user_id):
    player_data = game_logic.load_player_data(user_id)
    if not player_data: return None
    if 'formation' not in player_data:
        player_data['formation'] = {
            'leader': None, 'side_champ_1': None, 'side_champ_2': None,
            'defender_1': None, 'defender_2': None, 'healer': None
        }
    if 'army' not in player_data or not player_data['army'] or 'type' not in player_data['army'][0]:
        player_data['army'] = [char_db.get_character_by_id(cid) for cid in char_db.CHARACTER_DB.keys()]
    return player_data

# --- KEYBOARD GENERATION (WITH CONTEXT) ---
def get_keyboard_for_stage(stage):
    if stage == 'pre_battle': return InlineKeyboardMarkup([ [InlineKeyboardButton("⚔️ Face your Rival", callback_data='start_battle')] ])
    if stage == 'final_escape': return InlineKeyboardMarkup([[InlineKeyboardButton("Enter the Great Hall", callback_data='hub_menu')]])
    return None

def get_hub_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🛡️ Army Formation", callback_data='formation_menu')],
        [InlineKeyboardButton("👥 Army Roster", callback_data='roster_menu')],
        [InlineKeyboardButton("📦 Resources", callback_data='resources_menu')]
    ])

def get_roster_keyboard(is_direct_command=False):
    buttons = [
        [InlineKeyboardButton("👑 Leaders", callback_data='view_pos_Leader')],
        [InlineKeyboardButton("⚔️ Side Champs", callback_data='view_pos_Side_Champ')],
        [InlineKeyboardButton("🛡️ Defenders", callback_data='view_pos_Defender')],
        [InlineKeyboardButton("❤️ Healers", callback_data='view_pos_Healer')]
    ]
    if not is_direct_command:
        buttons.append([InlineKeyboardButton("« Back to Hub", callback_data='hub_menu')])
    return InlineKeyboardMarkup(buttons)

def get_formation_keyboard(is_direct_command=False):
    buttons = [
        [InlineKeyboardButton("Set Leader", callback_data='select_leader')],
        [InlineKeyboardButton("Set Side Champ 1", callback_data='select_side_champ_1'), InlineKeyboardButton("Set Side Champ 2", callback_data='select_side_champ_2')],
        [InlineKeyboardButton("Set Defender 1", callback_data='select_defender_1'), InlineKeyboardButton("Set Defender 2", callback_data='select_defender_2')],
        [InlineKeyboardButton("Set Healer", callback_data='select_healer')]
    ]
    if not is_direct_command:
        buttons.append([InlineKeyboardButton("« Back to Hub", callback_data='hub_menu')])
    return InlineKeyboardMarkup(buttons)
    
def get_resources_keyboard(is_direct_command=False):
    buttons = []
    if not is_direct_command:
        buttons.append([InlineKeyboardButton("« Back to Hub", callback_data='hub_menu')])
    return InlineKeyboardMarkup(buttons) if buttons else None


# --- CORE HUB LOGIC ---
def handle_menu_choice(user_id, user_name, choice, is_direct_command=False):
    """The main router for all menu text and keyboards."""
    if choice == 'hub_menu': text, keyboard = get_hub_text(user_name), get_hub_keyboard()
    elif choice == 'formation_menu': text, keyboard = get_formation_text(user_id), get_formation_keyboard(is_direct_command)
    elif choice == 'roster_menu': text, keyboard = get_roster_menu_text(), get_roster_keyboard(is_direct_command)
    elif choice == 'resources_menu': text, keyboard = get_resources_text(), get_resources_keyboard(is_direct_command)
    else: text, keyboard = get_hub_text(user_name), get_hub_keyboard()
    
    player_data = get_player_data_with_defaults(user_id)
    if player_data and player_data.get('stage') != 'kingdom_hub':
        player_data['stage'] = 'kingdom_hub'
        game_logic.save_player_data(user_id, player_data)
    return text, keyboard

def handle_hub_choice(user_id, user_name, choice):
    """Processes all button presses within the kingdom hub. Returns dict for main.py"""
    # This function now covers ALL navigation from any hub menu
    if choice.endswith('_menu'):
        text, keyboard = handle_menu_choice(user_id, user_name, choice)
        return {'text': text, 'keyboard': keyboard}
    elif choice.startswith('view_pos_'):
        position = choice.replace('view_pos_', '').replace('_', ' ')
        text, keyboard = get_roster_by_position_view(user_id, position)
        return {'text': text, 'keyboard': keyboard}
    elif choice.startswith('view_char_'):
        char_id = choice.replace('view_char_', '')
        text, keyboard = get_single_char_details_view(char_id)
        return {'text': text, 'keyboard': keyboard}
    elif choice.startswith('select_'):
        position = choice.replace('select_', '')
        text, keyboard = get_character_selection_view(user_id, position)
        return {'text': text, 'keyboard': keyboard}
    elif choice.startswith('assign_'):
        try:
            prefix, rest = choice.split('_', 1)
            position_key, char_id = rest.rsplit('_', 1)
            assign_character_to_formation(user_id, position_key, char_id)
            text, keyboard = handle_menu_choice(user_id, user_name, 'formation_menu')
            return {'text': text, 'keyboard': keyboard}
        except ValueError: return None
    elif choice.startswith('unequip_'):
        position_key = choice.replace('unequip_', '')
        unequip_character_from_formation(user_id, position_key)
        text, keyboard = handle_menu_choice(user_id, user_name, 'formation_menu')
        return {'text': text, 'keyboard': keyboard}
    return None

# --- TEXT GENERATION ---
def get_hub_text(user_name): return f"**Welcome, King {user_name}!**\n\nThe undead horde gathers. What are your orders?"
def get_resources_text(): return "*— Resources —*\n\nThis feature is not yet implemented."
def get_roster_menu_text(): return "👥 **Army Roster** 👥\n\nSelect a position to view your available characters."
def get_help_text():
    return ("**Available Commands**\n"
            "──────────────────\n"
            "`/start` - Begin your journey or log in.\n"
            "`/castle` - Access your main kingdom hub.\n"
            "`/formation` - View and edit your army formation.\n"
            "`/army` - Browse your character roster.\n"
            "`/see <name>` - Look up a character's details.\n"
            "`/resources` - Check your kingdom's resources.\n"
            "`/help` - Shows this list of commands.")

def get_roster_by_position_view(user_id, position_name):
    player_data = get_player_data_with_defaults(user_id)
    army = player_data.get('army', [])
    eligible_chars = [char for char in army if position_name in char.get('position', [])]
    text = f"**Viewing {position_name}s**\n" + "—" * 20 + "\n\n"
    buttons = []
    if not eligible_chars: text += "You have no characters for this position."
    else:
        char_summary_list = [f"**{c['name']}**\n`{c['race']} {c['type']} | Power: {c.get('total_power', 0)}`" for c in eligible_chars]
        text += "\n\n".join(char_summary_list)
        for char in eligible_chars:
            buttons.append([InlineKeyboardButton(f"View {char['name']}", callback_data=f"view_char_{char['id']}")])
    buttons.append([InlineKeyboardButton("« Back to Roster Menu", callback_data='roster_menu')])
    return text, InlineKeyboardMarkup(buttons)

def get_single_char_details_view(char_id):
    char = char_db.get_character_by_id(char_id)
    if not char: return "Character not found.", InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data='roster_menu')]])
    stats, skills = char['stats'], char.get('skills', [])
    skill_text = [f"  - *{skill['name']}* ({skill['type']}):\n    _{skill['description']}_" for skill in skills]
    primary_position = char['position'][0].replace(' ', '_')
    text = (f"**{char['name']}**\n`{char['race']} {char['type']}`\n──────────────────\n**Stats**\n"
            f"  `HP: {stats['hp']} | Str: {stats['str']} | Def: {stats['def']}`\n"
            f"  `Spd: {stats['speed']} | Crit: {stats['crit']}% | Dodge: {stats['dodge']}%`\n"
            f"  `Power: {char.get('total_power', 0)}`\n\n**Skills**\n" + "\n\n".join(skill_text))
    keyboard = InlineKeyboardMarkup([[InlineKeyboardButton(f"« Back to {char['position'][0]}s", callback_data=f"view_pos_{primary_position}")],
                                     [InlineKeyboardButton("« Back to Main Roster", callback_data='roster_menu')]])
    return text, keyboard

def get_single_char_details_by_name(char_name):
    found_char = None
    for char_id, char_data in char_db.CHARACTER_DB.items():
        if char_name.lower() in char_data['name'].lower():
            found_char = char_id; break
    if found_char: return get_single_char_details_view(found_char)
    else: return f"Character '{char_name}' not found.", None

def get_formation_text(user_id):
    player_data = get_player_data_with_defaults(user_id)
    formation = player_data.get('formation', {})
    total_power = 0
    def get_char_name_and_power(position_key):
        nonlocal total_power
        char_id = formation.get(position_key)
        if char_id:
            char_data = char_db.get_character_by_id(char_id)
            if char_data: total_power += char_data.get('total_power', 0); return char_data.get('name', 'Unknown')
        return "Empty"
    text = ("**🛡️ Army Formation 🛡️**\nSet your troops for battle.\n──────────────────\n"
            f"**Leader:** `{get_char_name_and_power('leader')}`\n"
            f"**Side Champ 1:** `{get_char_name_and_power('side_champ_1')}`\n"
            f"**Side Champ 2:** `{get_char_name_and_power('side_champ_2')}`\n"
            f"**Defender 1:** `{get_char_name_and_power('defender_1')}`\n"
            f"**Defender 2:** `{get_char_name_and_power('defender_2')}`\n"
            f"**Healer:** `{get_char_name_and_power('healer')}`\n──────────────────\n"
            f"**Total Formation Power:** `{total_power}`")
    return text

# --- FORMATION LOGIC ---
def get_character_selection_view(user_id, position_key):
    player_data = get_player_data_with_defaults(user_id)
    army = player_data.get('army', [])
    formation = player_data.get('formation', {})
    current_char_id = formation.get(position_key)
    
    if 'leader' in position_key: required_role = 'Leader'
    elif 'side_champ' in position_key: required_role = 'Side Champ'
    elif 'defender' in position_key: required_role = 'Defender'
    elif 'healer' in position_key: required_role = 'Healer'
    else: return "Invalid position.", InlineKeyboardMarkup([[InlineKeyboardButton("« Back", callback_data='formation_menu')]])

    assigned_char_ids = [cid for cid in formation.values() if cid is not None]
    eligible_chars = [char for char in army if required_role in char.get('position', []) and (char['id'] == current_char_id or char['id'] not in assigned_char_ids)]
    
    text = f"**Select a character for the {required_role} role:**"
    buttons = []
    if current_char_id:
        current_char = char_db.get_character_by_id(current_char_id)
        text = f"**Current {required_role}: {current_char.get('name')}**\n\nSelect a replacement or unequip."
        buttons.append([InlineKeyboardButton(f"❌ Unequip {current_char.get('name')}", callback_data=f"unequip_{position_key}")])

    for char in eligible_chars:
        if char['id'] != current_char_id:
            buttons.append([InlineKeyboardButton(char['name'], callback_data=f"assign_{position_key}_{char['id']}")])
    
    if not eligible_chars and not current_char_id: text += "\n\nYou have no available characters for this position."
    buttons.append([InlineKeyboardButton("« Back", callback_data='formation_menu')])
    return text, InlineKeyboardMarkup(buttons)

def assign_character_to_formation(user_id, position_key, char_id_to_assign):
    player_data = get_player_data_with_defaults(user_id)
    formation = player_data['formation']
    for key, char_id in formation.items():
        if char_id == char_id_to_assign: formation[key] = None; break
    formation[position_key] = char_id_to_assign
    game_logic.save_player_data(user_id, player_data)

def unequip_character_from_formation(user_id, position_key):
    player_data = get_player_data_with_defaults(user_id)
    if position_key in player_data['formation']:
        player_data['formation'][position_key] = None
        game_logic.save_player_data(user_id, player_data)
