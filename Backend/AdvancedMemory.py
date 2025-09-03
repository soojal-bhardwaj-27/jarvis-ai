#!/usr/bin/env python3
"""
Jarvis AI Assistant - Advanced Memory & Learning System
======================================================

This module implements a sophisticated memory system that:
- Stores and retrieves conversation history
- Learns user preferences and patterns
- Provides context-aware responses
- Generates AI-powered insights about user behavior
- Maintains persistent knowledge across sessions
"""

import sqlite3
import json
import datetime
import os
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv
from rich import print

load_dotenv()

@dataclass
class MemoryEntry:
    """Represents a single memory entry"""
    id: Optional[int]
    timestamp: datetime.datetime
    entry_type: str  # 'conversation', 'preference', 'task', 'insight'
    content: str
    metadata: Dict[str, Any]
    importance: float  # 0.0 to 1.0
    tags: List[str]

@dataclass
class UserPreference:
    """Represents a learned user preference"""
    category: str
    key: str
    value: Any
    confidence: float
    last_updated: datetime.datetime

class JarvisAdvancedMemory:
    def __init__(self, db_path: str = "jarvis_memory.db"):
        """
        Initialize advanced memory system
        
        Args:
            db_path (str): Path to SQLite database file
        """
        self.db_path = db_path
        self.init_database()
        
        # Initialize Google AI Studio for memory insights
        self.google_api_key = os.getenv("GOOGLE_AI_API_KEY")
        if self.google_api_key:
            genai.configure(api_key=self.google_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            self.ai_insights_enabled = True
            print("[green]🧠 Advanced AI Memory with Google AI Studio initialized![/green]")
        else:
            self.ai_insights_enabled = False
            print("[yellow]⚠️ Google AI Studio not available. Memory will work without AI insights.[/yellow]")
    
    def init_database(self):
        """Initialize the SQLite database with required tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Memory entries table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS memory_entries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        entry_type TEXT NOT NULL,
                        content TEXT NOT NULL,
                        metadata TEXT DEFAULT '{}',
                        importance REAL DEFAULT 0.5,
                        tags TEXT DEFAULT '[]',
                        created_at TEXT DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # User preferences table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user_preferences (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT NOT NULL,
                        key TEXT NOT NULL,
                        value TEXT NOT NULL,
                        confidence REAL DEFAULT 0.5,
                        last_updated TEXT NOT NULL,
                        UNIQUE(category, key)
                    )
                ''')
                
                # Conversation context table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS conversation_context (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        session_id TEXT,
                        user_input TEXT,
                        ai_response TEXT,
                        intent_classification TEXT,
                        timestamp TEXT,
                        satisfaction_score REAL,
                        feedback TEXT
                    )
                ''')
                
                # AI insights table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS ai_insights (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        insight_type TEXT NOT NULL,
                        insight_content TEXT NOT NULL,
                        confidence REAL DEFAULT 0.5,
                        generated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                        is_active BOOLEAN DEFAULT 1
                    )
                ''')
                
                # User analytics table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user_analytics (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        metric_name TEXT NOT NULL,
                        metric_value TEXT NOT NULL,
                        timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                        category TEXT
                    )
                ''')
                
                conn.commit()
                print("[green]✅ Advanced memory database initialized![/green]")
                
        except Exception as e:
            print(f"[red]❌ Error initializing memory database: {e}[/red]")
            raise
    
    def store_conversation(self, user_input: str, ai_response: str, 
                          intent_classification: str, session_id: str = "default") -> None:
        """
        Store conversation for future context and learning
        
        Args:
            user_input (str): What the user said
            ai_response (str): Jarvis's response
            intent_classification (str): Classified intent
            session_id (str): Session identifier
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO conversation_context 
                    (session_id, user_input, ai_response, intent_classification, timestamp)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    session_id,
                    user_input,
                    ai_response,
                    intent_classification,
                    datetime.datetime.now().isoformat()
                ))
                
                conn.commit()
                
                # Generate AI insights about this conversation if enabled
                if self.ai_insights_enabled:
                    self.generate_conversation_insights(user_input, ai_response, intent_classification)
                    
        except Exception as e:
            print(f"[red]❌ Error storing conversation: {e}[/red]")
    
    def learn_preference(self, category: str, key: str, value: Any, confidence: float = 0.7) -> None:
        """
        Learn and store user preference
        
        Args:
            category (str): Preference category (e.g., 'communication', 'automation')
            key (str): Preference key
            value (Any): Preference value
            confidence (float): Confidence level (0.0 to 1.0)
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT OR REPLACE INTO user_preferences 
                    (category, key, value, confidence, last_updated)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    category,
                    key,
                    json.dumps(value),
                    confidence,
                    datetime.datetime.now().isoformat()
                ))
                
                conn.commit()
                print(f"[green]🧠 Learned preference: {category}.{key} = {value} (confidence: {confidence:.2f})[/green]")
                
        except Exception as e:
            print(f"[red]❌ Error learning preference: {e}[/red]")
    
    def get_preference(self, category: str, key: str, default: Any = None) -> Any:
        """
        Retrieve user preference
        
        Args:
            category (str): Preference category
            key (str): Preference key
            default (Any): Default value if not found
            
        Returns:
            Any: Preference value or default
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT value, confidence FROM user_preferences 
                    WHERE category = ? AND key = ?
                    ORDER BY last_updated DESC LIMIT 1
                ''', (category, key))
                
                result = cursor.fetchone()
                
                if result:
                    value, confidence = result
                    return json.loads(value)
                else:
                    return default
                    
        except Exception as e:
            print(f"[red]❌ Error getting preference: {e}[/red]")
            return default
    
    def get_conversation_context(self, limit: int = 10, session_id: str = "default") -> List[Dict[str, Any]]:
        """
        Get recent conversation context for better responses
        
        Args:
            limit (int): Number of recent conversations to retrieve
            session_id (str): Session identifier
            
        Returns:
            List[Dict]: Recent conversation history
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT user_input, ai_response, intent_classification, timestamp
                    FROM conversation_context 
                    WHERE session_id = ?
                    ORDER BY timestamp DESC LIMIT ?
                ''', (session_id, limit))
                
                results = cursor.fetchall()
                
                conversations = []
                for row in results:
                    conversations.append({
                        'user_input': row[0],
                        'ai_response': row[1],
                        'intent_classification': row[2],
                        'timestamp': row[3]
                    })
                
                return list(reversed(conversations))  # Return chronological order
                
        except Exception as e:
            print(f"[red]❌ Error getting conversation context: {e}[/red]")
            return []
    
    def generate_conversation_insights(self, user_input: str, ai_response: str, intent: str) -> None:
        """
        Generate AI-powered insights about conversations using Google AI Studio
        
        Args:
            user_input (str): User's input
            ai_response (str): AI's response
            intent (str): Classified intent
        """
        if not self.ai_insights_enabled:
            return
            
        try:
            # Create insight generation prompt
            insight_prompt = f"""
            Analyze this conversation and generate insights about the user:
            
            User Input: "{user_input}"
            AI Response: "{ai_response}"
            Intent: "{intent}"
            
            Please provide insights in JSON format with these categories:
            1. user_preferences: What preferences can be inferred?
            2. communication_style: How does the user prefer to communicate?
            3. task_patterns: What patterns in task requests?
            4. learning_opportunities: What could Jarvis learn to be more helpful?
            5. improvement_suggestions: How could the interaction be better?
            
            Return only valid JSON with specific, actionable insights.
            """
            
            response = self.gemini_model.generate_content(insight_prompt)
            insights_text = response.text.strip()
            
            # Try to parse as JSON
            try:
                insights = json.loads(insights_text)
                self.store_ai_insight("conversation_analysis", insights, 0.8)
                print(f"[cyan]🔮 AI insights generated for conversation[/cyan]")
            except json.JSONDecodeError:
                # Store as text if JSON parsing fails
                self.store_ai_insight("conversation_analysis", {"raw_insight": insights_text}, 0.6)
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating conversation insights: {e}[/yellow]")
    
    def store_ai_insight(self, insight_type: str, content: Dict[str, Any], confidence: float) -> None:
        """
        Store AI-generated insights
        
        Args:
            insight_type (str): Type of insight
            content (Dict): Insight content
            confidence (float): Confidence level
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO ai_insights (insight_type, insight_content, confidence)
                    VALUES (?, ?, ?)
                ''', (insight_type, json.dumps(content), confidence))
                
                conn.commit()
                
        except Exception as e:
            print(f"[red]❌ Error storing AI insight: {e}[/red]")
    
    def get_personalized_greeting(self) -> str:
        """
        Generate a personalized greeting based on user history and AI insights
        
        Returns:
            str: Personalized greeting
        """
        try:
            # Get recent activity patterns
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get recent conversations
                cursor.execute('''
                    SELECT COUNT(*) FROM conversation_context 
                    WHERE timestamp > datetime('now', '-1 day')
                ''')
                recent_activity = cursor.fetchone()[0]
                
                # Get user's most common intents
                cursor.execute('''
                    SELECT intent_classification, COUNT(*) as count
                    FROM conversation_context 
                    WHERE timestamp > datetime('now', '-7 days')
                    GROUP BY intent_classification
                    ORDER BY count DESC LIMIT 3
                ''')
                common_intents = cursor.fetchall()
            
            # Generate context-aware greeting
            current_time = datetime.datetime.now()
            hour = current_time.hour
            
            if hour < 12:
                time_greeting = "Good morning"
            elif hour < 17:
                time_greeting = "Good afternoon"
            else:
                time_greeting = "Good evening"
            
            # Create personalized greeting using AI if available
            if self.ai_insights_enabled and recent_activity > 0:
                context = f"""
                Recent activity: {recent_activity} interactions today
                Common tasks: {[intent[0] for intent in common_intents[:3]]}
                Time: {time_greeting}
                """
                
                greeting_prompt = f"""
                Create a personalized, intelligent greeting for Jarvis AI assistant based on this context:
                {context}
                
                The greeting should be:
                - Professional yet warm (like Tony Stark's Jarvis)
                - Contextually aware of recent activity
                - Briefly mention willingness to help with common tasks
                - Keep it under 100 words
                - Start with the time-appropriate greeting
                
                Example style: "Good morning! I see you've been quite active today. I'm ready to help with your automation tasks and searches. What can I assist you with?"
                """
                
                try:
                    response = self.gemini_model.generate_content(greeting_prompt)
                    return response.text.strip()
                except:
                    pass
            
            # Fallback greeting
            if recent_activity > 5:
                return f"{time_greeting}! Welcome back. I notice you've been quite active today. How can I assist you?"
            elif recent_activity > 0:
                return f"{time_greeting}! Good to see you again. What would you like to work on today?"
            else:
                return f"{time_greeting}! I'm Jarvis, your AI assistant. I'm here to help with tasks, questions, and much more. What can I do for you?"
                
        except Exception as e:
            print(f"[red]❌ Error generating personalized greeting: {e}[/red]")
            return "Hello! I'm Jarvis, your AI assistant. How can I help you today?"
    
    def analyze_user_patterns(self) -> Dict[str, Any]:
        """
        Analyze user behavior patterns using AI
        
        Returns:
            Dict: Analysis results
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get conversation statistics
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_conversations,
                        AVG(LENGTH(user_input)) as avg_input_length,
                        COUNT(DISTINCT DATE(timestamp)) as active_days
                    FROM conversation_context
                    WHERE timestamp > datetime('now', '-30 days')
                ''')
                stats = cursor.fetchone()
                
                # Get most common intents
                cursor.execute('''
                    SELECT intent_classification, COUNT(*) as count
                    FROM conversation_context 
                    WHERE timestamp > datetime('now', '-30 days')
                    GROUP BY intent_classification
                    ORDER BY count DESC LIMIT 10
                ''')
                common_intents = cursor.fetchall()
                
                # Get hourly usage patterns
                cursor.execute('''
                    SELECT 
                        strftime('%H', timestamp) as hour,
                        COUNT(*) as usage_count
                    FROM conversation_context
                    WHERE timestamp > datetime('now', '-7 days')
                    GROUP BY hour
                    ORDER BY hour
                ''')
                hourly_usage = cursor.fetchall()
                
                analysis = {
                    'total_conversations': stats[0] if stats else 0,
                    'avg_input_length': round(stats[1], 2) if stats and stats[1] else 0,
                    'active_days': stats[2] if stats else 0,
                    'common_intents': [{'intent': intent, 'count': count} for intent, count in common_intents],
                    'hourly_usage': [{'hour': int(hour), 'count': count} for hour, count in hourly_usage],
                    'analysis_timestamp': datetime.datetime.now().isoformat()
                }
                
                return analysis
                
        except Exception as e:
            print(f"[red]❌ Error analyzing user patterns: {e}[/red]")
            return {}
    
    def generate_proactive_suggestions(self) -> List[str]:
        """
        Generate proactive suggestions based on user patterns and AI analysis
        
        Returns:
            List[str]: List of suggestions
        """
        if not self.ai_insights_enabled:
            return ["I'm ready to help! Try asking me about the weather, opening applications, or generating images."]
        
        try:
            # Get user patterns
            patterns = self.analyze_user_patterns()
            current_time = datetime.datetime.now()
            
            # Create AI prompt for suggestions
            suggestion_prompt = f"""
            Based on this user's behavior patterns, generate 3-5 helpful, proactive suggestions for Jarvis AI assistant:
            
            User Patterns:
            - Total conversations: {patterns.get('total_conversations', 0)}
            - Active days: {patterns.get('active_days', 0)}
            - Common intents: {patterns.get('common_intents', [])}
            - Current time: {current_time.strftime('%H:%M on %A, %B %d')}
            
            Generate suggestions that are:
            1. Contextually relevant to their usage patterns
            2. Time-appropriate for current hour
            3. Helpful and actionable
            4. Varied in type (automation, search, creative, etc.)
            5. Professional but friendly
            
            Return as a JSON array of suggestion strings.
            Example: ["Check your daily schedule", "Would you like me to search for today's tech news?", "I can help automate your morning routine"]
            """
            
            response = self.gemini_model.generate_content(suggestion_prompt)
            suggestions_text = response.text.strip()
            
            try:
                suggestions = json.loads(suggestions_text)
                if isinstance(suggestions, list):
                    return suggestions[:5]  # Limit to 5 suggestions
                else:
                    return [str(suggestions)]
            except json.JSONDecodeError:
                # Extract suggestions from text response
                lines = suggestions_text.split('\n')
                suggestions = [line.strip('- ').strip() for line in lines if line.strip() and not line.startswith('[')]
                return suggestions[:5]
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating proactive suggestions: {e}[/yellow]")
            
        # Fallback suggestions based on time
        hour = datetime.datetime.now().hour
        if 6 <= hour < 12:
            return [
                "Good morning! Would you like me to check the weather for today?",
                "I can help you plan your day - what's on your agenda?",
                "Need me to open your daily applications?"
            ]
        elif 12 <= hour < 18:
            return [
                "How about I search for some interesting news updates?",
                "Need help with any automation tasks?",
                "I can generate images for your projects if needed."
            ]
        else:
            return [
                "Evening! I can help you wrap up today's tasks.",
                "Would you like me to set some reminders for tomorrow?",
                "I'm here if you need to search for anything or just chat."
            ]
    
    def get_contextual_response_enhancement(self, user_input: str, base_response: str) -> str:
        """
        Enhance response with contextual information from memory
        
        Args:
            user_input (str): Current user input
            base_response (str): Base AI response
            
        Returns:
            str: Enhanced response with context
        """
        try:
            # Get relevant conversation history
            context = self.get_conversation_context(limit=5)
            
            # Get user preferences that might be relevant
            preferences = self.get_relevant_preferences(user_input)
            
            if not context and not preferences:
                return base_response
            
            # Use AI to enhance response with context if available
            if self.ai_insights_enabled:
                enhancement_prompt = f"""
                Enhance this AI response with relevant context and personalization:
                
                Original User Input: "{user_input}"
                Base Response: "{base_response}"
                
                Recent Context: {json.dumps(context[-3:]) if context else "None"}
                User Preferences: {json.dumps(preferences) if preferences else "None"}
                
                Create an enhanced response that:
                1. Maintains the core information from the base response
                2. Adds relevant context from conversation history
                3. Incorporates user preferences naturally
                4. Sounds like Tony Stark's Jarvis (professional, intelligent, slightly witty)
                5. Keeps the same general length as the original
                
                Return only the enhanced response text.
                """
                
                try:
                    response = self.gemini_model.generate_content(enhancement_prompt)
                    enhanced = response.text.strip()
                    
                    # Validate that enhancement is reasonable (not too long)
                    if len(enhanced) <= len(base_response) * 2:
                        return enhanced
                except:
                    pass
            
            # Fallback: Simple context addition
            if preferences:
                pref_context = " (I remember you prefer this type of information)"
                return base_response + pref_context
            
            return base_response
            
        except Exception as e:
            print(f"[yellow]⚠️ Error enhancing response: {e}[/yellow]")
            return base_response
    
    def get_relevant_preferences(self, query: str) -> Dict[str, Any]:
        """
        Get user preferences relevant to current query
        
        Args:
            query (str): Current user query
            
        Returns:
            Dict: Relevant preferences
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT category, key, value, confidence 
                    FROM user_preferences 
                    WHERE confidence > 0.5
                    ORDER BY last_updated DESC
                ''')
                
                results = cursor.fetchall()
                relevant_prefs = {}
                
                query_lower = query.lower()
                for category, key, value, confidence in results:
                    # Simple relevance check
                    if any(word in query_lower for word in [category.lower(), key.lower()]):
                        if category not in relevant_prefs:
                            relevant_prefs[category] = {}
                        relevant_prefs[category][key] = {
                            'value': json.loads(value),
                            'confidence': confidence
                        }
                
                return relevant_prefs
                
        except Exception as e:
            print(f"[red]❌ Error getting relevant preferences: {e}[/red]")
            return {}
    
    def get_memory_summary(self) -> str:
        """
        Get a summary of stored memory and insights
        
        Returns:
            str: Memory summary
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get conversation stats
                cursor.execute('SELECT COUNT(*) FROM conversation_context')
                total_conversations = cursor.fetchone()[0]
                
                # Get preferences count
                cursor.execute('SELECT COUNT(*) FROM user_preferences')
                total_preferences = cursor.fetchone()[0]
                
                # Get insights count
                cursor.execute('SELECT COUNT(*) FROM ai_insights WHERE is_active = 1')
                total_insights = cursor.fetchone()[0]
                
                # Get recent activity
                cursor.execute('''
                    SELECT COUNT(*) FROM conversation_context 
                    WHERE timestamp > datetime('now', '-24 hours')
                ''')
                recent_activity = cursor.fetchone()[0]
                
                summary = f"""
