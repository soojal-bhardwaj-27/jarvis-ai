// Jarvis AI Assistant - Web Interface JavaScript

class JarvisWebInterface {
    constructor() {
        this.socket = null;
        this.isVoiceEnabled = false;
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.currentTab = 'chat';
        
        this.init();
    }
    
    init() {
        console.log('🤖 Initializing Jarvis Web Interface...');
        
        // Initialize WebSocket connection
        this.initWebSocket();
        
        // Setup event listeners
        this.setupEventListeners();
        
        // Initialize speech recognition
        this.initSpeechRecognition();
        
        // Load initial system info
        this.loadSystemInfo();
        
        console.log('✅ Jarvis Web Interface ready!');
    }
    
    initWebSocket() {
        try {
            this.socket = io();
            
            this.socket.on('connect', () => {
                console.log('🔗 Connected to Jarvis server');
                this.updateStatus('Connected', 'success');
                this.showNotification('Connected to Jarvis!', 'success');
            });
            
            this.socket.on('disconnect', () => {
                console.log('🔌 Disconnected from Jarvis server');
                this.updateStatus('Disconnected', 'error');
                this.showNotification('Disconnected from Jarvis', 'error');
            });
            
            this.socket.on('chat_response', (data) => {
                this.addMessage(data.response, 'jarvis');
                this.hideLoading();
            });
            
            this.socket.on('voice_response', (data) => {
                this.addMessage(`🎤 Voice: ${data.command}`, 'user');
                this.addMessage(data.response, 'jarvis');
                
                // Speak the response if voice is enabled
                if (this.isVoiceEnabled) {
                    this.speak(data.response);
                }
            });
            
            this.socket.on('error', (data) => {
                console.error('❌ Socket error:', data.message);
                this.showNotification(`Error: ${data.message}`, 'error');
                this.hideLoading();
            });
            
        } catch (error) {
            console.error('❌ WebSocket initialization failed:', error);
            this.updateStatus('Connection Failed', 'error');
        }
    }
    
