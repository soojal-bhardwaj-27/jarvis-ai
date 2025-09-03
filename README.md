# 🤖 Jarvis AI Assistant

A comprehensive AI assistant inspired by Tony Stark's Jarvis, built with Python. This project features voice recognition, text-to-speech, web search, automation, image generation, and a beautiful GUI interface.

## ✨ Features

### 🧠 Core AI Capabilities
- **Intelligent Decision Making**: Advanced intent classification using Cohere API
- **Natural Conversation**: Context-aware chatbot with personality
- **Voice Recognition**: Wake word activation with "Jarvis"
- **Text-to-Speech**: Natural voice synthesis using Edge TTS

### 🔍 Search & Information
- **Real-time Web Search**: Google search integration
- **YouTube Integration**: Search and play videos
- **Weather Information**: Get weather updates
- **News Updates**: Latest news on any topic
- **Definition Lookup**: Word definitions and explanations

### ⚙️ System Automation
- **Application Control**: Open/close applications
- **Volume Management**: Control system volume
- **System Information**: CPU, memory, disk usage
- **Process Management**: View running processes
- **File Search**: Find files on your system
- **Screenshots**: Capture screen images

### 🎨 Creative Features
- **AI Image Generation**: Create images from text descriptions
- **Multiple AI Services**: Support for DALL-E, Stability AI, Hugging Face
- **Image Management**: View, organize, and manage generated images

### 🖥️ User Interfaces
- **Modern GUI**: Beautiful PyQt5 interface with dark theme
- **Console Mode**: Terminal-based interaction
- **Voice Control**: Hands-free operation
- **Multi-tab Interface**: Organized feature access

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (for voice and volume control)
- Microphone (for voice features)
- Internet connection

### Installation

1. **Clone or download this project**
2. **Install dependencies**:
   ```bash
   pip install -r Requirements.txt
   ```

3. **Set up your API key**:
   - Your Cohere API key is already configured in `.env`
   - Optionally add other API keys for enhanced features:
     ```
     OPENAI_API_KEY=your_openai_key_here
     HUGGINGFACE_API_KEY=your_huggingface_key_here
     STABILITY_API_KEY=your_stability_ai_key_here
     ```

4. **Test the installation**:
   ```bash
   python test_jarvis.py
   ```

### Running Jarvis

#### Option 1: GUI Mode (Recommended)
```bash
python Main.py --gui
```

#### Option 2: Console Mode with Voice
```bash
python Main.py
```

#### Option 3: Text-Only Mode
```bash
python Main.py --no-voice
```

## 🎯 Usage Examples

### Basic Commands
```
"Hello Jarvis, how are you?"
"What can you do?"
"What time is it?"
```

### Search Commands
```
"Search for Python programming tutorials"
"What's the weather in New York?"
"Show me news about technology"
"Define artificial intelligence"
"Play relaxing music on YouTube"
```

### Automation Commands
```
"Open Chrome"
"Close Notepad"
"Show system information"
"Set volume to 50 percent"
"Take a screenshot"
"List running processes"
```

### Creative Commands
```
"Generate image of a sunset over mountains"
"Create a picture of a cute robot"
"List my generated images"
```

### Voice Commands
```
Say "Jarvis" followed by any command:
"Jarvis, open calculator"
"Jarvis, what's the weather today?"
"Jarvis, generate image of a cat"
```

## 📁 Project Structure

```
Jarvis Ai/
├── Main.py                 # Main application orchestrator
├── Requirements.txt        # Python dependencies
├── .env                   # Environment variables (API keys)
├── test_jarvis.py         # Component testing script
├── README.md              # This documentation
├── Backend/               # Core functionality modules
│   ├── Model.py           # Decision-making AI model
│   ├── Chatbot.py         # Conversational AI
│   ├── TexToSpeech.py     # Text-to-speech synthesis
│   ├── SpeechToText.py    # Voice recognition
│   ├── RealtimeSearchEngine.py  # Web search capabilities
│   ├── Automation.py      # System automation
│   └── ImageGeneration.py # AI image generation
├── Frontend/              # User interface
│   └── GUI.py             # PyQt5 graphical interface
└── generated_images/      # Folder for AI-generated images
```

## 🛠️ Technical Details

### Core Technologies
- **AI Model**: Cohere Command-R-Plus for decision making and chat
- **Voice Recognition**: Google Speech Recognition API
- **Text-to-Speech**: Microsoft Edge TTS
- **GUI Framework**: PyQt5 with custom dark theme
- **Web Scraping**: BeautifulSoup4 and requests
- **Image Processing**: Pillow (PIL)
- **System Control**: psutil, pycaw for Windows

### Architecture
1. **Decision Making Layer**: Classifies user intents using AI
2. **Processing Layer**: Routes commands to appropriate modules
3. **Execution Layer**: Performs actions and generates responses
4. **Interface Layer**: Presents results via GUI or console

### API Integration
- **Cohere**: Primary AI for conversation and decision making
- **OpenAI DALL-E**: Professional image generation (optional)
- **Stability AI**: High-quality image generation (optional)
- **Hugging Face**: Free image generation models (optional)
- **Google**: Web search and speech recognition

