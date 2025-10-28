
import time
import pandas as pd
from ..brokers.binance import BinanceBroker
from ..strategies.triple_strategy import TripleStrategy
from ..strategies.indicators  import Indicators
from ..utils.settings import Settings
from ..utils.logger import get_logger

logger = get_logger(__name__)

class TradingBot:
    def __init__(self, symbol_to_trade=None):
        self.exchange = BinanceBroker()
        self.strategy = TripleStrategy()
        self.symbol_to_trade = symbol_to_trade

        # Estado do Bot
        self.in_position = False
        self.position_amount = 0.0
        self.entry_price = 0.0
        self.stop_loss_price = 0.0
        self.take_profit_price = 0.0

    def start(self):
        """Inicia o bot de negociação."""
        logger.info(f"Iniciando o Trading Bot... {self.symbol_to_trade}")

        if not self.exchange.load_markets():
            logger.error("Falha ao carregar mercados da exchange.")
            raise ConnectionError("Não foi possível carregar os mercados.")
        
        if not self.symbol_to_trade:
            logger.error("Nenhum símbolo definido para negociação.")
            raise ValueError("O símbolo para negociação não foi definido.")
        
        # 1. Obter e preparar dados
        ohlcv = self.exchange.fetch_ohlcv(self.symbol_to_trade, Settings.TIMEFRAME)

        df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        df.set_index('timestamp', inplace=True)

        # 2. Calcular Indicadores Técnicos
        df = Indicators.add_all_indicators(df)
        if len(df) < 3 or 'RSI' not in df.columns or 'MACD' not in df.columns:
            logger.error("Dados insuficientes ou indicadores falharam. Não é possível iniciar o bot.")
            raise ValueError("Indicadores técnicos não foram calculados corretamente.")

        # 3. Iniciar o loop principal


    def run_loop(self):
        """Inicia o loop principal do bot."""
        if not self.exchange.load_markets():
            return

        if not self.symbol_to_trade:
            logger.warning("Nenhum símbolo definido para negociação.")
            return

        while True:
            try:
                # 1. Obter e preparar dados
                ohlcv = self.exchange.fetch_ohlcv(self.symbol_to_trade, Settings.TIMEFRAME)
                if not ohlcv:
                    logger.warning("Não foi possível buscar dados OHLCV. Tentando novamente...")
                    time.sleep(30)
                    continue

                df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                df.set_index('timestamp', inplace=True)
                
                # 2. Calcular Indicadores Técnicos
                df = Indicators.add_all_indicators(df)
                
                # ----------------------------------------

                if len(df) < 3 or 'RSI' not in df.columns or 'MACD' not in df.columns:
                    logger.warning("Dados insuficientes ou indicadores falharam. Aguardando mais velas...")
                    continue

                last_candle = df.iloc[-2]
                prev_candle = df.iloc[-3]
                current_price = self.exchange.get_current_price(self.symbol_to_trade)
                if not current_price:
                    time.sleep(10)
                    continue
                
                # 3. Lógica de Decisão (Nenhuma mudança aqui)
                # A lógica do 'process_state' continua a mesma,
                # pois ela já chamava 'self.strategy.check_buy_signal'
                self.process_state(current_price, last_candle, prev_candle)
                
                time.sleep(15) 
            except Exception as e:
                logger.error(f"Erro inesperado no loop principal: {e}", exc_info=True)
                break
    
    # ... (método process_state fica IGUAL) ...
    def process_state(self, current_price, last_candle, prev_candle):
        # ... (nenhuma mudança aqui) ...
        pass
            
    # ... (método reset_position fica IGUAL) ...
    def reset_position(self):
        # ... (nenhuma mudança aqui) ...
        pass