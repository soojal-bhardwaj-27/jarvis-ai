import asyncio
import edge_tts
import pygame
import tempfile
import os
from rich import print

class TextToSpeech:
    def __init__(self, voice="en-US-AriaNeural", rate="+0%", volume="+0%"):
        """
        Initialize Text-to-Speech with edge-tts
        
        Args:
            voice (str): Voice to use (default: en-US-AriaNeural)
            rate (str): Speech rate (default: +0%)
            volume (str): Speech volume (default: +0%)
        """
        self.voice = voice
        self.rate = rate
        self.volume = volume
        pygame.mixer.init()
    
    async def speak_async(self, text: str) -> None:
        """
        Convert text to speech asynchronously
        
        Args:
            text (str): Text to convert to speech
        """
        try:
            # Create a temporary file for the audio
            with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
                tmp_path = tmp_file.name
            
            # Generate speech
            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate, volume=self.volume)
            await communicate.save(tmp_path)
            
            # Play the audio
            pygame.mixer.music.load(tmp_path)
            pygame.mixer.music.play()
            
            # Wait for playback to finish
            while pygame.mixer.music.get_busy():
                await asyncio.sleep(0.1)
            
            # Stop and unload the music to release the file handle
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
            
            # Clean up temporary file
            os.unlink(tmp_path)
            
        except Exception as e:
            print(f"[red]❌ TTS Error: {e}[/red]")
    
    def speak(self, text: str) -> None:
        """
        Convert text to speech (synchronous wrapper)
        
        Args:
            text (str): Text to convert to speech
        """
        try:
            asyncio.run(self.speak_async(text))
        except Exception as e:
            print(f"[red]❌ TTS Error: {e}[/red]")
    
    def set_voice(self, voice: str) -> None:
        """
        Change the voice
        
        Args:
            voice (str): New voice to use
        """
        self.voice = voice
    
    def set_rate(self, rate: str) -> None:
        """
        Change the speech rate
        
        Args:
            rate (str): New speech rate (e.g., '+10%', '-20%')
        """
        self.rate = rate
    
    def set_volume(self, volume: str) -> None:
        """
        Change the speech volume
        
        Args:
            volume (str): New speech volume (e.g., '+10%', '-20%')
        """
        self.volume = volume
    
    @staticmethod
    async def get_available_voices():
        """
        Get list of available voices
        
        Returns:
            list: Available voices
        """
        try:
            voices = await edge_tts.list_voices()
            return voices
        except Exception as e:
            print(f"[red]❌ Error getting voices: {e}[/red]")
            return []

# Example usage and testing
if __name__ == "__main__":
    tts = TextToSpeech()
    
    # Test basic functionality
    print("[green]🔊 Testing Text-to-Speech...[/green]")
    tts.speak("Hello! I am Jarvis, your AI assistant. How can I help you today?")
    
    # Test with different voice settings
    tts.set_rate("+20%")
    tts.speak("This is a faster speech rate.")
    
    tts.set_rate("-10%")
    tts.speak("And this is a slower speech rate.")
    
    print("[green]✅ TTS testing completed![/green]")