## 🔧 Configuration

### Environment Variables
Add these to your `.env` file for enhanced functionality:

```env
# Required (already configured)
CohereAPIkey=your_cohere_api_key

# Optional enhancements
OPENAI_API_KEY=your_openai_key
HUGGINGFACE_API_KEY=your_huggingface_key
STABILITY_API_KEY=your_stability_ai_key
GOOGLE_API_KEY=your_google_api_key
```

### Voice Settings
- **Wake Word**: "Jarvis" (customizable)
- **Timeout**: 5 seconds for speech detection
- **Language**: English (default, expandable)

### GUI Customization
- **Theme**: Dark mode (customizable in GUI.py)
- **Colors**: Cyan accent colors
- **Fonts**: Consolas for code, Arial for UI

## 🎵 Voice Commands

### Activation
Say **"Jarvis"** followed by your command:

### Examples
- **"Jarvis, good morning"** - General greeting
- **"Jarvis, open Chrome"** - Application control
- **"Jarvis, search for AI news"** - Web search
- **"Jarvis, set volume to 70"** - System control
- **"Jarvis, generate image of a robot"** - Creative tasks

## 🖼️ Image Generation

Jarvis supports multiple image generation services:

1. **Automatic Selection**: Tries DALL-E, then Stability AI, then creates placeholder
2. **DALL-E**: High-quality images (requires OpenAI API key)
3. **Stability AI**: Professional-grade images (requires Stability API key)
4. **Hugging Face**: Free models (requires HF API key)
5. **Placeholder**: Local generation for testing

Images are saved in the `generated_images/` folder.

## 🛡️ Security Features

- **API Key Protection**: Secure environment variable storage
- **Input Validation**: Prevents harmful commands
- **Error Handling**: Graceful failure recovery
- **Resource Management**: Proper cleanup on exit

## 🐛 Troubleshooting

### Common Issues

#### "No module named 'Backend'"
```bash
# Make sure you're in the project directory
cd "C:\Users\Sooja\OneDrive\Desktop\Jarvis Ai"
python Main.py
```

#### Voice Recognition Not Working
1. Check microphone permissions
2. Test microphone: `python Backend/SpeechToText.py`
3. Install missing audio dependencies

#### Volume Control Not Working
```bash
pip install pycaw
```

#### Image Generation Issues
- For placeholder images: Ensure PIL is installed
- For AI images: Add appropriate API keys to `.env`

### Performance Tips
- Use `--no-voice` for faster startup
- Clear chat history periodically
- Limit search results for better performance

## 📋 Command Reference

### System Commands
- `help` - Show help information
- `exit`, `quit`, `bye` - Exit Jarvis
- `clear` - Clear screen (console mode)
- `gui` - Switch to GUI mode
- `voice on/off` - Toggle voice recognition

### Search Commands
- `search for [topic]` - Web search
- `google [query]` - Google search
- `youtube [video]` - Play YouTube video
- `weather in [location]` - Weather information
- `news about [topic]` - Latest news
- `define [word]` - Word definition

### Automation Commands
- `open [app]` - Open application
- `close [app]` - Close application
- `system info` - System information
- `volume [up/down/mute]` - Volume control
- `take screenshot` - Capture screen
- `list processes` - Running processes

### Creative Commands
- `generate image [description]` - Create AI image
- `list images` - Show generated images

## 🤝 Contributing

This is your personal Jarvis project! Feel free to:

1. **Add new features** - Extend functionality
2. **Improve AI responses** - Enhance the personality
3. **Add new APIs** - Integrate more services
4. **Customize interface** - Modify GUI appearance
5. **Add voice commands** - Expand voice capabilities

### Development Setup
```bash
# Test individual components
python Backend/Chatbot.py
python Backend/TexToSpeech.py
python Backend/Automation.py

# Test full system
python test_jarvis.py

# Run in development mode
python Main.py --no-voice  # Faster for development
```

## 📈 Future Enhancements

### Planned Features
- 🌐 Web browsing automation
- 📧 Email management
- 📅 Calendar integration
- 🏠 Smart home control
- 📊 Data visualization
- 🎮 Game integration
- 🔐 Password management

### AI Improvements
- 🧠 Memory system for context
- 🎯 Better intent recognition
- 🗣️ More natural conversations
- 🌍 Multi-language support
- 📚 Knowledge base integration

## 📞 Support

### Getting Help
1. Check this README for common issues
2. Run `python test_jarvis.py` to diagnose problems
3. Use `python Main.py --help` for command options

### Logs and Debugging
- Console output shows detailed status information
- Error messages include specific failure reasons
- Voice activity is logged in GUI mode

## 📄 License

This project is for personal use. Feel free to modify and enhance it for your needs!

## 🙏 Acknowledgments

- **Cohere**: For the powerful AI models
- **Microsoft**: For Edge TTS technology  
- **Google**: For speech recognition services
- **OpenAI**: For DALL-E image generation
- **PyQt**: For the beautiful GUI framework

---

**Enjoy your personal Jarvis AI Assistant! 🚀**

*"Sometimes you gotta run before you can walk."* - Tony Stark
