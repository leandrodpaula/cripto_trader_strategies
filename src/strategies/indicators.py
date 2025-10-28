# indicators.py

import pandas_ta as ta
import logging
from ..utils.settings import Settings 

class Indicators:
    @staticmethod
    def add_all_indicators(df):
        """
        Calcula e anexa todos os indicadores técnicos necessários ao DataFrame.
        Lê os parâmetros do arquivo config.py.
        
        Retorna o DataFrame modificado.
        """
        try:
            # 1. Bandas de Bollinger
            df.ta.bbands(length=Settings.BB_LENGTH, std=Settings.BB_STD, append=True)
            
            # 2. RSI
            df.ta.rsi(length=Settings.RSI_LENGTH, append=True)
            
            # 3. MACD
            df.ta.macd(fast=Settings.MACD_FAST, slow=Settings.MACD_SLOW, signal=Settings.MACD_SIGNAL, append=True)
            
            # Renomeia colunas para nomes padronizados e fáceis
            # Isso é crucial para que a 'strategy.py' sempre encontre as colunas
            df.rename(columns={
                f'BBL_{Settings.BB_LENGTH}_{Settings.BB_STD}': 'BBL',
                f'BBU_{Settings.BB_LENGTH}_{Settings.BB_STD}': 'BBU',
                f'RSI_{Settings.RSI_LENGTH}': 'RSI',
                f'MACD_{Settings.MACD_FAST}_{Settings.MACD_SLOW}_{Settings.MACD_SIGNAL}': 'MACD',
                f'MACDs_{Settings.MACD_FAST}_{Settings.MACD_SLOW}_{Settings.MACD_SIGNAL}': 'MACD_signal'
            }, inplace=True, errors='ignore')
            
            # Remove colunas auxiliares que o pandas-ta cria
            # (BBM = Média Móvel, BBB = Largura da Banda, MACDh = Histograma)
            df.drop(columns=[
                f'BBM_{Settings.BB_LENGTH}_{Settings.BB_STD}', 
                f'BBB_{Settings.BB_LENGTH}_{Settings.BB_STD}', 
                f'MACDh_{Settings.MACD_FAST}_{Settings.MACD_SLOW}_{Settings.MACD_SIGNAL}'
            ], inplace=True, errors='ignore')

            logging.debug("Indicadores calculados e anexados com sucesso.")

        except Exception as e:
            logging.warning(f"Não foi possível calcular indicadores: {e}")
        
        return df