🧠 Jarvis Memory System Status
=============================
💬 Total Conversations: {total_conversations}
⚙️ Learned Preferences: {total_preferences}
🔮 AI Insights Generated: {total_insights}
📊 Recent Activity (24h): {recent_activity}

Memory Database: {self.db_path}
AI Insights: {'Enabled' if self.ai_insights_enabled else 'Disabled'}
Last Analysis: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                """
                
                return summary.strip()
                
        except Exception as e:
            print(f"[red]❌ Error getting memory summary: {e}[/red]")
            return "Memory system error - unable to generate summary."
    
    def clear_memory(self, confirm: bool = False) -> str:
        """
        Clear memory database (with confirmation)
        
        Args:
            confirm (bool): Confirmation flag
            
        Returns:
            str: Result message
        """
        if not confirm:
            return "⚠️ This will clear all memory data. Call with confirm=True to proceed."
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Clear all tables
                tables = ['conversation_context', 'user_preferences', 'ai_insights', 'user_analytics']
                for table in tables:
                    cursor.execute(f'DELETE FROM {table}')
                
                conn.commit()
                
            return "🧹 Memory cleared successfully. Starting fresh!"
            
        except Exception as e:
            print(f"[red]❌ Error clearing memory: {e}[/red]")
            return f"Error clearing memory: {str(e)}"

# Example usage and testing
if __name__ == "__main__":
    memory = JarvisAdvancedMemory()
    
    print("[green]🧠 Testing Advanced Memory System...[/green]")
    
    # Test storing conversations
    memory.store_conversation(
        "Hello Jarvis, how are you?",
        "I'm functioning optimally, thank you for asking!",
        "general greeting"
    )
    
    # Test learning preferences
    memory.learn_preference("communication", "greeting_style", "casual", 0.8)
    memory.learn_preference("automation", "preferred_browser", "chrome", 0.9)
    
    # Test personalized greeting
    greeting = memory.get_personalized_greeting()
    print(f"\n[blue]Personalized Greeting:[/blue]\n{greeting}")
    
    # Test pattern analysis
    patterns = memory.analyze_user_patterns()
    print(f"\n[blue]User Patterns:[/blue]\n{json.dumps(patterns, indent=2)}")
    
    # Test proactive suggestions
    suggestions = memory.generate_proactive_suggestions()
    print(f"\n[blue]Proactive Suggestions:[/blue]")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"{i}. {suggestion}")
    
    # Test memory summary
    summary = memory.get_memory_summary()
    print(f"\n[blue]Memory Summary:[/blue]\n{summary}")
    
    print("[green]✅ Advanced Memory System testing completed![/green]")
