import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# ID админа (твой Telegram ID)
# Узнать можно у бота @userinfobot
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

# Цены в Telegram Stars
PRICES = {
    "standard": 150,    # ~$3
    "premium": 400,     # ~$8
    "vip": 750,         # ~$15
}