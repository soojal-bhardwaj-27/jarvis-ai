#!/usr/bin/env python3
"""
Jarvis AI Assistant - Main Application
====================================

A comprehensive AI assistant inspired by Tony Stark's Jarvis.
Features include voice recognition, text-to-speech, web search,
automation, image generation, and more.

Author: Your Name
Version: 1.0
Date: 2024
"""

import sys
import os
import argparse
import threading
import time
import random
from rich import print
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

# Add backend path
sys.path.append(os.path.join(os.path.dirname(__file__), 'Backend'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'Frontend'))

# Import all components
from Model import FirstLayerDMM
from Chatbot import JarvisChatbot
from TexToSpeech import TextToSpeech
from SpeechToText import SpeechToText
from RealtimeSearchEngine import RealtimeSearchEngine
from Automation import JarvisAutomation

from GUI import run_jarvis_gui
from web_app import JarvisWebApp

class JarvisMain:
    def __init__(self, voice_enabled: bool = True, gui_mode: bool = False, web_mode: bool = False):
        """
        Initialize Jarvis AI Assistant
        
        Args:
            voice_enabled (bool): Enable voice recognition
            gui_mode (bool): Start in GUI mode
            web_mode (bool): Start in web mode
        """
        self.console = Console()
        self.voice_enabled = voice_enabled
        self.gui_mode = gui_mode
        self.web_mode = web_mode
        self.running = True
        
        print(Panel.fit(
            Text("🤖 JARVIS AI ASSISTANT", style="bold cyan"),
            title="Initializing",
            border_style="cyan"
        ))
        
        # Initialize components
        self.init_components()
        
        if not gui_mode:
            # Show startup banner
            self.show_banner()

    def speak_notification(self, message: str):
        """
        Speak a notification message if voice is available.
        """
        if self.voice_available and hasattr(self, 'tts'):
            try:
                self.tts.speak(message)
            except Exception as e:
                print(f"[yellow]⚠️ TTS Error for notification: {e}[/yellow]")

    def init_components(self):
        """
        Initialize all Jarvis components
        """
        try:
            print("[cyan]📡 Initializing Jarvis components...[/cyan]")
            
            # Core AI components
            self.chatbot = JarvisChatbot()
            print("[green]✅ Chatbot initialized[/green]")
            
            self.search_engine = RealtimeSearchEngine()
            print("[green]✅ Search engine initialized[/green]")
            
            self.automation = JarvisAutomation()
            print("[green]✅ Automation system initialized[/green]")
            
    
            print("[green]✅ Image generator initialized[/green]")
            
            # Voice components (optional)
            if self.voice_enabled:
                try:
                    self.tts = TextToSpeech()
                    print("[green]✅ Text-to-speech initialized[/green]")
                    
                    self.stt = SpeechToText()
                    print("[green]✅ Speech-to-text initialized[/green]")
                    
                    self.voice_available = True
                except Exception as e:
                    print(f"[yellow]⚠️ Voice components failed: {e}[/yellow]")
                    self.voice_available = False
            else:
                self.voice_available = False
            
            print("[green]🎉 All components initialized successfully![/green]")
            
        except Exception as e:
            print(f"[red]❌ Critical error during initialization: {e}[/red]")
            sys.exit(1)
    
    def show_banner(self):
        """
        Show the Jarvis startup banner
        """
        banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🤖 JARVIS AI ASSISTANT                    ║
