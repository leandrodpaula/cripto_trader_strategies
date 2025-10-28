from settings import Settings
import requests

class NotifyTelegram:

    @staticmethod
    def _get_chat_id():
        base_url = f"https://api.telegram.org/bot{Settings.TELEGRAM_BOT_TOKEN}/getUpdates"
        try:
            response = requests.get(base_url)
            response_data = response.json()
            
            if response.status_code != 200:
                error_description = response_data.get('description', 'Unknown error')
                raise Exception(f"Erro ao obter chat_id: {error_description}")
            
            results = response_data.get('result', [])
            if not results:
                raise Exception("Nenhum update encontrado para obter chat_id")
            
            chat_id = results[-1]['message']['chat']['id']
            return chat_id
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro de conexão: {e}")
        except Exception as e:
            raise Exception(f"Erro ao obter chat_id: {e}")

    @staticmethod
    def send_message(message: str):
        bot_token = Settings.TELEGRAM_BOT_TOKEN
        chat_id = NotifyTelegram._get_chat_id()
        
        # Validar configurações
        if not bot_token:
            raise Exception("TELEGRAM_BOT_TOKEN não está configurado")
        if not chat_id:
            raise Exception("TELEGRAM_CHAT_ID não está configurado")
        
        base_url = f"https://api.telegram.org/bot/{bot_token}/sendMessage"
        
        payload = {
            'chat_id': chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }
        
        try:
            response = requests.post(base_url, data=payload)
            response_data = response.json()
            
            if response.status_code != 200:
                error_description = response_data.get('description', 'Unknown error')
                raise Exception(f"Erro ao enviar mensagem: {error_description}")
            
            return response_data
            
        except requests.exceptions.RequestException as e:
            raise Exception(f"Erro de conexão: {e}")
        except Exception as e:
            raise Exception(f"Erro ao enviar mensagem: {e}")