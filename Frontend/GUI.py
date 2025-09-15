import sys, os, threading, datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QTextEdit,
    QLineEdit, QPushButton, QLabel, QWidget, QTabWidget, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor

# ---------- Import your backend modules ----------
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'Backend'))
from Model import FirstLayerDMM
from Chatbot import JarvisChatbot
from TexToSpeech import TextToSpeech
from SpeechToText import SpeechToText
from RealtimeSearchEngine import RealtimeSearchEngine
from Automation import JarvisAutomation


class JarvisGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_jarvis_components()
        self.init_ui()
        self.setup_speech_recognition()

    # ---------------- Backend Init ----------------
    def init_jarvis_components(self):
        try:
            self.chatbot = JarvisChatbot()
            self.tts = TextToSpeech()
            self.search_engine = RealtimeSearchEngine()
            self.automation = JarvisAutomation()
    
            self.stt = None
            self.is_voice_enabled = False
        except Exception as e:
            QMessageBox.critical(self, "Initialization Error", f"Failed to initialize Jarvis: {str(e)}")

    # ---------------- Modern UI ----------------
    def init_ui(self):
        self.setWindowTitle("Jarvis AI Assistant")
        self.setGeometry(100, 100, 1200, 800)

        # Global dark/gradient theme
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f2027, stop:0.5 #203a43, stop:1 #2c5364
                );
                color: #E0E0E0;
            }
            QTextEdit, QLineEdit {
                background: rgba(255,255,255,0.06);
                border: 1px solid rgba(255,255,255,0.1);
                border-radius: 12px;
                color: #E0E0E0;
                font-size: 14px;
                padding: 8px;
            }
            QPushButton {
                background-color: #00C9FF;
                color: #000;
                border-radius: 12px;
                font-weight: bold;
                padding: 10px 18px;
            }
            QPushButton:hover {
                background-color: #92FE9D;
            }
            QLabel {
                color: #E0E0E0;
            }
            QTabWidget::pane {
                border: none;
            }
            QTabBar::tab {
                background: rgba(255,255,255,0.08);
                color: #E0E0E0;
                padding: 10px 20px;
                border-radius: 10px;
                margin: 3px;
            }
            QTabBar::tab:selected {
                background-color: #00C9FF;
                color: #000;
            }
        """)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # ----- Header -----
        header = QHBoxLayout()
        title = QLabel("🤖 JARVIS – AI Assistant")
        title.setFont(QFont("Segoe UI", 20, QFont.Bold))
        glow = QGraphicsDropShadowEffect()
        glow.setColor(QColor("#00C9FF"))
        glow.setBlurRadius(40)
        glow.setOffset(0,0)
        title.setGraphicsEffect(glow)

        self.status_label = QLabel("Status: Ready")
        self.status_label.setFont(QFont("Segoe UI", 12))
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.status_label)
        main_layout.addLayout(header)

        # ----- Tabs -----
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        self.create_chat_tab()
        self.create_voice_tab()
        self.create_automation_tab()
        self.create_image_tab()

    # ---------------- Tabs ----------------
    def create_chat_tab(self):
        tab = QWidget(); lay = QVBoxLayout(tab)

        self.chat_display = QTextEdit(readOnly=True)
        self.chat_display.setMinimumHeight(400)
        self.chat_display.setPlainText("🤖 Welcome to Jarvis AI!\nAsk me anything…\n")
        lay.addWidget(self.chat_display)

        # Glowing circle center piece
        self.circle = QLabel("Hello, I'm Jarvis")
        self.circle.setAlignment(Qt.AlignCenter)
        self.circle.setFixedSize(220,220)
        self.circle.setStyleSheet("""
            QLabel {
                background: qradialgradient(
                    cx:0.5, cy:0.5, radius:0.5,
                    stop:0 rgba(0,201,255,0.8),
                    stop:1 rgba(0,0,0,0)
                );
                border-radius: 110px;
                color: #fff;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setColor(QColor("#00C9FF"))
        shadow.setBlurRadius(60)
        shadow.setOffset(0,0)
        self.circle.setGraphicsEffect(shadow)
        lay.addWidget(self.circle, alignment=Qt.AlignCenter)

        # Input row
        row = QHBoxLayout()
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Type your message…")
        self.chat_input.returnPressed.connect(self.send_chat_message)
        send_btn = QPushButton("Send")
        send_btn.clicked.connect(self.send_chat_message)
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(lambda: self.chat_display.clear())
        row.addWidget(self.chat_input)
        row.addWidget(send_btn)
        row.addWidget(clear_btn)
        lay.addLayout(row)

        self.tabs.addTab(tab, "💬 Chat")

    def create_voice_tab(self):
        tab = QWidget(); lay = QVBoxLayout(tab)
        self.voice_status = QLabel("🎤 Voice Recognition: Disabled")
        lay.addWidget(self.voice_status)
        self.voice_toggle_btn = QPushButton("Enable Voice")
        self.voice_toggle_btn.clicked.connect(self.toggle_voice)
        lay.addWidget(self.voice_toggle_btn)
        self.voice_log = QTextEdit(readOnly=True)
        lay.addWidget(self.voice_log)
        self.tabs.addTab(tab, "🎤 Voice")

    def create_automation_tab(self):
        tab = QWidget(); lay = QVBoxLayout(tab)
        self.auto_log = QTextEdit(readOnly=True)
        lay.addWidget(self.auto_log)
        btn_sys = QPushButton("Show System Info")
        btn_sys.clicked.connect(lambda: self.run_automation("system info"))
        lay.addWidget(btn_sys)
        self.tabs.addTab(tab, "⚙️ Automation")

    def create_image_tab(self):
        tab = QWidget(); lay = QVBoxLayout(tab)
        self.image_log = QTextEdit(readOnly=True)
        lay.addWidget(self.image_log)
        self.tabs.addTab(tab, "🎨 Images")

    # ---------------- Logic ----------------
    def send_chat_message(self):
        msg = self.chat_input.text().strip()
        if not msg: return
        self.chat_input.clear()
        self.add_to_chat(f"You: {msg}")
        threading.Thread(target=self.process_user_input, args=(msg,), daemon=True).start()

    def process_user_input(self, message):
        print(f"[DEBUG] User input received in GUI: {message}")
        try:
            intents = FirstLayerDMM(message)
            print(f"[DEBUG] Intents from FirstLayerDMM in GUI: {intents}")
            resp = ""
            for intent in intents:
                if intent.startswith("open "):
                    resp += self.automation.open_application(intent[5:]) + "\n"
                elif intent.startswith("close "):
                    resp += self.automation.close_application(intent[6:]) + "\n"
                else:
                    resp += self.chatbot.chat(message) + "\n"
            
            QTimer.singleShot(0, lambda: self.add_to_chat("Jarvis: " + resp.strip()))
        except Exception as e:
            QTimer.singleShot(0, lambda: self.add_to_chat("Error: " + str(e)))

    def add_to_chat(self, text):
        print(f"[DEBUG] add_to_chat called with text: {text}")
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_display.append(f"<div style=\"color: {color};\"><b>You:</b> {message}</div>")
        # print(f"[DEBUG] Text appended to chat_display: {message}") # Revert this debug line
        self.chat_input.clear()
        QTimer.singleShot(100, lambda: self.process_chatbot_response(message))
        # self.chat_display.verticalScrollBar().setValue(
        #     self.chat_display.verticalScrollBar().maximum())

    # -------- Voice Control (placeholder) --------
    def setup_speech_recognition(self):
        def init():
            try:
                self.stt = SpeechToText()
                self.update_voice_log("Voice engine ready.")
            except Exception as e:
                self.update_voice_log(f"Init failed: {e}")
        threading.Thread(target=init, daemon=True).start()

    def toggle_voice(self):
        if not self.stt:
            QMessageBox.warning(self, "Voice", "Speech engine not ready yet.")
            return
        if not self.is_voice_enabled:
            self.stt.start_continuous_listening(
                callback=self.handle_voice_command,
                wake_word="jarvis", show_status=False
            )
            self.is_voice_enabled = True
            self.voice_toggle_btn.setText("Disable Voice")
            self.voice_status.setText("🎤 Voice: Listening…")
            self.update_voice_log("Listening started.")
        else:
            self.stt.stop_listening()
            self.is_voice_enabled = False
            self.voice_toggle_btn.setText("Enable Voice")
            self.voice_status.setText("🎤 Voice: Disabled")
            self.update_voice_log("Listening stopped.")

    def handle_voice_command(self, cmd):
        self.update_voice_log(f"Heard: {cmd}")
        QTimer.singleShot(0, lambda: self.process_user_input(cmd))

    def update_voice_log(self, msg):
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.voice_log.append(f"[{ts}] {msg}")
        self.voice_log.verticalScrollBar().setValue(
            self.voice_log.verticalScrollBar().maximum())

    def run_automation(self, task):
        def work():
            try:
                result = self.automation.get_system_info() if task=="system info" else "Unknown"
                QTimer.singleShot(0, lambda: self.auto_log.append(result))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.auto_log.append(str(e)))
        threading.Thread(target=work, daemon=True).start()

    def closeEvent(self, event):
        if self.is_voice_enabled and self.stt:
            self.stt.stop_listening()
        event.accept()

# ---------------- Run ----------------
def run_jarvis_gui(jarvis_app, chatbot, stt, tts, search_engine, automation):
    app = QApplication(sys.argv)
    app.setApplicationName("Jarvis AI Assistant")
    window = JarvisGUI()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    run_jarvis_gui()