║                                                              ║
║  Welcome! I'm Jarvis, your personal AI assistant.           ║
║  I can help you with:                                        ║
║                                                              ║
║  💬 General conversation and questions                       ║
║  🔍 Real-time web searches                                   ║
║  🎤 Voice commands (say 'Jarvis' to activate)               ║
║  ⚙️  System automation and control                           ║
║  🎨 Image generation                                         ║
║  📱 Application management                                   ║
║                                                              ║
║  Commands: 'help', 'exit', 'voice on/off', 'gui'           ║
╚══════════════════════════════════════════════════════════════╝
        """
        
        print(Panel(banner, style="cyan", expand=False))
        
        # Personalized greeting
        print("[bold green]Hello Soojal, how can I help you today?[/bold green]")
        
        if self.voice_available:
            print("[green]🎤 Voice recognition is available! Say 'Jarvis' followed by your command.[/green]")
        else:
            print("[yellow]⚠️ Voice recognition is disabled. You can still use text commands.[/yellow]")
        
        print("\n[cyan]Type your message or command below:[/cyan]")
    
    def process_command(self, user_input: str) -> str:
        """
        Process user command using the decision-making model
        
        Args:
            user_input (str): User's input command
            
        Returns:
            str: Jarvis response
        """
        try:
            # Use the decision-making model to classify the intent
            intents = FirstLayerDMM(user_input)
            
            responses = []
            
            for intent in intents:
                if intent.startswith("general"):
                    query = intent.replace("general ", "")
                    response = self.chatbot.chat(query)
                    responses.append(response)
                
                elif intent.startswith("realtime"):
                    query = intent.replace("realtime ", "")
                    response = self.search_engine.search_and_summarize(query)
                    responses.append(response)
                
                elif intent.startswith("open"):
                    app_name = intent.replace("open ", "")
                    response = self.automation.open_application(app_name)
                    responses.append(response)
                
                elif intent.startswith("close"):
                    app_name = intent.replace("close ", "")
                    response = self.automation.close_application(app_name)
                    responses.append(response)
                
                elif intent.startswith("play"):
                    query = intent.replace("play ", "")
                    response = self.search_engine.youtube_search(query)
                    responses.append(response)
                
                elif intent.startswith("volume"):
                    if "high" in intent or "up" in intent:
                        response = self.automation.set_volume(80)
                    elif "low" in intent or "down" in intent:
                        response = self.automation.set_volume(30)
                    elif "mute" in intent:
                        response = self.automation.mute_volume()
                    else:
                        response = self.automation.get_volume()
                    responses.append(response)
                
                elif intent.startswith("system"):
                    response = self.automation.get_system_info()
                    responses.append(response)
                
                elif intent.startswith("generate image"):
                    prompt = intent.replace("generate image ", "")
                    response = self.image_generator.generate_image(prompt)
                    responses.append(response)
                
                elif intent.startswith("youtube search"):
                    query = intent.replace("youtube search ", "")
                    response = self.search_engine.youtube_search(query)
                    responses.append(response)
                
                elif intent.startswith("google search"):
                    query = intent.replace("google search ", "")
                    response = self.search_engine.search_and_summarize(query)
                    responses.append(response)
                
                elif intent.startswith("reminder"):
                    # Extract reminder details (basic implementation)
                    reminder_text = intent.replace("reminder ", "")
                    response = self.automation.create_reminder(reminder_text, "upcoming")
                    responses.append(response)
                
                elif intent.startswith("open portfolio"):
                    response = self.automation.open_application("https://soojal-portfolio.vercel.app/")
                    responses.append(response)

                elif intent.startswith("exit"):
                    responses.append("Goodbye! It was great working with you!")
                    self.running = False
                
                else:
                    # Default to general conversation
                    response = self.chatbot.chat(user_input)
                    responses.append(response)
            
            # Add a random acknowledgment
            acknowledgments = ["Yes, sir.", "Right away.", "Consider it done.", "Next, please.", "Affirmative."]
            random_ack = random.choice(acknowledgments)
            responses.append(random_ack)
            
            return "\n".join(responses) if responses else "I'm not sure how to help with that. Could you please rephrase?"
            
        except Exception as e:
            print(f"[red]❌ Error processing command: {e}[/red]")
            return f"I encountered an error: {str(e)}"
    
    def handle_voice_command(self, command: str):
        """
        Handle voice command
        
        Args:
            command (str): Voice command received
        """
        print(f"[green]🎤 Voice command: {command}[/green]")

        # Check for activation phrase
        if command.lower().startswith("jarvis"):
            acknowledgement = "Yes, what can I help you with?"
            print(f"[blue]🤖 Jarvis: {acknowledgement}[/blue]")
            if self.voice_available and hasattr(self, 'tts'):
                try:
                    self.tts.speak(acknowledgement)
                except Exception as e:
                    print(f"[yellow]⚠️ TTS Error: {e}[/yellow]")
            command = command[len("jarvis"):].strip() # Remove "Jarvis" from the command

        # Process the command
        response = self.process_command(command)
        
        # Print the response
        print(f"[blue]🤖 Jarvis: {response}[/blue]")
        
        # Speak the response if TTS is available
        if hasattr(self, 'tts'):
            try:
                # Limit speech to first 200 characters for better UX
                speech_text = response[:200] + "..." if len(response) > 200 else response
                self.tts.speak(speech_text)
            except Exception as e:
                print(f"[yellow]⚠️ TTS Error: {e}[/yellow]")
    
    def run_console_mode(self):
        """
        Run Jarvis in console/terminal mode
        """
        # Start voice recognition if available
        if self.voice_available:
            print("[cyan]🎧 Starting voice recognition...[/cyan]")
            voice_thread = self.stt.start_continuous_listening(
                callback=self.handle_voice_command,
                wake_word="jarvis",
                show_status=True
            )
        
        # Main console loop
        try:
            while self.running:
                user_input = input("\n💬 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("[green]🤖 Jarvis: Goodbye! Have a great day![/green]")
                    break
                
                elif user_input.lower() == 'help':
                    self.show_help()
                    continue
                
                elif user_input.lower() == 'gui':
                    print("[cyan]🖥️ Launching GUI mode...[/cyan]")
                    self.launch_gui()
                    continue
                
                elif user_input.lower() == 'voice on':
                    if not self.voice_available:
                        print("[red]❌ Voice recognition is not available[/red]")
                    else:
                        print("[green]✅ Voice recognition is already running[/green]")
                    continue
                
                elif user_input.lower() == 'voice off':
                    if self.voice_available and hasattr(self, 'stt'):
                        self.stt.stop_listening()
                        print("[yellow]🔇 Voice recognition stopped[/yellow]")
                    continue
                
                elif user_input.lower() == 'clear':
                    os.system('cls' if os.name == 'nt' else 'clear')
                    self.show_banner()
                    continue
                
                # Process regular commands
                print("[yellow]🔄 Processing...[/yellow]")
                self.speak_notification("Task started.")
                response = self.process_command(user_input)
                print(f"[blue]🤖 Jarvis: {response}[/blue]")
                self.speak_notification("Task completed.")
                
                # Speak response if TTS is available and response is short enough
                if self.voice_available and hasattr(self, 'tts') and len(response) < 300:
                    try:
                        self.tts.speak(response)
                    except Exception as e:
                        print(f"[yellow]⚠️ TTS Error: {e}[/yellow]")
        
        except KeyboardInterrupt:
            print("\n[yellow]🛑 Interrupted by user[/yellow]")
        
        except Exception as e:
            print(f"[red]❌ Fatal error: {e}[/red]")
        
        finally:
            self.cleanup()
    
    def show_help(self):
        """
        Show help information
        """
        help_text = """
