import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.error import BadRequest

from config import TELEGRAM_TOKEN
import game_logic
import army_management

# --- CONFIGURATION ---
RIVAL_KING_IMAGE_URL = "https://files.catbox.moe/rn8i1v.jpg"
CASTLE_IMAGE_URL = "https://files.catbox.moe/b84h5z.jpg"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- HELPER ---
def is_player_in_hub(user_id):
    """Checks if a player has completed the prologue."""
    player_data = game_logic.load_player_data(user_id)
    return player_data and player_data.get('stage') in ['final_escape', 'kingdom_hub']

# --- COMMAND HANDLERS (REBUILT FOR NEW LOGIC) ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    user_name = update.message.from_user.first_name
    player_data = game_logic.load_player_data(user_id)
    prologue_stages = ['pre_battle', 'king_duel', 'undead_rising_final']
    hub_stages = ['final_escape', 'kingdom_hub']

    if player_data:
        stage = player_data.get('stage')
        if stage in hub_stages:
            await context.bot.send_message(
                chat_id=update.effective_chat.id, text=f"Welcome back, King {user_name}!\n\nUse /castle to manage your kingdom."
            )
        elif stage in prologue_stages:
            await context.bot.send_message(
                chat_id=update.effective_chat.id, text="You are in the middle of a trial, King. You cannot turn back now."
            )
        else: 
            await context.bot.send_message(
                chat_id=update.effective_chat.id, text="You have chosen to face your destiny once more."
            )
            game_logic.start_new_game(user_id, user_name)
            await context.bot.send_photo(
                chat_id=update.effective_chat.id, photo=RIVAL_KING_IMAGE_URL,
                caption=game_logic.get_intro_text(), parse_mode='Markdown',
                reply_markup=army_management.get_keyboard_for_stage('pre_battle')
            )
    else: 
        game_logic.start_new_game(user_id, user_name)
        await context.bot.send_photo(
            chat_id=update.effective_chat.id, photo=RIVAL_KING_IMAGE_URL,
            caption=game_logic.get_intro_text(), parse_mode='Markdown',
            reply_markup=army_management.get_keyboard_for_stage('pre_battle')
        )

async def castle(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    user_name = update.message.from_user.first_name
    if is_player_in_hub(user_id):
        text, keyboard = army_management.handle_menu_choice(user_id, user_name, 'hub_menu')
        await context.bot.send_message(
            chat_id=update.effective_chat.id, text=text, parse_mode='Markdown', reply_markup=keyboard
        )
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="You must first complete the opening trial.")

async def formation(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if is_player_in_hub(user_id):
        text, keyboard = army_management.handle_menu_choice(user_id, "", 'formation_menu', is_direct_command=True)
        await context.bot.send_message(
            chat_id=update.effective_chat.id, text=text, parse_mode='Markdown', reply_markup=keyboard
        )
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="You must first complete the opening trial.")

async def army(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if is_player_in_hub(user_id):
        text, keyboard = army_management.handle_menu_choice(user_id, "", 'roster_menu', is_direct_command=True)
        await context.bot.send_message(
            chat_id=update.effective_chat.id, text=text, parse_mode='Markdown', reply_markup=keyboard
        )
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="You must first complete the opening trial.")
        
async def see(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.args:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Usage: `/see Kaito`")
        return
    char_name = " ".join(context.args)
    text, _ = army_management.get_single_char_details_by_name(char_name)
    await context.bot.send_message(chat_id=update.effective_chat.id, text=text, parse_mode='Markdown')

async def resources(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.message.from_user.id
    if is_player_in_hub(user_id):
        text, keyboard = army_management.handle_menu_choice(user_id, "", 'resources_menu', is_direct_command=True)
        await context.bot.send_message(
            chat_id=update.effective_chat.id, text=text, parse_mode='Markdown', reply_markup=keyboard
        )
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="You must first complete the opening trial.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await context.bot.send_message(chat_id=update.effective_chat.id, text=army_management.get_help_text(), parse_mode='Markdown')

# --- BUTTON HANDLER (REBUILT FOR RELIABILITY) ---
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer() 
    user_id = query.from_user.id
    user_name = query.from_user.first_name
    choice = query.data

    # Step 1: Check if the player is in the prologue
    prologue_result = game_logic.handle_prologue_choice(user_id, choice, user_name)
    if prologue_result:
        action_type, text, stage = prologue_result.get('action'), prologue_result.get('text'), prologue_result.get('stage')
        try:
            if action_type == 'START_VICTORY_CUTSCENE':
                chat_id = query.message.chat_id
                await query.message.delete()
                victory_message = await context.bot.send_message(chat_id=chat_id, text=text, parse_mode='Markdown')
                asyncio.create_task(game_logic.play_text_based_cutscene(victory_message, user_id))
            elif action_type == 'TRANSITION_TO_CASTLE':
                chat_id = query.message.chat_id
                await query.message.delete()
                await context.bot.send_photo(
                    chat_id=chat_id, photo=CASTLE_IMAGE_URL, caption=text,
                    parse_mode='Markdown', reply_markup=army_management.get_keyboard_for_stage('final_escape')
                )
            elif action_type == 'EDIT_CAPTION':
                await query.edit_message_caption(caption=text, parse_mode='Markdown', reply_markup=army_management.get_keyboard_for_stage(stage))
            elif action_type == 'END_GAME':
                if query.message.photo: await query.edit_message_caption(caption=text, parse_mode='Markdown', reply_markup=None)
        except Exception as e:
            logger.error(f"Error in prologue button_handler: {e}")
        return

    # Step 2: If not in prologue, it MUST be a hub action
    hub_result = army_management.handle_hub_choice(user_id, user_name, choice)
    if hub_result:
        text, keyboard = hub_result.get('text'), hub_result.get('keyboard')
        try:
            if query.message.photo: # Coming from the castle photo
                await query.message.delete()
                await context.bot.send_message(chat_id=query.message.chat_id, text=text, parse_mode='Markdown', reply_markup=keyboard)
            else: # Navigating within the text menus
                await query.edit_message_text(text=text, parse_mode='Markdown', reply_markup=keyboard)
        except BadRequest as e:
            if "Message is not modified" not in str(e):
                logger.error(f"Error editing message in hub: {e}")
        except Exception as e:
            logger.error(f"Error in hub button_handler: {e}")
        return

def main() -> None:
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("castle", castle))
    application.add_handler(CommandHandler("formation", formation))
    application.add_handler(CommandHandler("army", army))
    application.add_handler(CommandHandler("see", see))
    application.add_handler(CommandHandler("resources", resources))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    logger.info("Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()
