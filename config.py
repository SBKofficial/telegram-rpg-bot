import os

# The bot will now securely get its token from the Railway environment.
TELEGRAM_TOKEN = os.environ.get('8317507011:AAHzB8RD9r_R3TV2RSRiXT0wLPOptYzmMqY')

if not TELEGRAM_TOKEN:
    print("FATAL ERROR: TELEGRAM_TOKEN environment variable not set.")