    setupEventListeners() {
        // Tab switching
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                this.switchTab(e.target.closest('.tab-btn').dataset.tab);
            });
        });
        
        // Chat functionality
        const chatInput = document.getElementById('chatInput');
        const sendBtn = document.getElementById('sendBtn');
        const clearBtn = document.getElementById('clearBtn');
        const voiceBtn = document.getElementById('voiceBtn');
        
        sendBtn.addEventListener('click', () => this.sendMessage());
        chatInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.sendMessage();
        });
        clearBtn.addEventListener('click', () => this.clearChat());
        voiceBtn.addEventListener('click', () => this.toggleVoiceInput());
        
        // Voice controls
        const toggleVoiceBtn = document.getElementById('toggleVoiceBtn');
        const testVoiceBtn = document.getElementById('testVoiceBtn');
        
        if (toggleVoiceBtn) {
            toggleVoiceBtn.addEventListener('click', () => this.toggleVoiceContinuous());
        }
        if (testVoiceBtn) {
            testVoiceBtn.addEventListener('click', () => this.testVoice());
        }
        
        // Search functionality
        const searchBtn = document.getElementById('searchBtn');
        const searchInput = document.getElementById('searchInput');
        
        searchBtn.addEventListener('click', () => this.performSearch());
        searchInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.performSearch();
        });
        
        // Automation controls
        document.querySelectorAll('.action-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = e.target.closest('.action-btn').dataset.action;
                this.performAutomation(action);
            });
        });
        
        // Volume controls
        const volumeSlider = document.getElementById('volumeSlider');
        if (volumeSlider) {
            volumeSlider.addEventListener('input', (e) => {
                this.setVolume(e.target.value);
            });
        }
        
        document.querySelectorAll('.vol-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = e.target.closest('.vol-btn').dataset.action;
                this.performAutomation(action);
            });
        });
        
        // App controls
        document.querySelectorAll('.app-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = e.target.closest('.app-btn').dataset.action;
                const appName = document.getElementById('appNameInput').value.trim();
                
                if (!appName) {
                    this.showNotification('Please enter an application name', 'warning');
                    return;
                }
                
                if (action === 'open') {
                    this.performAutomation('open_app', { app_name: appName });
                } else if (action === 'close') {
                    this.performAutomation('close_app', { app_name: appName });
                }
                
                document.getElementById('appNameInput').value = '';
            });
        });
        
        // Image generation
        const generateImageBtn = document.getElementById('generateImageBtn');
        const refreshImagesBtn = document.getElementById('refreshImagesBtn');
        
        generateImageBtn.addEventListener('click', () => this.generateImage());
        refreshImagesBtn.addEventListener('click', () => this.refreshImages());
    }
    
    initSpeechRecognition() {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            this.recognition = new SpeechRecognition();
            
            this.recognition.continuous = false;
            this.recognition.interimResults = false;
            this.recognition.lang = 'en-US';
            
            this.recognition.onstart = () => {
                console.log('🎤 Voice recognition started');
                document.getElementById('voiceBtn').classList.add('listening');
            };
            
            this.recognition.onend = () => {
                console.log('🎤 Voice recognition ended');
                document.getElementById('voiceBtn').classList.remove('listening');
            };
            
            this.recognition.onresult = (event) => {
                const command = event.results[0][0].transcript;
                console.log('🎤 Voice command:', command);
                
                // Send voice command via WebSocket
                if (this.socket) {
                    this.socket.emit('voice_command', { command: command });
                }
            };
            
            this.recognition.onerror = (event) => {
                console.error('❌ Voice recognition error:', event.error);
                this.showNotification(`Voice error: ${event.error}`, 'error');
                document.getElementById('voiceBtn').classList.remove('listening');
            };
            
            console.log('✅ Speech recognition initialized');
        } else {
            console.warn('⚠️ Speech recognition not supported');
        }
    }
    
    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        // Update tab content
        document.querySelectorAll('.tab-pane').forEach(pane => {
            pane.classList.remove('active');
        });
        document.getElementById(tabName).classList.add('active');
        
        this.currentTab = tabName;
        
        // Load tab-specific data
        if (tabName === 'system') {
            this.loadSystemInfo();
        } else if (tabName === 'images') {
            this.refreshImages();
        }
    }
    
    sendMessage() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();
        
        if (!message) return;
        
        // Add user message to chat
        this.addMessage(message, 'user');
        
        // Clear input
        input.value = '';
        
        // Show loading
        this.showLoading();
        
        // Send via WebSocket
        if (this.socket) {
            this.socket.emit('chat_message', { message: message });
        } else {
            // Fallback to HTTP API
            this.sendMessageHTTP(message);
        }
    }
    
    async sendMessageHTTP(message) {
        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message: message })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.addMessage(data.response, 'jarvis');
            } else {
                this.showNotification(`Error: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('❌ HTTP request failed:', error);
            this.showNotification('Failed to send message', 'error');
        } finally {
            this.hideLoading();
        }
    }
    
    addMessage(text, sender) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message fade-in`;
        
        const avatarDiv = document.createElement('div');
        avatarDiv.className = 'message-avatar';
        avatarDiv.innerHTML = sender === 'user' ? '<i class="fas fa-user"></i>' : '<i class="fas fa-robot"></i>';
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        const textDiv = document.createElement('div');
        textDiv.className = 'message-text';
        textDiv.textContent = text;
        
        const timeDiv = document.createElement('div');
        timeDiv.className = 'message-time';
        timeDiv.textContent = new Date().toLocaleTimeString();
        
        contentDiv.appendChild(textDiv);
        contentDiv.appendChild(timeDiv);
        
        messageDiv.appendChild(avatarDiv);
        messageDiv.appendChild(contentDiv);
        
        messagesContainer.appendChild(messageDiv);
        
        // Auto-scroll to bottom
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }
    
    clearChat() {
        const messagesContainer = document.getElementById('chatMessages');
        messagesContainer.innerHTML = `
            <div class="message jarvis-message">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <div class="message-text">
                        🤖 Chat cleared! How can I help you?
                    </div>
                    <div class="message-time">${new Date().toLocaleTimeString()}</div>
                </div>
            </div>
        `;
    }
    
    toggleVoiceInput() {
        if (!this.recognition) {
            this.showNotification('Voice recognition not supported in this browser', 'warning');
            return;
        }
        
        if (document.getElementById('voiceBtn').classList.contains('listening')) {
            this.recognition.stop();
        } else {
            this.recognition.start();
        }
    }
    
    toggleVoiceContinuous() {
        const btn = document.getElementById('toggleVoiceBtn');
        const status = document.getElementById('voiceStatus');
        const icon = document.getElementById('voiceIcon');
        
        this.isVoiceEnabled = !this.isVoiceEnabled;
        
        if (this.isVoiceEnabled) {
            btn.innerHTML = '<i class="fas fa-microphone-slash"></i> Disable Voice';
            status.textContent = 'Voice Recognition Enabled';
            icon.className = 'fas fa-microphone';
            icon.parentElement.classList.add('active');
            
            this.addVoiceLog('Voice recognition enabled');
            this.showNotification('Voice recognition enabled', 'success');
        } else {
            btn.innerHTML = '<i class="fas fa-microphone"></i> Enable Voice';
            status.textContent = 'Voice Recognition Disabled';
            icon.className = 'fas fa-microphone-slash';
            icon.parentElement.classList.remove('active');
            
            this.addVoiceLog('Voice recognition disabled');
            this.showNotification('Voice recognition disabled', 'warning');
        }
    }
    
    testVoice() {
        const testText = 'Hello! This is a voice test. I am Jarvis, your AI assistant.';
        this.speak(testText);
        this.addVoiceLog('Voice test performed');
    }
    
    speak(text) {
        if (this.synthesis) {
            // Cancel any ongoing speech
            this.synthesis.cancel();
            
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 0.9;
            utterance.pitch = 1.0;
            utterance.volume = 0.8;
            
            // Try to find a good voice
            const voices = this.synthesis.getVoices();
            const preferredVoice = voices.find(voice => 
                voice.name.includes('Google') || 
                voice.name.includes('Microsoft') || 
                voice.lang === 'en-US'
            );
            
            if (preferredVoice) {
                utterance.voice = preferredVoice;
            }
            
            utterance.onstart = () => {
                console.log('🔊 Speaking...');
            };
            
            utterance.onend = () => {
                console.log('🔇 Speech finished');
            };
            
            utterance.onerror = (event) => {
                console.error('❌ Speech error:', event.error);
            };
            
            this.synthesis.speak(utterance);
        }
    }
    
    addVoiceLog(message) {
        const logContainer = document.getElementById('voiceLog');
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.innerHTML = `
            <span class="log-time">${new Date().toLocaleTimeString()}</span>
            ${message}
        `;
        
        logContainer.appendChild(logEntry);
        logContainer.scrollTop = logContainer.scrollHeight;
    }
    
    async performSearch() {
        const query = document.getElementById('searchInput').value.trim();
        const type = document.getElementById('searchType').value;
        
        if (!query) {
            this.showNotification('Please enter a search query', 'warning');
            return;
        }
        
        this.showLoading();
        
        try {
            const response = await fetch('/api/search', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ query: query, type: type })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.displaySearchResults(data);
                this.showNotification(`Search completed for "${query}"`, 'success');
            } else {
                this.showNotification(`Search error: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('❌ Search failed:', error);
            this.showNotification('Search failed', 'error');
        } finally {
            this.hideLoading();
        }
        
        // Clear input
        document.getElementById('searchInput').value = '';
    }
    
    displaySearchResults(data) {
        const resultsContainer = document.getElementById('searchResults');
        resultsContainer.innerHTML = `
            <div class="search-result-header">
                <h3>Search Results: "${data.query}" (${data.type})</h3>
                <p class="search-time">Searched at ${new Date(data.timestamp).toLocaleTimeString()}</p>
            </div>
            <div class="search-result-content">
                <pre>${data.result}</pre>
            </div>
        `;
    }
    
    async performAutomation(action, params = {}) {
        this.showLoading();
        
        try {
            const response = await fetch('/api/automation', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ action: action, params: params })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.addAutomationLog(`${action}: ${data.result}`);
                this.showNotification(`Automation completed: ${action}`, 'success');
                
                // Update volume display if it's a volume action
                if (action.includes('volume')) {
                    this.updateVolumeDisplay();
                }
            } else {
                this.showNotification(`Automation error: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('❌ Automation failed:', error);
            this.showNotification('Automation failed', 'error');
        } finally {
            this.hideLoading();
        }
    }
    
    setVolume(level) {
        const volumeValue = document.getElementById('volumeValue');
        volumeValue.textContent = `${level}%`;
        
        // Debounce the API call
        clearTimeout(this.volumeTimeout);
        this.volumeTimeout = setTimeout(() => {
            this.performAutomation('set_volume', { level: parseInt(level) });
        }, 500);
    }
    
    updateVolumeDisplay() {
        // This would be called after volume changes to update the slider
        // Implementation depends on getting current volume from server
    }
    
    addAutomationLog(message) {
        const logContainer = document.getElementById('automationLog');
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.innerHTML = `
            <span class="log-time">${new Date().toLocaleTimeString()}</span>
            ${message}
        `;
        
        logContainer.appendChild(logEntry);
        logContainer.scrollTop = logContainer.scrollHeight;
    }
    
    async generateImage() {
        const prompt = document.getElementById('imagePrompt').value.trim();
        const service = document.getElementById('imageService').value;
        
        if (!prompt) {
            this.showNotification('Please enter an image description', 'warning');
            return;
        }
        
        this.showLoading();
        this.addImageLog(`Generating image: "${prompt}" using ${service}...`);
        
        try {
            const response = await fetch('/api/image/generate', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ prompt: prompt, service: service })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.addImageLog(`Generation result: ${data.result}`);
                this.showNotification('Image generated successfully!', 'success');
                
                // Refresh the image gallery
                setTimeout(() => this.refreshImages(), 1000);
            } else {
                this.showNotification(`Image generation error: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('❌ Image generation failed:', error);
            this.showNotification('Image generation failed', 'error');
        } finally {
            this.hideLoading();
        }
        
        // Clear input
        document.getElementById('imagePrompt').value = '';
    }
    
    async refreshImages() {
        try {
            const response = await fetch('/api/image/list');
            const data = await response.json();
            
            if (response.ok) {
                this.displayImageGallery(data.result);
            } else {
                this.showNotification(`Error loading images: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('❌ Failed to load images:', error);
            this.showNotification('Failed to load images', 'error');
        }
    }
    
    displayImageGallery(imagesText) {
        const galleryContainer = document.getElementById('imageGallery');
        
        // Parse the images text (this is a simple implementation)
        // In a real app, you'd have a proper JSON API for images
        if (imagesText.includes('No images')) {
            galleryContainer.innerHTML = `
                <div class="gallery-placeholder">
                    <i class="fas fa-images"></i>
                    <p>No images generated yet</p>
                    <p>Create your first AI image above!</p>
                </div>
            `;
        } else {
            galleryContainer.innerHTML = `
                <div class="gallery-item">
                    <div class="image-placeholder">
                        <i class="fas fa-image"></i>
                        <p>Images available</p>
                        <p>Check the generation log for details</p>
                    </div>
                </div>
            `;
        }
    }
    
    addImageLog(message) {
        const logContainer = document.getElementById('imageLog');
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.innerHTML = `
            <span class="log-time">${new Date().toLocaleTimeString()}</span>
            ${message}
        `;
        
        logContainer.appendChild(logEntry);
        logContainer.scrollTop = logContainer.scrollHeight;
    }
    
    async loadSystemInfo() {
        try {
            const response = await fetch('/api/system/info');
            const data = await response.json();
            
            if (response.ok) {
                this.displaySystemInfo(data.info);
                this.addSystemLog('System information updated');
            } else {
                this.showNotification(`System info error: ${data.error}`, 'error');
            }
            
        } catch (error) {
            console.error('❌ Failed to load system info:', error);
            this.addSystemLog('Failed to load system information');
        }
    }
    
    displaySystemInfo(infoText) {
        // Parse system info and update the cards
        // This is a simplified implementation
        document.getElementById('cpuUsage').textContent = 'Available';
        document.getElementById('memoryUsage').textContent = 'Available';
        document.getElementById('diskUsage').textContent = 'Available';
        document.getElementById('batteryStatus').textContent = 'Available';
        
        this.addSystemLog('System info cards updated');
    }
    
    addSystemLog(message) {
        const logContainer = document.getElementById('systemLog');
        const logEntry = document.createElement('div');
        logEntry.className = 'log-entry';
        logEntry.innerHTML = `
            <span class="log-time">${new Date().toLocaleTimeString()}</span>
            ${message}
        `;
        
        logContainer.appendChild(logEntry);
        logContainer.scrollTop = logContainer.scrollHeight;
    }
    
    showLoading() {
        document.getElementById('loadingOverlay').style.display = 'flex';
    }
    
    hideLoading() {
        document.getElementById('loadingOverlay').style.display = 'none';
    }
    
    updateStatus(message, type = 'success') {
        const statusText = document.getElementById('statusText');
        const statusDot = document.getElementById('statusDot');
        
        statusText.textContent = message;
        
        statusDot.className = 'status-dot';
        if (type === 'error') {
            statusDot.classList.add('error');
        } else if (type === 'warning') {
            statusDot.classList.add('connecting');
        }
    }
    
    showNotification(message, type = 'info') {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification ${type}`;
        notification.textContent = message;
        
        container.appendChild(notification);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (notification.parentNode) {
                notification.parentNode.removeChild(notification);
            }
        }, 5000);
    }
}

// Global functions for HTML onclick events
function refreshSystemInfo() {
    jarvisInterface.loadSystemInfo();
}

function getProcessList() {
    jarvisInterface.performAutomation('processes');
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 Starting Jarvis Web Interface...');
    
    // Create global instance
    window.jarvisInterface = new JarvisWebInterface();
    
    // Welcome speech
    setTimeout(() => {
        if (window.jarvisInterface.synthesis) {
            window.jarvisInterface.speak('Welcome to Jarvis AI Assistant. I am ready to help you!');
        }
    }, 2000);
});

// Handle page visibility changes
document.addEventListener('visibilitychange', function() {
    if (document.hidden) {
        console.log('📱 Page hidden');
    } else {
        console.log('👁️ Page visible');
        // Reconnect if needed
        if (window.jarvisInterface && !window.jarvisInterface.socket.connected) {
            window.jarvisInterface.initWebSocket();
        }
    }
});

// Handle beforeunload
window.addEventListener('beforeunload', function() {
    if (window.jarvisInterface && window.jarvisInterface.socket) {
        window.jarvisInterface.socket.disconnect();
    }
});

// Service worker for offline functionality (optional)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => console.log('SW registered'))
            .catch(error => console.log('SW registration failed'));
    });
}

// Error handling
window.addEventListener('error', function(event) {
    console.error('🚨 Global error:', event.error);
    if (window.jarvisInterface) {
        window.jarvisInterface.showNotification('An unexpected error occurred', 'error');
    }
});

// Utility functions
function formatTime(date) {
    return new Date(date).toLocaleTimeString();
}

function formatBytes(bytes) {
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    if (bytes === 0) return '0 Bytes';
    const i = Math.floor(Math.log(bytes) / Math.log(1024));
    return parseFloat((bytes / Math.pow(1024, i)).toFixed(2)) + ' ' + sizes[i];
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Keyboard shortcuts
document.addEventListener('keydown', function(event) {
    // Ctrl/Cmd + Enter to send message
    if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
        if (window.jarvisInterface && window.jarvisInterface.currentTab === 'chat') {
            window.jarvisInterface.sendMessage();
        }
    }
    
    // Ctrl/Cmd + K to focus on input
    if ((event.ctrlKey || event.metaKey) && event.key === 'k') {
        event.preventDefault();
        const currentTab = window.jarvisInterface.currentTab;
        
        if (currentTab === 'chat') {
            document.getElementById('chatInput').focus();
        } else if (currentTab === 'search') {
            document.getElementById('searchInput').focus();
        } else if (currentTab === 'images') {
            document.getElementById('imagePrompt').focus();
        }
    }
    
    // Tab switching with numbers
    if (event.ctrlKey && event.key >= '1' && event.key <= '6') {
        event.preventDefault();
        const tabs = ['chat', 'voice', 'search', 'automation', 'images', 'system'];
        const tabIndex = parseInt(event.key) - 1;
        if (tabs[tabIndex]) {
            window.jarvisInterface.switchTab(tabs[tabIndex]);
        }
    }
});
