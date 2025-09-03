#!/usr/bin/env python3
"""
Jarvis AI Assistant - Web Application
===================================

Flask web server for browser-based Jarvis interface.
"""

import sys
import os
import threading
import json
import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from rich import print

# Add backend path
sys.path.append(os.path.join(os.path.dirname(__file__), 'Backend'))

# Import Jarvis components
from Model import FirstLayerDMM
from Chatbot import JarvisChatbot
from TexToSpeech import TextToSpeech
from RealtimeSearchEngine import RealtimeSearchEngine
from Automation import JarvisAutomation
from ImageGeneration import JarvisImageGenerator

class JarvisWebApp:
    def __init__(self, chatbot=None, search_engine=None, automation=None, image_generator=None, tts=None, stt=None):
        """Initialize Jarvis Web Application"""
        self.app = Flask(__name__)
        self.app.config['SECRET_KEY'] = 'jarvis_ai_secret_key_2024'
        
        # Enable CORS for cross-origin requests
        CORS(self.app)
        
        # Initialize SocketIO for real-time communication
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        # Use provided components or initialize new ones
        if chatbot and search_engine and automation and image_generator:
            self.chatbot = chatbot
            self.search_engine = search_engine
            self.automation = automation
            self.image_generator = image_generator
            self.tts = tts
            self.stt = stt
            print("[green]🔗 Using shared Jarvis components![/green]")
        else:
            # Initialize Jarvis components
            self.init_jarvis_components()
        
        # Setup routes
        self.setup_routes()
        
        # Setup WebSocket events
        self.setup_websocket_events()
        
        print("[green]🌐 Jarvis Web Application initialized![/green]")
    
    def init_jarvis_components(self):
        """Initialize all Jarvis backend components"""
        try:
            print("[cyan]📡 Initializing Jarvis components for web...[/cyan]")
            
            self.chatbot = JarvisChatbot()
            print("[green]✅ Chatbot initialized[/green]")
            
            self.search_engine = RealtimeSearchEngine()
            print("[green]✅ Search engine initialized[/green]")
            
            self.automation = JarvisAutomation()
            print("[green]✅ Automation system initialized[/green]")
            
            self.image_generator = JarvisImageGenerator()
            print("[green]✅ Image generator initialized[/green]")
            
            # TTS for web (optional - browser can handle speech)
            try:
                self.tts = TextToSpeech()
                print("[green]✅ Text-to-speech initialized[/green]")
            except Exception as e:
                print(f"[yellow]⚠️ TTS not available: {e}[/yellow]")
                self.tts = None
            
            print("[green]🎉 All web components ready![/green]")
            
        except Exception as e:
            print(f"[red]❌ Error initializing components: {e}[/red]")
            raise
    
    def setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def index():
            """Main page"""
            return render_template('index.html')
        
        @self.app.route('/api/chat', methods=['POST'])
        def chat():
            """Chat API endpoint"""
            try:
                data = request.get_json()
                message = data.get('message', '')
                
                if not message:
                    return jsonify({'error': 'No message provided'}), 400
                
                # Process the message
                response = self.process_command(message)
                
                return jsonify({
                    'response': response,
                    'timestamp': datetime.datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/search', methods=['POST'])
        def search():
            """Search API endpoint"""
            try:
                data = request.get_json()
                query = data.get('query', '')
                search_type = data.get('type', 'google')
                
                if search_type == 'youtube':
                    result = self.search_engine.youtube_search(query)
                elif search_type == 'weather':
                    result = self.search_engine.get_weather_info(query)
                elif search_type == 'news':
                    result = self.search_engine.get_news(query)
                else:
                    result = self.search_engine.search_and_summarize(query)
                
                return jsonify({
                    'result': result,
                    'query': query,
                    'type': search_type,
                    'timestamp': datetime.datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/automation', methods=['POST'])
        def automation():
            """Automation API endpoint"""
            try:
                data = request.get_json()
                action = data.get('action', '')
                params = data.get('params', {})
                
                result = self.handle_automation(action, params)
                
                return jsonify({
                    'result': result,
                    'action': action,
                    'timestamp': datetime.datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/image/generate', methods=['POST'])
        def generate_image():
            """Image generation API endpoint"""
            try:
                data = request.get_json()
                prompt = data.get('prompt', '')
                service = data.get('service', 'auto')
                
                result = self.image_generator.generate_image(prompt, service)
                
                return jsonify({
                    'result': result,
                    'prompt': prompt,
                    'service': service,
                    'timestamp': datetime.datetime.now().isoformat()
                })
                
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/image/list')
        def list_images():
            """List generated images"""
            try:
                result = self.image_generator.list_generated_images()
                return jsonify({
                    'result': result,
                    'timestamp': datetime.datetime.now().isoformat()
                })
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/images/<filename>')
        def serve_image(filename):
            """Serve generated images"""
            try:
                return send_from_directory('generated_images', filename)
            except Exception as e:
                return jsonify({'error': str(e)}), 404
        
        @self.app.route('/api/system/info')
        def system_info():
            """Get system information"""
            try:
                info = self.automation.get_system_info()
                return jsonify({
                    'info': info,
                    'timestamp': datetime.datetime.now().isoformat()
                })
            except Exception as e:
                return jsonify({'error': str(e)}), 500
    
    def setup_websocket_events(self):
        """Setup WebSocket events for real-time communication"""
        
        @self.socketio.on('connect')
        def handle_connect():
            """Handle client connection"""
            print("[green]🔗 Client connected to WebSocket[/green]")
            emit('status', {'message': 'Connected to Jarvis!', 'timestamp': datetime.datetime.now().isoformat()})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """Handle client disconnection"""
            print("[yellow]🔌 Client disconnected from WebSocket[/yellow]")
        
        @self.socketio.on('chat_message')
        def handle_chat_message(data):
            """Handle real-time chat messages"""
            try:
                message = data.get('message', '')
                
                if message:
                    # Process the command
                    response = self.process_command(message)
                    
                    # Send response back to client
                    emit('chat_response', {
                        'response': response,
                        'original_message': message,
                        'timestamp': datetime.datetime.now().isoformat()
                    })
                
            except Exception as e:
                emit('error', {'message': str(e), 'timestamp': datetime.datetime.now().isoformat()})
        
        @self.socketio.on('voice_command')
        def handle_voice_command(data):
            """Handle voice commands from web interface"""
            try:
                command = data.get('command', '')
                
                if command:
                    response = self.process_command(command)
                    
                    emit('voice_response', {
                        'response': response,
                        'command': command,
                        'timestamp': datetime.datetime.now().isoformat()
                    })
                
            except Exception as e:
                emit('error', {'message': str(e), 'timestamp': datetime.datetime.now().isoformat()})
    
    def process_command(self, user_input: str) -> str:
        """Process user command using the decision-making model"""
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
                    reminder_text = intent.replace("reminder ", "")
                    response = self.automation.create_reminder(reminder_text, "upcoming")
                    responses.append(response)
                
                else:
                    # Default to general conversation
                    response = self.chatbot.chat(user_input)
                    responses.append(response)
            
            return "\n".join(responses) if responses else "I'm not sure how to help with that. Could you please rephrase?"
            
        except Exception as e:
            print(f"[red]❌ Error processing command: {e}[/red]")
            return f"I encountered an error: {str(e)}"
    
    def handle_automation(self, action: str, params: dict) -> str:
        """Handle automation requests"""
        try:
            if action == 'system_info':
                return self.automation.get_system_info()
            elif action == 'get_volume':
                return self.automation.get_volume()
            elif action == 'set_volume':
                level = params.get('level', 50)
                return self.automation.set_volume(level)
            elif action == 'mute':
                return self.automation.mute_volume()
            elif action == 'unmute':
                return self.automation.unmute_volume()
            elif action == 'open_app':
                app_name = params.get('app_name', '')
                return self.automation.open_application(app_name)
            elif action == 'close_app':
                app_name = params.get('app_name', '')
                return self.automation.close_application(app_name)
            elif action == 'processes':
                return self.automation.get_running_processes()
            elif action == 'screenshot':
                return self.automation.take_screenshot()
            else:
                return f"Unknown automation action: {action}"
                
        except Exception as e:
            return f"Automation error: {str(e)}"
    
    def get_app(self):
        """Get the Flask app instance"""
        return self.app
    
    def get_socketio(self):
        """Get the SocketIO instance"""
        return self.socketio
    
    def run(self, host='localhost', port=5000, debug=False):
        """Run the web application"""
        print(f"[green]🚀 Starting Jarvis Web Server...[/green]")
        print(f"[cyan]🌐 Open your browser and go to: http://{host}:{port}[/cyan]")
        print(f"[yellow]📱 Access from other devices: http://[your-ip]:{port}[/yellow]")
        print(f"[blue]🛑 Press Ctrl+C to stop the server[/blue]")
        
        self.socketio.run(self.app, host=host, port=port, debug=debug)

# Global app instance
jarvis_web = None

def create_app():
    """Create and configure the Flask app"""
    global jarvis_web
    jarvis_web = JarvisWebApp()
    return jarvis_web.app

if __name__ == '__main__':
    try:
        # Create templates and static directories
        os.makedirs('templates', exist_ok=True)
        os.makedirs('static/css', exist_ok=True)
        os.makedirs('static/js', exist_ok=True)
        os.makedirs('static/images', exist_ok=True)
        
        # Initialize and run the web app
        web_app = JarvisWebApp()
        web_app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\\n[yellow]🛑 Jarvis Web Server stopped[/yellow]")
    except Exception as e:
        print(f"[red]❌ Error starting web server: {e}[/red]")