🤖 JARVIS AI ASSISTANT - HELP
============================

📝 BASIC COMMANDS:
  • hello, hi                 - Greet Jarvis
  • what can you do          - Show capabilities
  • help                     - Show this help
  • exit, quit, bye          - Exit Jarvis
  • clear                    - Clear screen
  • gui                      - Launch GUI mode

🔍 SEARCH COMMANDS:
  • search for [topic]       - Web search
  • google [query]           - Google search
  • youtube [video]          - Play YouTube video
  • weather in [location]    - Get weather info
  • news about [topic]       - Get latest news
  • define [word]            - Get word definition

⚙️ AUTOMATION COMMANDS:
  • open [app name]          - Open application
  • close [app name]         - Close application
  • system info              - Show system information
  • volume up/down/mute      - Control volume
  • take screenshot          - Take a screenshot
  • list processes           - Show running processes

🎨 CREATIVE COMMANDS:
  • generate image [prompt]  - Generate AI image
  • list images              - Show generated images

🎤 VOICE COMMANDS:
  • voice on/off             - Toggle voice recognition
  • Say "Jarvis" followed by any command

💡 EXAMPLES:
  • "Hello Jarvis, how are you?"
  • "Search for Python programming tutorials"
  • "Open Chrome and play some music"
  • "Generate image of a sunset over mountains"
  • "What's the weather like today?"
  • "Set volume to 50 percent"

        """
        
        print(Panel(help_text, title="Help", border_style="green"))
    
    def launch_gui(self):
        """
        Launch GUI mode
        """
        try:
            # Stop console mode
            self.running = False
            
            # Stop voice recognition if running
            if self.voice_available and hasattr(self, 'stt'):
                self.stt.stop_listening()
            
            print("[cyan]🚀 Launching Jarvis GUI...[/cyan]")
            
            # Import and run GUI
            run_jarvis_gui(jarvis_app=self, chatbot=self.chatbot, stt=self.stt, tts=self.tts, search_engine=self.search_engine, automation=self.automation)
            
        except Exception as e:
            print(f"[red]❌ Error launching GUI: {e}[/red]")
            print("[yellow]📝 Continuing in console mode...[/yellow]")
            self.running = True
    
    def cleanup(self):
        """
        Cleanup resources before exit
        """
        print("[yellow]🧹 Cleaning up...[/yellow]")
        
        if self.voice_available and hasattr(self, 'stt'):
            self.stt.stop_listening()
        
        print("[green]✅ Cleanup completed[/green]")
        print("[cyan]👋 Thank you for using Jarvis AI Assistant![/cyan]")
    
    def run(self):
        """
        Main run method
        """
        if self.web_mode:
            self.run_web_mode()
        elif self.gui_mode:
            run_jarvis_gui(jarvis_app=self, chatbot=self.chatbot, stt=self.stt, tts=self.tts, search_engine=self.search_engine, automation=self.automation)
        else:
            self.run_console_mode()
    
    def run_web_mode(self):
        """
        Run Jarvis in web browser mode (Flask server)
        """
        try:
            print("[cyan]🌐 Starting Jarvis Web Server...[/cyan]")
            
            # Create and configure web app
            web_app = JarvisWebApp(
                chatbot=self.chatbot,
                search_engine=self.search_engine,
                automation=self.automation,
                image_generator=self.image_generator,
                tts=getattr(self, 'tts', None),
                stt=getattr(self, 'stt', None)
            )
            
            print("[green]🚀 Jarvis Web Server is starting![/green]")
            print("[cyan]📱 Open your browser and navigate to: http://localhost:5000[/cyan]")
            print("[yellow]⚠️ Press Ctrl+C to stop the server[/yellow]")
            
            # Run the web application with SocketIO
            web_app.run(
                host='0.0.0.0',  # Allow access from all network interfaces
                port=5000,
                debug=False  # Disable debug mode for production-like experience
            )
            
        except KeyboardInterrupt:
            print("\n[yellow]🛑 Web server stopped by user[/yellow]")
        
        except Exception as e:
            print(f"[red]❌ Error starting web server: {e}[/red]")
            print("[yellow]📝 Falling back to console mode...[/yellow]")
            self.web_mode = False
            self.run_console_mode()
        
        finally:
            self.cleanup()

def main():
    """
    Main entry point
    """
    parser = argparse.ArgumentParser(
        description="Jarvis AI Assistant - Your personal AI companion",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python Main.py                    # Start in console mode with voice
  python Main.py --no-voice         # Start in console mode without voice
  python Main.py --gui              # Start in GUI mode
  python Main.py --gui --no-voice   # Start in GUI mode without voice
  python Main.py --web              # Start in web browser mode
  python Main.py --web --no-voice   # Start in web mode without voice
        """
    )
    
    parser.add_argument(
        '--gui', 
        action='store_true', 
        help='Start in GUI mode instead of console mode'
    )
    
    parser.add_argument(
        '--no-voice', 
        action='store_true', 
        help='Disable voice recognition (text-only mode)'
    )
    
    parser.add_argument(
        '--web',
        action='store_true',
        help='Start in web browser mode (Flask server)'
    )
    
    parser.add_argument(
        '--version', 
        action='version', 
        version='Jarvis AI Assistant v1.0'
    )
    
    args = parser.parse_args()
    
    # Determine configuration
    voice_enabled = not args.no_voice
    gui_mode = args.gui
    web_mode = args.web
    
    # Check for mutually exclusive mode options
    mode_count = sum([gui_mode, web_mode])
    if mode_count > 1:
        print("[red]❌ Error: --gui and --web options are mutually exclusive[/red]")
        sys.exit(1)
    
    try:
        # Initialize and run Jarvis
        jarvis = JarvisMain(voice_enabled=voice_enabled, gui_mode=gui_mode, web_mode=web_mode)
        jarvis.run()
        
    except KeyboardInterrupt:
        print("\n[yellow]🛑 Jarvis interrupted by user[/yellow]")
    
    except Exception as e:
        print(f"[red]❌ Fatal error: {e}[/red]")
        sys.exit(1)

if __name__ == "__main__":
    main()
