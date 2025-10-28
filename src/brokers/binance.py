import time
from typing import Optional
from ..utils.settings import Settings
from ..utils.logger import get_logger
import ccxt
import decimal
import asyncio
import pandas as pd

logger = get_logger(__name__)

class BinanceBroker:
    def __init__(self,symbol: str):
        logger.info(f"Initializing Binance Broker")

        self.symbol = symbol
        self.stable_coin = Settings.MAIN_STABLECOIN

        if not Settings.BINANCE_API_KEY or not Settings.BINANCE_SECRET_KEY:
            logger.error("Binance API credentials are not set in settings.")
            raise ValueError("Missing Binance API credentials.")
        
        self.binance = ccxt.binance({
            'enableRateLimit': True,
            'apiKey': Settings.BINANCE_API_KEY,
            'secret': Settings.BINANCE_SECRET_KEY,
            'options': {'defaultType': 'future'},
        })

        logger.info(f"Binance Broker initialized successfully")

    def fetchPositions(self, isRealTime: Optional[bool] = False) -> list[dict]:

        if self.positions and not isRealTime:
            return self.positions

        positions = self.binance.fetch_positions(symbols=[self.symbol])

        if not positions:
            logger.info(f"No positions found for symbol {self.symbol}")
            return []

        df_positions = pd.DataFrame(positions)

        # Extrair unrealizeProfit do campo info
        df_positions['unrealizeProfit'] = df_positions['info'].apply(lambda x: x.get('unRealizedProfit', 0))
        df_positions['positionAmt'] = df_positions['info'].apply(lambda x: x.get('positionAmt', 0))

        # Apenas colunas relevantes (usando os nomes corretos das colunas)
        df_positions = df_positions[['side', 'positionAmt', 'entryPrice', 'notional', 'percentage', 'unrealizeProfit']]

        # retorna em dict
        positions_dict = df_positions.to_dict(orient='records')

        self.positions = positions_dict

        return positions_dict
    
    def currentMinOrderBook(self) -> dict:
        
        orders = self.orderBook(True)

        if not orders:
            logger.warning(f"No order book data available for symbol {self.symbol}")
            return {}
        return{
            "bids": orders['bids'][0],
            "asks": orders['asks'][0]
        }
            


    def orderBook(self, isRealTime: Optional[bool] = False) -> dict:
        if self.order_book and not isRealTime:
            return self.order_book

        order_book = self.binance.fetch_order_book(self.symbol)

        if not order_book:
            logger.info(f"No order book data found for symbol {self.symbol}")
            return {}
        df_bids = pd.DataFrame(order_book['bids'], columns=['price', 'amount'])
        df_asks = pd.DataFrame(order_book['asks'], columns=['price', 'amount'])
        
        
        order_book = {
            "bids": df_bids.to_dict(orient='records'),
            "asks": df_asks.to_dict(orient='records'),
            "timestamp": order_book['timestamp'],
            "datetime": order_book['datetime']
        }

        self.order_book = order_book

        return order_book

    def orderClose(self) -> bool:
        # Cancel all open orders for the symbol
        self.binance.cancel_all_orders(self.symbol)

        while True:
            book = self.currentMinOrderBook()
            positions = self.fetchPositions(isRealTime=True)
            if not book or not positions:
                logger.warning(f"Unable to fetch order book or positions for symbol {self.symbol}")
                return False

            if not positions:
                logger.info(f"No open positions to close for symbol {self.symbol}")
                break

            for position in positions:
                side = position['side']
                amount = abs(float(position['positionAmt']))
                if amount == 0:
                    continue

                if side == 'long':
                    price = self.binance.price_to_precision(self.symbol, book['bids']['price'])
                    order_side = 'sell'
                elif side == 'short':
                    order_side = 'buy'
                    price = self.binance.price_to_precision(self.symbol, book['asks']['price'])
                else:
                    logger.warning(f"Unknown position side {side} for symbol {self.symbol}")
                    continue

                logger.info(f"Placing hedge order to close {side} position of {amount} {self.symbol} at price {price}") 

                self.binance.create_order(
                        symbol=self.symbol,
                        type='LIMIT',
                        side=order_side,
                        amount=amount,
                        price=price,
                        params={'hedged': 'true'}
                    )

            time.sleep(5)  # Wait before checking positions again



        return True
    

    def orderClonePnl(self)-> bool:
        positions = self.fetchPositions(isRealTime=True)
        if not positions:
            logger.info(f"No open positions to clone PnL for symbol {self.symbol}")
            return False
        
        for position in positions:
            side = position['side']
            amount = position['positionAmt']
            unrealized_profit = position['unrealizeProfit']
            percentage = float(position['percentage'])

            if percentage > Settings.STOP_GAIN_PERCENTAGE:
                logger.info(f"Cloning PnL for {side} position of {amount} {self.symbol} with unrealized profit {unrealized_profit} ({percentage:.2f}%)")
                self.orderClose()
            elif percentage <= -Settings.STOP_LOSS_PERCENTAGE:
                logger.info(f"Stop loss triggered for {side} position of {amount} {self.symbol} with unrealized profit {unrealized_profit} ({percentage:.2f}%)")
                self.orderClose()
            else:
                logger.debug(f"No action needed for {side} position of {amount} {self.symbol} with unrealized profit {unrealized_profit} ({percentage:.2f}%)")

        return True
    
    def lastOpenOrder(self) -> dict:
        orders = self.binance.fetch_orders(symbol=self.symbol)

        if not orders:
            logger.info(f"No orders found for symbol {self.symbol}")
            return {}
        
        last_order = orders[-1]

        return last_order