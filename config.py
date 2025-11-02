import os
from dotenv import load_dotenv

load_dotenv()

API_ID = int(os.getenv("API_ID", "26567703"))       # <- coloca tus datos reales en .env
API_HASH = os.getenv("API_HASH", "313f7ffe09155222946a65c09225d834")
BOT_TOKEN = os.getenv("BOT_TOKEN", "8225086697:AAHi5LL0G1sPvthXtLYNARSoVSH6cW96AdE")
