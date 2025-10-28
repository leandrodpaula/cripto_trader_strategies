import logging
import sys
from .settings import Settings

# Configurar o logger raiz para que todos os loggers filhos herdem a configuração
def setup_logger():
    # Pega o logger raiz
    root_logger = logging.getLogger()
    
    # Verifica se já existem handlers para evitar duplicação
    if root_logger.handlers:
        return
    
    # Define o nível do logger raiz
    root_logger.setLevel(Settings.LOG_LEVEL)
        
    # Criar um handler para saída no console
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(Settings.LOG_LEVEL)

    # Definir o formato do log
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)

    # Adicionar o handler ao logger raiz
    root_logger.addHandler(console_handler)

def get_logger(name: str) -> logging.Logger:
    # Retorna um logger com o nome especificado que herda do logger raiz
    return logging.getLogger(name)

# Configurar o logger ao importar este módulo
setup_logger()

