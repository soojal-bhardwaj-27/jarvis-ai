import speech_recognition as sr
import threading
import time
from rich import print
from typing import Optional, Callable

class SpeechToText:
    def __init__(self, timeout: int = 5, phrase_time_limit: int = 10):
        """
        Initialize Speech-to-Text recognizer
        
        Args:
            timeout (int): Seconds to wait for speech to start
            phrase_time_limit (int): Maximum seconds for a phrase
        """
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.timeout = timeout
        self.phrase_time_limit = phrase_time_limit
        self.is_listening = False
        
        # Adjust for ambient noise
        print("[yellow]🎤 Calibrating microphone for ambient noise...[/yellow]")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source)
        print("[green]✅ Microphone calibrated![/green]")
    
    def listen_once(self, show_listening: bool = True) -> Optional[str]:
        """
        Listen for a single command
        
        Args:
            show_listening (bool): Whether to show listening status
            
        Returns:
            Optional[str]: Recognized text or None if failed
        """
        try:
            if show_listening:
                print("[cyan]🎤 Listening...[/cyan]")
            
            with self.microphone as source:
                # Listen for audio
                audio = self.recognizer.listen(
                    source, 
                    timeout=self.timeout, 
                    phrase_time_limit=self.phrase_time_limit
                )
            
            if show_listening:
                print("[yellow]🔄 Processing speech...[/yellow]")
            
            # Recognize speech using Google Speech Recognition
            text = self.recognizer.recognize_google(audio)
            
            if show_listening:
                print(f"[green]✅ Recognized: '{text}'[/green]")
            
            return text.lower()
            
        except sr.WaitTimeoutError:
            if show_listening:
                print("[red]⏰ No speech detected within timeout[/red]")
            return None
        except sr.UnknownValueError:
            if show_listening:
                print("[red]❓ Could not understand the audio[/red]")
            return None
        except sr.RequestError as e:
            if show_listening:
                print(f"[red]🌐 Speech recognition service error: {e}[/red]")
            return None
        except Exception as e:
            if show_listening:
                print(f"[red]❌ STT Error: {e}[/red]")
            return None
    
    def listen_continuously(self, callback: Callable[[str], None], 
                          wake_word: str = "jarvis", show_status: bool = True) -> None:
        """
        Listen continuously for wake word and commands
        
        Args:
            callback (Callable): Function to call with recognized text
            wake_word (str): Wake word to activate listening
            show_status (bool): Whether to show status messages
        """
        self.is_listening = True
        
        if show_status:
            print(f"[green]🎧 Continuous listening started. Say '{wake_word}' to activate.[/green]")
        
        while self.is_listening:
            try:
                # Listen for wake word
                text = self.listen_once(show_listening=False)
                
                if text and wake_word in text:
                    if show_status:
                        print(f"[green]🟢 Wake word detected! Listening for command...[/green]")
                    
                    # Listen for actual command
                    command = self.listen_once(show_listening=show_status)
                    
                    if command:
                        callback(command)
                    else:
                        if show_status:
                            print("[yellow]🔄 No command detected, going back to wake word listening...[/yellow]")
                
                time.sleep(0.1)  # Small delay to prevent excessive CPU usage
                
            except KeyboardInterrupt:
                if show_status:
                    print("[yellow]🛑 Stopping continuous listening...[/yellow]")
                break
            except Exception as e:
                if show_status:
                    print(f"[red]❌ Error in continuous listening: {e}[/red]")
                time.sleep(1)  # Wait before retrying
    
    def start_continuous_listening(self, callback: Callable[[str], None], 
                                 wake_word: str = "jarvis", show_status: bool = True) -> threading.Thread:
        """
        Start continuous listening in a separate thread
        
        Args:
            callback (Callable): Function to call with recognized text
            wake_word (str): Wake word to activate listening
            show_status (bool): Whether to show status messages
            
        Returns:
            threading.Thread: The listening thread
        """
        listen_thread = threading.Thread(
            target=self.listen_continuously, 
            args=(callback, wake_word, show_status),
            daemon=True
        )
        listen_thread.start()
        return listen_thread
    
    def stop_listening(self) -> None:
        """
        Stop continuous listening
        """
        self.is_listening = False
        print("[yellow]🛑 Speech recognition stopped[/yellow]")
    
    def test_microphone(self) -> bool:
        """
        Test if microphone is working
        
        Returns:
            bool: True if microphone is working, False otherwise
        """
        try:
            with self.microphone as source:
                print("[cyan]🎤 Testing microphone... Say something![/cyan]")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
                text = self.recognizer.recognize_google(audio)
                print(f"[green]✅ Microphone test successful! Heard: '{text}'[/green]")
                return True
        except Exception as e:
            print(f"[red]❌ Microphone test failed: {e}[/red]")
            return False

# Example usage and testing
if __name__ == "__main__":
    stt = SpeechToText()
    
    # Test microphone
    if stt.test_microphone():
        print("[green]🎤 Microphone is working![/green]")
        
        # Test single command recognition
        print("[cyan]Say a command:[/cyan]")
        command = stt.listen_once()
        if command:
            print(f"[green]Command received: {command}[/green]")
        
        # Example callback for continuous listening
        def handle_command(command: str):
            print(f"[blue]🤖 Jarvis received command: {command}[/blue]")
        
        # Uncomment to test continuous listening
        # print("[cyan]Starting continuous listening (Ctrl+C to stop)...[/cyan]")
        # try:
        #     stt.listen_continuously(handle_command)
        # except KeyboardInterrupt:
        #     print("[yellow]Stopped listening[/yellow]")
    else:
        print("[red]❌ Please check your microphone setup[/red]")
