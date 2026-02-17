import speech_recognition as sr
import os

class VoiceService:
    def __init__(self):
        self.recognizer = sr.Recognizer()

    def transcribe_audio(self, file_path: str) -> str:
        """
        Transcribes audio file to text.
        Supported formats: WAV, AIFF, AIFF-C, FLAC. Ogg/MP3 requires ffmpeg.
        """
        if not os.path.exists(file_path):
            return ""

        try:
            with sr.AudioFile(file_path) as source:
                audio_data = self.recognizer.record(source)
                # Using Google's free API for now. 
                # For production, replace with Whisper or Google Cloud Speech API with key.
                text = self.recognizer.recognize_google(audio_data)
                return text
        except sr.UnknownValueError:
            return "" # Could not understand audio
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return ""
        except Exception as e:
            print(f"Error processing audio: {e}")
            return ""

voice_service = VoiceService()
