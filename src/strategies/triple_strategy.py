# strategy.py

from ..utils.settings import Settings
import logging

class TripleStrategy:
    """
    Contém a lógica pura para gerar sinais de compra/venda
    com base em um DataFrame que JÁ POSSUI indicadores.
    
    Não faz nenhum cálculo, apenas lê os valores e os
    compara com os limites definidos em config.py.
    """
    def __init__(self):
        # Carrega os limites (thresholds) do config
        self.rsi_oversold = Settings.RSI_OVERSOLD
        self.rsi_overbought = Settings.RSI_OVERBOUGHT
        logging.debug(f"Classe de Estratégia inicializada com RSI limits: {self.rsi_oversold}/{self.rsi_overbought}")

    def check_buy_signal(self, last_candle, prev_candle):
        """Verifica as condições de compra."""
        try:
            # Condição 1: Preço tocou ou caiu abaixo da banda inferior
            price_below_bbl = last_candle['close'] <= last_candle['BBL']
            
            # Condição 2: RSI está sobrevendido
            rsi_oversold = last_candle['RSI'] <= self.rsi_oversold
            
            # Condição 3: Houve um cruzamento de alta no MACD
            macd_cross_up = (last_candle['MACD'] > last_candle['MACD_signal']) and \
                            (prev_candle['MACD'] <= prev_candle['MACD_signal'])
            
            return price_below_bbl and rsi_oversold and macd_cross_up
        
        except KeyError as e:
            logging.warning(f"Faltando coluna para sinal de compra: {e}. Verifique 'indicators.py'")
            return False

    def check_sell_signal(self, last_candle, prev_candle):
        """Verifica as condições de venda da estratégia."""
        try:
            # Condição 1: Preço tocou ou ultrapassou a banda superior
            price_above_bbu = last_candle['close'] >= last_candle['BBU']
            
            # Condição 2: RSI está sobrecomprado
            rsi_overbought = last_candle['RSI'] >= self.rsi_overbought
            
            # Condição 3: Houve um cruzamento de baixa no MACD
            macd_cross_down = (last_candle['MACD'] < last_candle['MACD_signal']) and \
                              (prev_candle['MACD'] >= prev_candle['MACD_signal'])
                              
            return price_above_bbu and rsi_overbought and macd_cross_down
        
        except KeyError as e:
            logging.warning(f"Faltando coluna para sinal de venda: {e}. Verifique 'indicators.py'")
            return False
        
    def check_stop(self, entry_price, current_price):
        """Verifica se o preço atingiu o stop loss ou take profit."""
        stop_loss_price = entry_price * (1 + Settings.STOP_LOSS_PERCENTAGE / 100)
        take_profit_price = entry_price * (1 + Settings.STOP_GAIN_PERCENTAGE / 100)
        
        if current_price <= stop_loss_price:
            logging.info(f"Stop Loss atingido: Preço atual {current_price} <= Stop Loss {stop_loss_price}")
            return 'stop_loss'
        elif current_price >= take_profit_price:
            logging.info(f"Take Profit atingido: Preço atual {current_price} >= Take Profit {take_profit_price}")
            return 'take_profit'
        else:
            return None
        