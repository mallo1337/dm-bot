import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
DATABASE_URL = os.environ.get("DATABASE_URL")
CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "@asasasawdwd")