import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # MongoDB Configuration
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB_NAME = os.getenv("MONGODB_DB_NAME", "cripto_arbitrage_db")
    # Binance API Configuration
    BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", None)
    BINANCE_SECRET_KEY = os.getenv("BINANCE_SECRET_KEY", None)
    BINANCE_ADDRESS = os.getenv("BINANCE_ADDRESS", None)
    CANDLE_PERIOD = os.getenv("CANDLE_PERIOD", "1h")

    # Logger Configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "DEBUG").upper()

    # Stablecoin Configuration
    MAIN_STABLECOIN = os.getenv("MAIN_STABLECOIN", "USDT")
    MAX_VOL_STABLECOIN = float(os.getenv("MAX_VOL_STABLECOIN", "20"))

    # Assets Configuration
    ASSETS = os.getenv("ASSETS", "SOL,ETH,BNB,XRP,ADA").split(",")


    # Strategy Configuration
    STOP_LOSS_PERCENTAGE = float(os.getenv("STOP_LOSS_PERCENTAGE", "-3"))
    STOP_GAIN_PERCENTAGE = float(os.getenv("STOP_GAIN_PERCENTAGE", "10"))


    # Telegram Configuration
    TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", None)
    TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", None)
