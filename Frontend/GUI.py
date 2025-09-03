import sys
import os
import threading
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
    QTextEdit, QLineEdit, QPushButton, QLabel, QWidget,
    QScrollArea, QFrame, QSplitter, QTabWidget, QListWidget,
    QMessageBox, QProgressBar, QStatusBar
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPixmap, QPalette, QColor
from rich.console import Console
from rich.text import Text
import datetime

# Import backend modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Backend'))
from Model import FirstLayerDMM
from Chatbot import JarvisChatbot
from TexToSpeech import TextToSpeech
from SpeechToText import SpeechToText
from RealtimeSearchEngine import RealtimeSearchEngine
from Automation import JarvisAutomation
from ImageGeneration import JarvisImageGenerator

class JarvisWorkerThread(QThread):
    """
    Worker thread for handling Jarvis operations without blocking GUI
    """
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, jarvis_main, command, command_type):
        super().__init__()
        self.jarvis_main = jarvis_main
        self.command = command
        self.command_type = command_type
    
    def run(self):
        try:
            response = self.jarvis_main.process_command(self.command, self.command_type)
            self.response_ready.emit(response)
        except Exception as e:
            self.error_occurred.emit(str(e))

class JarvisGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_jarvis_components()
        self.init_ui()
        self.setup_speech_recognition()
        
    def init_jarvis_components(self):
        """
        Initialize all Jarvis backend components
        """
        try:
            self.chatbot = JarvisChatbot()
            self.tts = TextToSpeech()
            self.search_engine = RealtimeSearchEngine()
            self.automation = JarvisAutomation()
            self.image_generator = JarvisImageGenerator()
            
            # Speech recognition will be initialized separately
            self.stt = None
            self.is_voice_enabled = False
            
            print("[green]✅ All Jarvis components initialized![/green]")
            
        except Exception as e:
            print(f"[red]❌ Error initializing Jarvis components: {e}[/red]")
            QMessageBox.critical(self, "Initialization Error", f"Failed to initialize Jarvis: {str(e)}")
    
    def init_ui(self):
        """
        Initialize the user interface
        """
        self.setWindowTitle("Jarvis AI Assistant")
        self.setGeometry(100, 100, 1200, 800)
        
        # Set dark theme
        self.setStyleSheet("""
            QMainWindow {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QTextEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Consolas', monospace;
                font-size: 12px;
            }
            QLineEdit {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #444444;
                border-radius: 5px;
                padding: 8px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #0d7377;
                color: #ffffff;
                border: none;
                border-radius: 5px;
                padding: 8px 16px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #14a085;
            }
            QPushButton:pressed {
                background-color: #0a5d61;
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
            }
            QTabWidget::pane {
                border: 1px solid #444444;
                background-color: #1e1e1e;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #ffffff;
                padding: 8px 16px;
                margin: 2px;
            }
            QTabBar::tab:selected {
                background-color: #0d7377;
            }
        """)
        
        # Create central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Create main layout
        main_layout = QVBoxLayout(central_widget)
        
        # Create header
        header_layout = QHBoxLayout()
        title_label = QLabel("🤖 JARVIS AI Assistant")
        title_label.setFont(QFont("Arial", 18, QFont.Bold))
        title_label.setStyleSheet("color: #0d7377; margin: 10px;")
        
        status_label = QLabel("Status: Ready")
        status_label.setStyleSheet("color: #00ff00; margin: 10px;")
        self.status_label = status_label
        
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(status_label)
        
        main_layout.addLayout(header_layout)
        
        # Create tab widget
        self.tab_widget = QTabWidget()
        
        # Chat Tab
        self.create_chat_tab()
        
        # Voice Tab
        self.create_voice_tab()
        
        # Automation Tab
        self.create_automation_tab()
        
        # Image Generation Tab
        self.create_image_tab()
        
        main_layout.addWidget(self.tab_widget)
        
        # Create status bar
        self.statusBar().showMessage("Jarvis AI Assistant Ready")
        self.statusBar().setStyleSheet("background-color: #2d2d2d; color: #ffffff;")
    
    def create_chat_tab(self):
        """
        Create the chat interface tab
        """
        chat_widget = QWidget()
        chat_layout = QVBoxLayout(chat_widget)
        
        # Chat display area
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setMinimumHeight(400)
        
        # Add welcome message
        welcome_msg = "🤖 Welcome to Jarvis AI Assistant!\n"
        welcome_msg += "You can type your questions or commands below.\n"
        welcome_msg += "Examples: 'Hello Jarvis', 'What's the weather?', 'Open Chrome'\n\n"
        self.chat_display.setPlainText(welcome_msg)
        
        chat_layout.addWidget(self.chat_display)
        
        # Input area
        input_layout = QHBoxLayout()
        
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Type your message to Jarvis...")
        self.chat_input.returnPressed.connect(self.send_chat_message)
        
        send_button = QPushButton("Send")
        send_button.clicked.connect(self.send_chat_message)
        
        clear_button = QPushButton("Clear Chat")
        clear_button.clicked.connect(self.clear_chat)
        
        input_layout.addWidget(self.chat_input)
        input_layout.addWidget(send_button)
        input_layout.addWidget(clear_button)
        
        chat_layout.addLayout(input_layout)
        
        self.tab_widget.addTab(chat_widget, "💬 Chat")
    
    def create_voice_tab(self):
        """
        Create the voice interface tab
        """
        voice_widget = QWidget()
        voice_layout = QVBoxLayout(voice_widget)
        
        # Voice status
        self.voice_status = QLabel("🎤 Voice Recognition: Disabled")
        self.voice_status.setStyleSheet("font-size: 16px; margin: 10px;")
        voice_layout.addWidget(self.voice_status)
        
        # Voice controls
        voice_controls = QHBoxLayout()
        
        self.voice_toggle_btn = QPushButton("Enable Voice Recognition")
        self.voice_toggle_btn.clicked.connect(self.toggle_voice_recognition)
        
        self.test_mic_btn = QPushButton("Test Microphone")
        self.test_mic_btn.clicked.connect(self.test_microphone)
        
        voice_test_btn = QPushButton("Test Voice")
        voice_test_btn.clicked.connect(self.test_voice)
        
        voice_controls.addWidget(self.voice_toggle_btn)
        voice_controls.addWidget(self.test_mic_btn)
        voice_controls.addWidget(voice_test_btn)
        
        voice_layout.addLayout(voice_controls)
        
        # Voice log
        voice_log_label = QLabel("Voice Activity Log:")
        voice_layout.addWidget(voice_log_label)
        
        self.voice_log = QTextEdit()
        self.voice_log.setReadOnly(True)
        self.voice_log.setMaximumHeight(300)
        voice_layout.addWidget(self.voice_log)
        
        voice_layout.addStretch()
        
        self.tab_widget.addTab(voice_widget, "🎤 Voice")
    
    def create_automation_tab(self):
        """
        Create the automation interface tab
        """
        auto_widget = QWidget()
        auto_layout = QVBoxLayout(auto_widget)
        
        # Quick automation buttons
        quick_controls = QHBoxLayout()
        
        system_info_btn = QPushButton("System Info")
        system_info_btn.clicked.connect(lambda: self.run_automation("system info"))
        
        volume_btn = QPushButton("Volume Control")
        volume_btn.clicked.connect(lambda: self.show_volume_controls())
        
        processes_btn = QPushButton("Running Processes")
        processes_btn.clicked.connect(lambda: self.run_automation("processes"))
        
        quick_controls.addWidget(system_info_btn)
        quick_controls.addWidget(volume_btn)
        quick_controls.addWidget(processes_btn)
        
        auto_layout.addLayout(quick_controls)
        
        # Automation log
        auto_log_label = QLabel("Automation Log:")
        auto_layout.addWidget(auto_log_label)
        
        self.automation_log = QTextEdit()
        self.automation_log.setReadOnly(True)
        auto_layout.addWidget(self.automation_log)
        
        self.tab_widget.addTab(auto_widget, "⚙️ Automation")
    
    def create_image_tab(self):
        """
        Create the image generation tab
        """
        image_widget = QWidget()
        image_layout = QVBoxLayout(image_widget)
        
        # Image generation controls
        gen_layout = QHBoxLayout()
        
        self.image_prompt = QLineEdit()
        self.image_prompt.setPlaceholderText("Enter image description...")
        
        generate_btn = QPushButton("Generate Image")
        generate_btn.clicked.connect(self.generate_image)
        
        list_images_btn = QPushButton("List Images")
        list_images_btn.clicked.connect(self.list_images)
        
        gen_layout.addWidget(QLabel("Prompt:"))
        gen_layout.addWidget(self.image_prompt)
        gen_layout.addWidget(generate_btn)
        gen_layout.addWidget(list_images_btn)
        
        image_layout.addLayout(gen_layout)
        
        # Image log
        image_log_label = QLabel("Image Generation Log:")
        image_layout.addWidget(image_log_label)
        
        self.image_log = QTextEdit()
        self.image_log.setReadOnly(True)
        image_layout.addWidget(self.image_log)
        
        self.tab_widget.addTab(image_widget, "🎨 Images")
    
    def setup_speech_recognition(self):
        """
        Setup speech recognition in a separate thread
        """
        def init_stt():
            try:
                self.stt = SpeechToText()
                self.update_voice_status("Voice recognition initialized")
            except Exception as e:
                self.update_voice_status(f"Voice recognition failed: {str(e)}")
        
        # Initialize in background to avoid blocking GUI
        threading.Thread(target=init_stt, daemon=True).start()
    
    def send_chat_message(self):
        """
        Send a chat message to Jarvis
        """
        message = self.chat_input.text().strip()
        if not message:
            return
        
        # Clear input
        self.chat_input.clear()
        
        # Add user message to chat
        self.add_to_chat(f"You: {message}", "user")
        
        # Update status
        self.status_label.setText("Status: Processing...")
        self.status_label.setStyleSheet("color: #ffff00; margin: 10px;")
        
        # Process command in background
        self.process_user_input(message)
    
    def process_user_input(self, message: str):
        """
        Process user input and generate response
        """
        def process():
            try:
                # Use decision-making model to classify intent
                intents = FirstLayerDMM(message)
                
                response = ""
                
                for intent in intents:
                    if intent.startswith("general"):
                        query = intent.replace("general ", "")
                        response += self.chatbot.chat(query) + "\n"
                    
                    elif intent.startswith("realtime"):
                        query = intent.replace("realtime ", "")
                        response += self.search_engine.search_and_summarize(query) + "\n"
                    
                    elif intent.startswith("open"):
                        app_name = intent.replace("open ", "")
                        response += self.automation.open_application(app_name) + "\n"
                    
                    elif intent.startswith("close"):
                        app_name = intent.replace("close ", "")
                        response += self.automation.close_application(app_name) + "\n"
                    
                    elif intent.startswith("volume"):
                        response += self.automation.get_volume() + "\n"
                    
                    elif intent.startswith("system"):
                        response += self.automation.get_system_info() + "\n"
                    
                    elif intent.startswith("generate image"):
                        prompt = intent.replace("generate image ", "")
                        response += self.image_generator.generate_image(prompt) + "\n"
                    
                    elif intent.startswith("youtube search"):
                        query = intent.replace("youtube search ", "")
                        response += self.search_engine.youtube_search(query) + "\n"
                    
                    elif intent.startswith("google search"):
                        query = intent.replace("google search ", "")
                        response += self.search_engine.search_and_summarize(query) + "\n"
                    
                    else:
                        # Default to general chat
                        response += self.chatbot.chat(message) + "\n"
                
                # Update GUI in main thread
                self.update_chat_response(response.strip())
                
            except Exception as e:
                error_msg = f"Error processing command: {str(e)}"
                self.update_chat_response(error_msg)
        
        # Run in background thread
        threading.Thread(target=process, daemon=True).start()
    
    def update_chat_response(self, response: str):
        """
        Update chat with Jarvis response (called from worker thread)
        """
        # This needs to be called from main thread
        QTimer.singleShot(0, lambda: self.add_to_chat(f"Jarvis: {response}", "jarvis"))
        QTimer.singleShot(0, lambda: self.status_label.setText("Status: Ready"))
        QTimer.singleShot(0, lambda: self.status_label.setStyleSheet("color: #00ff00; margin: 10px;"))
    
    def add_to_chat(self, message: str, sender: str):
        """
        Add message to chat display
        """
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        if sender == "user":
            formatted_msg = f"[{timestamp}] {message}"
        else:
            formatted_msg = f"[{timestamp}] {message}"
        
        self.chat_display.append(formatted_msg)
        self.chat_display.append("")  # Add empty line for readability
        
        # Auto-scroll to bottom
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clear_chat(self):
        """
        Clear the chat display
        """
        self.chat_display.clear()
        self.chatbot.clear_history()
        self.add_to_chat("Chat cleared. Hello again!", "jarvis")
    
    def toggle_voice_recognition(self):
        """
        Toggle voice recognition on/off
        """
        if not self.stt:
            QMessageBox.warning(self, "Voice Recognition", "Voice recognition is not initialized yet. Please wait a moment and try again.")
            return
        
        if not self.is_voice_enabled:
            # Start voice recognition
            try:
                self.voice_thread = self.stt.start_continuous_listening(
                    callback=self.handle_voice_command,
                    wake_word="jarvis",
                    show_status=False
                )
                self.is_voice_enabled = True
                self.voice_toggle_btn.setText("Disable Voice Recognition")
                self.voice_status.setText("🎤 Voice Recognition: Listening for 'Jarvis'...")
                self.voice_status.setStyleSheet("color: #00ff00; font-size: 16px; margin: 10px;")
                
                self.update_voice_log("Voice recognition started. Say 'Jarvis' followed by your command.")
                
            except Exception as e:
                QMessageBox.critical(self, "Voice Error", f"Failed to start voice recognition: {str(e)}")
        else:
            # Stop voice recognition
            self.stt.stop_listening()
            self.is_voice_enabled = False
            self.voice_toggle_btn.setText("Enable Voice Recognition")
            self.voice_status.setText("🎤 Voice Recognition: Disabled")
            self.voice_status.setStyleSheet("color: #ff0000; font-size: 16px; margin: 10px;")
            
            self.update_voice_log("Voice recognition stopped.")
    
    def handle_voice_command(self, command: str):
        """
        Handle voice command
        """
        self.update_voice_log(f"Voice command received: {command}")
        
        # Process the command as if it was typed
        QTimer.singleShot(0, lambda: self.add_to_chat(f"🎤 Voice: {command}", "user"))
        QTimer.singleShot(100, lambda: self.process_user_input(command))
    
    def update_voice_log(self, message: str):
        """
        Update voice activity log
        """
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        
        def update_log():
            self.voice_log.append(log_message)
            scrollbar = self.voice_log.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())
        
        QTimer.singleShot(0, update_log)
    
    def test_microphone(self):
        """
        Test microphone functionality
        """
        if not self.stt:
            QMessageBox.warning(self, "Microphone Test", "Voice recognition is not initialized yet.")
            return
        
        def test():
            result = self.stt.test_microphone()
            status = "✅ Microphone working!" if result else "❌ Microphone test failed"
            QTimer.singleShot(0, lambda: self.update_voice_log(f"Microphone test: {status}"))
        
        threading.Thread(target=test, daemon=True).start()
    
    def test_voice(self):
        """
        Test text-to-speech
        """
        def speak():
            try:
                self.tts.speak("Hello! This is a voice test. I am Jarvis, your AI assistant.")
                QTimer.singleShot(0, lambda: self.update_voice_log("✅ Voice test completed"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.update_voice_log(f"❌ Voice test failed: {str(e)}"))
        
        threading.Thread(target=speak, daemon=True).start()
    
    def run_automation(self, task: str):
        """
        Run automation task
        """
        def execute():
            try:
                if task == "system info":
                    result = self.automation.get_system_info()
                elif task == "processes":
                    result = self.automation.get_running_processes()
                else:
                    result = f"Unknown automation task: {task}"
                
                QTimer.singleShot(0, lambda: self.update_automation_log(result))
                
            except Exception as e:
                error_msg = f"Automation error: {str(e)}"
                QTimer.singleShot(0, lambda: self.update_automation_log(error_msg))
        
        threading.Thread(target=execute, daemon=True).start()
    
    def update_automation_log(self, message: str):
        """
        Update automation log
        """
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.automation_log.append(log_message)
        scrollbar = self.automation_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def show_volume_controls(self):
        """
        Show volume control dialog
        """
        try:
            current_volume = self.automation.get_volume()
            self.update_automation_log(current_volume)
            
            # Simple volume controls
            msg = QMessageBox()
            msg.setWindowTitle("Volume Control")
            msg.setText("Choose volume action:")
            msg.addButton("Mute", QMessageBox.ActionRole)
            msg.addButton("Unmute", QMessageBox.ActionRole)
            msg.addButton("Set to 50%", QMessageBox.ActionRole)
            msg.addButton("Set to 100%", QMessageBox.ActionRole)
            msg.addButton("Cancel", QMessageBox.RejectRole)
            
            result = msg.exec_()
            
            if result == 0:  # Mute
                response = self.automation.mute_volume()
            elif result == 1:  # Unmute
                response = self.automation.unmute_volume()
            elif result == 2:  # 50%
                response = self.automation.set_volume(50)
            elif result == 3:  # 100%
                response = self.automation.set_volume(100)
            else:
                return
            
            self.update_automation_log(response)
            
        except Exception as e:
            QMessageBox.critical(self, "Volume Error", f"Volume control error: {str(e)}")
    
    def generate_image(self):
        """
        Generate an image from prompt
        """
        prompt = self.image_prompt.text().strip()
        if not prompt:
            QMessageBox.warning(self, "Image Generation", "Please enter an image description.")
            return
        
        self.image_prompt.clear()
        
        def generate():
            try:
                result = self.image_generator.generate_image(prompt)
                QTimer.singleShot(0, lambda: self.update_image_log(f"Generated: {prompt}\nResult: {result}"))
            except Exception as e:
                error_msg = f"Image generation error: {str(e)}"
                QTimer.singleShot(0, lambda: self.update_image_log(error_msg))
        
        threading.Thread(target=generate, daemon=True).start()
        self.update_image_log(f"Generating image for: {prompt}...")
    
    def list_images(self):
        """
        List generated images
        """
        def list_imgs():
            try:
                result = self.image_generator.list_generated_images()
                QTimer.singleShot(0, lambda: self.update_image_log(result))
            except Exception as e:
                error_msg = f"Error listing images: {str(e)}"
                QTimer.singleShot(0, lambda: self.update_image_log(error_msg))
        
        threading.Thread(target=list_imgs, daemon=True).start()
    
    def update_image_log(self, message: str):
        """
        Update image generation log
        """
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.image_log.append(log_message)
        scrollbar = self.image_log.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def closeEvent(self, event):
        """
        Handle application close event
        """
        if self.is_voice_enabled and self.stt:
            self.stt.stop_listening()
        
        event.accept()

def run_jarvis_gui():
    """
    Run the Jarvis GUI application
    """
    app = QApplication(sys.argv)
    
    # Set application properties
    app.setApplicationName("Jarvis AI Assistant")
    app.setApplicationVersion("1.0")
    
    # Create and show main window
    window = JarvisGUI()
    window.show()
    
    # Run application
    sys.exit(app.exec_())

if __name__ == "__main__":
    run_jarvis_gui()
