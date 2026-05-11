import speech_recognition as sr
from gtts import gTTS
import os
import io

from pydub import AudioSegment

def speech_to_text(audio_data) -> str:
    """
    Converts audio data (bytes) to text using SpeechRecognition.
    Uses pydub to convert incoming format (e.g. webm) to WAV.
    """
    recognizer = sr.Recognizer()
    try:
        # Convert bytes to AudioSegment
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_data))
        
        # Export to WAV buffer
        wav_buffer = io.BytesIO()
        audio_segment.export(wav_buffer, format="wav")
        wav_buffer.seek(0)
        
        with sr.AudioFile(wav_buffer) as source:
            audio = recognizer.record(source)
        return recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"STT Error: {e}")
        return ""
    except Exception as e:
        print(f"General STT Error: {e}")
        return ""

def text_to_speech(text: str, lang: str = 'en') -> str:
    """
    Converts text to speech and returns the path to the temporary audio file.
    """
    try:
        tts = gTTS(text=text, lang=lang)
        output_dir = "static"
        os.makedirs(output_dir, exist_ok=True)
        filename = f"response_{lang}.mp3"
        filepath = os.path.join(output_dir, filename)
        tts.save(filepath)
        return filepath
    except Exception as e:
        print(f"TTS Error: {e}")
        return ""
