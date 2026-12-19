import numpy as np
from dataclasses import dataclass
from typing import Optional
import sounddevice as sd
import asyncio
import librosa
import base64

@dataclass
class SpeechAnalysis:
    volume: float = 0.0
    pitch: float = 0.0
    speed: float = 0.0
    clarity: float = 0.0
    emotion: str = "neutral"

class SpeechAnalyzer:
    def __init__(self):
        # Audio parameters
        self.sample_rate = 16000
        self.channels = 1
        
        # Analysis parameters
        self.frame_duration = 0.5  # seconds
        self.frame_size = int(self.sample_rate * self.frame_duration)

    async def analyze_audio(self, audio_data: str) -> Optional[SpeechAnalysis]:
        """Analyze audio frame and return speech metrics."""
        if not audio_data:
            return None

        try:
            # Decode audio data (assumindo base64)
            audio_bytes = base64.b64decode(audio_data.split(',')[1])
            audio_array = np.frombuffer(audio_bytes, dtype=np.float32)

            # Processar áudio em thread pool para não bloquear o event loop
            loop = asyncio.get_event_loop()
            
            # Calcular métricas em paralelo
            volume, pitch, speed, clarity = await asyncio.gather(
                loop.run_in_executor(None, self._calculate_volume, audio_array),
                loop.run_in_executor(None, self._calculate_pitch, audio_array),
                loop.run_in_executor(None, self._calculate_speed, audio_array),
                loop.run_in_executor(None, self._calculate_clarity, audio_array)
            )

            # Criar análise
            analysis = SpeechAnalysis(
                volume=volume,
                pitch=pitch,
                speed=speed,
                clarity=clarity,
                emotion=self._determine_emotion(volume, pitch, speed)
            )

            return analysis

        except Exception as e:
            print(f"Erro na análise de áudio: {str(e)}")
            return None

    def _calculate_volume(self, audio_array: np.ndarray) -> float:
        """Calculate volume level."""
        rms = np.sqrt(np.mean(np.square(audio_array)))
        return min(1.0, rms * 10)  # Normalizado entre 0 e 1

    def _calculate_pitch(self, audio_array: np.ndarray) -> float:
        """Calculate pitch using librosa."""
        try:
            pitches, magnitudes = librosa.piptrack(y=audio_array, sr=self.sample_rate)
            pitch = np.mean(pitches[magnitudes > np.max(magnitudes) * 0.7])
            return min(1.0, pitch / 500)  # Normalizado entre 0 e 1
        except:
            return 0.5  # Valor padrão em caso de erro

    def _calculate_speed(self, audio_array: np.ndarray) -> float:
        """Calculate speaking speed based on zero crossings."""
        zero_crossings = librosa.zero_crossings(audio_array)
        rate = sum(zero_crossings) / (len(audio_array) / self.sample_rate)
        return min(1.0, rate / 200)  # Normalizado entre 0 e 1

    def _calculate_clarity(self, audio_array: np.ndarray) -> float:
        """Calculate speech clarity based on spectral centroid."""
        centroid = librosa.feature.spectral_centroid(y=audio_array, sr=self.sample_rate)
        clarity = np.mean(centroid) / 1000  # Normalizado aproximadamente
        return min(1.0, clarity)

    def _determine_emotion(self, volume: float, pitch: float, speed: float) -> str:
        """Determine emotion based on speech metrics."""
        if volume > 0.8 and pitch > 0.7 and speed > 0.7:
            return "excited"
        elif volume < 0.3 and pitch < 0.4:
            return "sad"
        elif speed > 0.8:
            return "nervous"
        elif volume > 0.7 and pitch > 0.6:
            return "happy"
        else:
            return "neutral"
