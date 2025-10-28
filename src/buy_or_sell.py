from datetime import datetime, timezone 
from .utils.logger import get_logger,setup_logger
from .utils.database import MongoDatabase
from .utils.settings import Settings

#Brokers
from .brokers.binance import BinanceBroker
from .brokers import KrakenBroker

logger = get_logger(__name__)

def compare_assets(source_broker, target_broker, asset: str) -> dict:
    source_min = source_broker.min_asset_value(asset)
    target_min = target_broker.min_asset_value(asset)

    # Create a comparison dictionary with percentage
    percentage = source_min['asks'][3]['price'] / target_min['bids'][3]['price'] * 100 - 100
    if percentage > 2:
        logger.warning(f"Comparison for {asset}: {percentage:.2f}%")

    comparison = {
        "asset": asset,
        "source_min": source_min,
        "target_min": target_min,
        "percentage": percentage,
        "compared_at": datetime.now(timezone.utc)
    }


    return comparison

def main():
    logger.info("Application started")
    db = MongoDatabase.get_database()
    logger.info(f"Connected to database: {Settings.MONGODB_DB_NAME}")

    # Initialize Binance Broker
    binance_broker = BinanceBroker()

    # Initialize Kraken Broker
    kraken_broker = KrakenBroker()

    assets_arbitrage = []

     # Compare assets between Binance and Kraken
    for asset in Settings.ASSETS:
        logger.info(f"Processing asset: {asset}")
        comparison_result = compare_assets(binance_broker, kraken_broker, asset)
        logger.debug(f"Comparison result for {asset}")
        # Store comparison result in database
        MongoDatabase.insert_one("assets", comparison_result)
        logger.info(f"Stored comparison result for {asset} in database")

        if comparison_result['percentage'] > 0.5:
            assets_arbitrage.append(comparison_result)

    for arb in assets_arbitrage:
        logger.warning(f"Arbitrage opportunity found: {arb['asset']} with {arb['percentage']:.2f}%")



    # Your application logic here
    logger.info("Application finished")



if __name__ == "__main__":
    setup_logger()
    main()