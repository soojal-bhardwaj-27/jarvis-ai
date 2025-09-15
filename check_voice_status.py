#!/usr/bin/env python3
"""
Jarvis Voice Command Status Checker
==================================
This script checks if voice commands are working and shows how to activate them.
"""

import sys
import os
from rich import print
from rich.panel import Panel
from rich.table import Table
from rich.console import Console

# Add backend path
sys.path.append(os.path.join(os.path.dirname(__file__), 'Backend'))

console = Console()

def check_voice_status():
    """Check the status of voice command functionality"""
    
    print(Panel.fit(
        "🤖 JARVIS VOICE COMMAND STATUS CHECK",
        style="bold cyan"
    ))
    
    # Check basic imports
    status_table = Table(title="Voice Component Status")
    status_table.add_column("Component", style="cyan")
    status_table.add_column("Status", style="green")
    status_table.add_column("Details", style="yellow")
    
    try:
        # Test basic speech recognition
        import speech_recognition as sr
        import pyaudio
        status_table.add_row("Speech Recognition", "✅ Available", "SpeechRecognition + PyAudio installed")
        
        # Test microphone
        r = sr.Recognizer()
        mics = sr.Microphone.list_microphone_names()
        status_table.add_row("Microphone", "✅ Available", f"{len(mics)} microphones detected")
        
    except ImportError as e:
        status_table.add_row("Speech Recognition", "❌ Missing", f"Import error: {e}")
        
    try:
        # Test Jarvis Speech-to-Text
        from SpeechToText import SpeechToText
        stt = SpeechToText()
        status_table.add_row("Jarvis STT", "✅ Ready", "SpeechToText component working")
        
    except Exception as e:
        status_table.add_row("Jarvis STT", "❌ Error", f"Error: {e}")
    
    try:
        # Test Jarvis Text-to-Speech
        from TexToSpeech import TextToSpeech
        tts = TextToSpeech()
        status_table.add_row("Jarvis TTS", "✅ Ready", "TextToSpeech component working")
        
    except Exception as e:
        status_table.add_row("Jarvis TTS", "❌ Error", f"Error: {e}")
    
    console.print(status_table)
    
    # Show activation instructions
    activation_panel = """
🎤 HOW TO ACTIVATE VOICE COMMANDS:

1. BASIC JARVIS (with voice):
   python Main.py

2. ADVANCED JARVIS (with voice):
   python AdvancedMain.py

3. DEMO MODE (with voice):
   python AdvancedMain.py --demo

4. TEXT-ONLY MODE (without voice):
   python Main.py --no-voice

🎯 USING VOICE COMMANDS:
• Say "Jarvis" followed by your command
• Wait for the green light indicator
• Speak clearly and naturally

📝 EXAMPLE VOICE COMMANDS:
• "Jarvis, hello"
• "Jarvis, what time is it?"
• "Jarvis, open Chrome"
• "Jarvis, search for weather today"
• "Jarvis, system information"
• "Jarvis, generate image of a sunset"

🔧 TROUBLESHOOTING:
• Make sure your microphone is working
• Check Windows microphone permissions
• Run 'python Main.py --no-voice' if voice fails
• Use 'voice on' or 'voice off' commands in text mode
    """
    
    print(Panel(activation_panel, title="Voice Command Guide", border_style="green"))
    
    return True

def test_voice_components():
    """Test voice components individually"""
    
    print(Panel.fit(
        "🧪 TESTING VOICE COMPONENTS",
        style="bold yellow"
    ))
    
    try:
        from SpeechToText import SpeechToText
        print("[cyan]Testing Speech-to-Text...[/cyan]")
        stt = SpeechToText()
        
        # Test microphone
        if stt.test_microphone():
            print("[green]✅ Speech-to-Text is working![/green]")
        else:
            print("[red]❌ Speech-to-Text test failed[/red]")
            
    except Exception as e:
        print(f"[red]❌ STT Error: {e}[/red]")
    
    try:
        from TexToSpeech import TextToSpeech
        print("[cyan]Testing Text-to-Speech...[/cyan]")
        tts = TextToSpeech()
        
        # Test TTS
        test_text = "Voice commands are ready!"
        tts.speak(test_text)
        print("[green]✅ Text-to-Speech is working![/green]")
        
    except Exception as e:
        print(f"[red]❌ TTS Error: {e}[/red]")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Check Jarvis voice command status")
    parser.add_argument('--test', action='store_true', help='Test voice components')
    args = parser.parse_args()
    
    if args.test:
        test_voice_components()
    else:
        check_voice_status()
    
    print("\n[cyan]💡 Tip: Run 'python Main.py' to start Jarvis with voice commands![/cyan]")
