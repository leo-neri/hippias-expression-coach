import logging
from channels.generic.websocket import AsyncWebsocketConsumer
import json
from speech.services import SpeechAnalyzer
from expressions.services import ExpressionAnalyzer

# Configuração do logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Criar um handler para console
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)


class ExpressionConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time facial expression analysis."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.analyzer = ExpressionAnalyzer()
        logger.debug("ExpressionConsumer inicializado")

    async def connect(self):
        """Handle WebSocket connection."""
        logger.info(f"Tentativa de conexão WebSocket para expressões. Scope: {self.scope}")
        try:
            await self.accept()
            logger.info("Conexão WebSocket para expressões aceita com sucesso")
            await self.send(text_data=json.dumps({
                'type': 'connection_established',
                'message': 'Connected to expression analysis server'
            }))
        except Exception as e:
            logger.error(f"Erro ao aceitar conexão WebSocket para expressões: {str(e)}")
            raise

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        logger.info(f"Desconexão WebSocket para expressões. Código: {close_code}")
        pass

    async def receive(self, text_data):
        """Handle incoming WebSocket messages."""
        logger.debug(f"Mensagem recebida no WebSocket de expressões: {text_data[:100]}...")
        try:
            data = json.loads(text_data)
            if data['type'] == 'frame':
                logger.debug("Processando frame de expressão")
                # Process frame...
                pass
        except Exception as e:
            logger.error(f"Erro na análise de expressões: {str(e)}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))


class SpeechConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for real-time speech analysis."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.analyzer = SpeechAnalyzer()
        logger.debug("SpeechConsumer inicializado")

    async def connect(self):
        """Handle WebSocket connection."""
        logger.info(f"Tentativa de conexão WebSocket para fala. Scope: {self.scope}")
        try:
            await self.accept()
            logger.info("Conexão WebSocket para fala aceita com sucesso")
            await self.send(text_data=json.dumps({
                'type': 'connection_established',
                'message': 'Connected to speech analysis server'
            }))
        except Exception as e:
            logger.error(f"Erro ao aceitar conexão WebSocket para fala: {str(e)}")
            raise

    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        logger.info(f"Desconexão WebSocket para fala. Código: {close_code}")
        pass

    async def receive(self, text_data):
        """Handle incoming WebSocket messages."""
        logger.debug(f"Mensagem recebida no WebSocket de fala: {text_data[:100]}...")
        try:
            data = json.loads(text_data)
            if data['type'] == 'audio':
                logger.debug("Processando dados de áudio")
                analysis = await self.analyzer.analyze_audio(data['data'])
                logger.debug(f"Análise de áudio concluída: {analysis}")
                await self.send(text_data=json.dumps({
                    'type': 'analysis_result',
                    'data': {
                        'volume': float(analysis.volume),
                        'pitch': float(analysis.pitch),
                        'speed': float(analysis.speed),
                        'clarity': float(analysis.clarity),
                        'emotion': analysis.emotion
                    }
                }))
        except Exception as e:
            logger.error(f"Erro na análise de fala: {str(e)}")
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': str(e)
            }))
