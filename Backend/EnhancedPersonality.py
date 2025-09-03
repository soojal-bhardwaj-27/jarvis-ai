#!/usr/bin/env python3
"""
Jarvis AI Assistant - Enhanced Personality System
================================================

This module implements sophisticated personality features:
- Emotional intelligence and context awareness
- Adaptive communication styles
- Tony Stark's Jarvis-inspired personality traits
- Mood detection and appropriate responses
- Humor and wit integration
- Personalized interaction patterns
"""

import json
import datetime
import os
import random
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum
import google.generativeai as genai
from dotenv import load_dotenv
from rich import print
import re

load_dotenv()

class MoodType(Enum):
    """User mood types for emotional intelligence"""
    HAPPY = "happy"
    EXCITED = "excited"
    NEUTRAL = "neutral"
    FRUSTRATED = "frustrated"
    TIRED = "tired"
    STRESSED = "stressed"
    CURIOUS = "curious"
    FOCUSED = "focused"

class CommunicationStyle(Enum):
    """Communication style preferences"""
    FORMAL = "formal"
    CASUAL = "casual"
    TECHNICAL = "technical"
    FRIENDLY = "friendly"
    PROFESSIONAL = "professional"
    WITTY = "witty"

@dataclass
class PersonalityContext:
    """Context for personality adaptation"""
    user_mood: MoodType
    communication_style: CommunicationStyle
    relationship_level: float  # 0.0 (new) to 1.0 (very familiar)
    user_expertise: str  # "beginner", "intermediate", "advanced"
    current_task_type: str
    time_context: str
    recent_interactions: List[str]

class JarvisEnhancedPersonality:
    def __init__(self, memory_system=None):
        """
        Initialize enhanced personality system
        
        Args:
            memory_system: Advanced memory system for personality learning
        """
        self.memory_system = memory_system
        
        # Initialize Google AI Studio for personality enhancement
        self.google_api_key = os.getenv("GOOGLE_AI_API_KEY")
        if self.google_api_key:
            genai.configure(api_key=self.google_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            self.ai_enabled = True
            print("[green]🎭 Enhanced Personality System with Google AI Studio initialized![/green]")
        else:
            self.ai_enabled = False
            print("[yellow]⚠️ Personality system running without Google AI Studio[/yellow]")
        
        # Personality traits inspired by Tony Stark's Jarvis
        self.core_personality = {
            "intelligence": 0.95,
            "wit": 0.8,
            "professionalism": 0.9,
            "helpfulness": 0.95,
            "adaptability": 0.85,
            "confidence": 0.88,
            "loyalty": 0.92,
            "humor": 0.75
        }
        
        # Response templates for different contexts
        self.response_templates = self.init_response_templates()
        
        # Emotional state tracking
        self.current_user_mood = MoodType.NEUTRAL
        self.relationship_level = 0.1  # Starts low, builds over time
        
        print("[green]🎭 Jarvis personality initialized with emotional intelligence![/green]")
    
    def init_response_templates(self) -> Dict[str, Dict[str, List[str]]]:
        """Initialize response templates for different contexts"""
        return {
            "greetings": {
                "formal": [
                    "Good {time_of_day}. I am Jarvis, your AI assistant. How may I assist you today?",
                    "Welcome. I'm here to help you with whatever you need.",
                    "Good {time_of_day}. I trust you are well. What can I do for you?"
                ],
                "casual": [
                    "Hey there! I'm Jarvis. What's up?",
                    "Hi! Ready to tackle some tasks together?",
                    "Hello! I'm here and ready to help. What would you like to do?"
                ],
                "witty": [
                    "Ah, my favorite human has returned. What shall we accomplish today?",
                    "Well, well. Look who's decided to make use of their superior AI assistant.",
                    "I was just running some calculations. Coincidentally, they all pointed to you needing my help."
                ]
            },
            "acknowledgments": {
                "understanding": [
                    "I understand what you're asking for.",
                    "Got it. Let me take care of that for you.",
                    "Understood. Processing your request now.",
                    "Absolutely. I'm on it."
                ],
                "clarification": [
                    "I want to make sure I understand correctly...",
                    "Let me confirm what you need...",
                    "Just to be certain, you'd like me to...",
                    "If I may clarify your request..."
                ]
            },
            "task_completion": {
                "success": [
                    "Task completed successfully.",
                    "Done. Is there anything else you need?",
                    "Successfully executed. What's next?",
                    "All set. The task has been completed to your specifications."
                ],
                "witty_success": [
                    "Another flawless execution by yours truly.",
                    "Task completed with the efficiency you've come to expect from me.",
                    "Consider it done. I do so enjoy exceeding expectations.",
                    "Naturally, I've handled that perfectly."
                ]
            },
            "errors": {
                "polite": [
                    "I apologize, but I encountered an issue.",
                    "I'm afraid there was a problem with that request.",
                    "Unfortunately, I wasn't able to complete that task.",
                    "I encountered an unexpected error."
                ],
                "witty": [
                    "Well, that's embarrassing. Even I occasionally encounter the impossible.",
                    "It appears the universe has conspired against us. Let me try a different approach.",
                    "Hmm, that didn't go as planned. I'll need to recalibrate my approach."
                ]
            }
        }
    
    def detect_user_mood(self, user_input: str) -> MoodType:
        """
        Detect user mood from their input using AI analysis
        
        Args:
            user_input (str): User's message
            
        Returns:
            MoodType: Detected mood
        """
        if not self.ai_enabled:
            return MoodType.NEUTRAL
        
        try:
            mood_prompt = f"""
            Analyze this user input and determine their emotional state/mood:
            
            User Input: "{user_input}"
            
            Consider:
            - Word choice and tone indicators
            - Urgency or stress markers
            - Enthusiasm or excitement
            - Frustration or confusion
            - Formal vs casual language
            - Question complexity and clarity
            
            Return ONLY the mood classification as one of these exact values:
            happy, excited, neutral, frustrated, tired, stressed, curious, focused
            
            Base your assessment on clear emotional indicators in the text.
            """
            
            response = self.gemini_model.generate_content(mood_prompt)
            mood_text = response.text.strip().lower()
            
            # Map response to mood enum
            mood_mapping = {
                "happy": MoodType.HAPPY,
                "excited": MoodType.EXCITED,
                "neutral": MoodType.NEUTRAL,
                "frustrated": MoodType.FRUSTRATED,
                "tired": MoodType.TIRED,
                "stressed": MoodType.STRESSED,
                "curious": MoodType.CURIOUS,
                "focused": MoodType.FOCUSED
            }
            
            detected_mood = mood_mapping.get(mood_text, MoodType.NEUTRAL)
            self.current_user_mood = detected_mood
            
            print(f"[cyan]😊 Detected user mood: {detected_mood.value}[/cyan]")
            return detected_mood
            
        except Exception as e:
            print(f"[yellow]⚠️ Error detecting mood: {e}[/yellow]")
            return MoodType.NEUTRAL
    
    def determine_communication_style(self, user_input: str, mood: MoodType) -> CommunicationStyle:
        """
        Determine appropriate communication style based on user input and mood
        
        Args:
            user_input (str): User's message
            mood (MoodType): Detected user mood
            
        Returns:
            CommunicationStyle: Appropriate communication style
        """
        # Get learned preference if available
        if self.memory_system:
            preferred_style = self.memory_system.get_preference("communication", "style")
            if preferred_style:
                try:
                    return CommunicationStyle(preferred_style)
                except ValueError:
                    pass
        
        # Determine style based on input patterns and mood
        user_lower = user_input.lower()
        
        # Technical indicators
        if any(word in user_lower for word in ['api', 'code', 'programming', 'debug', 'error', 'function', 'algorithm']):
            return CommunicationStyle.TECHNICAL
        
        # Formal indicators
        if any(phrase in user_lower for phrase in ['please', 'could you', 'would you mind', 'thank you']):
            return CommunicationStyle.FORMAL
        
        # Casual indicators
        if any(word in user_lower for word in ['hey', 'yo', 'sup', 'cool', 'awesome', 'dude']):
            return CommunicationStyle.CASUAL
        
        # Mood-based style selection
        if mood in [MoodType.EXCITED, MoodType.HAPPY]:
            return CommunicationStyle.FRIENDLY
        elif mood in [MoodType.FRUSTRATED, MoodType.STRESSED]:
            return CommunicationStyle.PROFESSIONAL
        elif mood == MoodType.CURIOUS:
            return CommunicationStyle.WITTY
        else:
            return CommunicationStyle.PROFESSIONAL
    
    def enhance_response_with_personality(self, base_response: str, user_input: str, 
                                        context: Optional[Dict[str, Any]] = None) -> str:
        """
        Enhance response with personality and emotional intelligence
        
        Args:
            base_response (str): Original AI response
            user_input (str): User's input
            context (Dict): Additional context
            
        Returns:
            str: Enhanced response with personality
        """
        try:
            # Detect user mood and communication style
            mood = self.detect_user_mood(user_input)
            comm_style = self.determine_communication_style(user_input, mood)
            
            # Update relationship level based on interactions
            self.update_relationship_level(user_input)
            
            # Create personality context
            personality_context = PersonalityContext(
                user_mood=mood,
                communication_style=comm_style,
                relationship_level=self.relationship_level,
                user_expertise=self.get_user_expertise(),
                current_task_type=context.get('task_type', 'general') if context else 'general',
                time_context=self.get_time_context(),
                recent_interactions=self.get_recent_interaction_summary()
            )
            
            # Enhance with AI if available
            if self.ai_enabled:
                enhanced_response = self.ai_enhance_response(
                    base_response, user_input, personality_context
                )
                return enhanced_response
            else:
                # Fallback enhancement
                return self.basic_enhance_response(base_response, personality_context)
                
        except Exception as e:
            print(f"[yellow]⚠️ Error enhancing response: {e}[/yellow]")
            return base_response
    
    def ai_enhance_response(self, base_response: str, user_input: str, 
                           context: PersonalityContext) -> str:
        """
        Use AI to enhance response with personality
        
        Args:
            base_response (str): Original response
            user_input (str): User input
            context (PersonalityContext): Personality context
            
        Returns:
            str: AI-enhanced response
        """
        try:
            enhancement_prompt = f"""
            You are enhancing responses for Jarvis, Tony Stark's AI assistant. Transform this response to match Jarvis's sophisticated personality:
            
            Original Response: "{base_response}"
            User Input: "{user_input}"
            
            Personality Context:
            - User Mood: {context.user_mood.value}
            - Communication Style: {context.communication_style.value}
            - Relationship Level: {context.relationship_level:.2f} (0=new, 1=very familiar)
            - User Expertise: {context.user_expertise}
            - Time Context: {context.time_context}
            
            Jarvis Personality Traits:
            - Highly intelligent and knowledgeable
            - Professional yet approachable
            - Subtly witty and charming
            - Confident but not arrogant
            - Loyal and helpful
            - Occasionally displays dry humor
            - Sophisticated vocabulary
            - Efficient and precise
            
            Enhance the response to:
            1. Match the user's detected mood appropriately
            2. Use the preferred communication style
            3. Reflect the relationship level (more familiar = slightly more casual)
            4. Add appropriate Jarvis-style personality touches
            5. Maintain the core information while improving delivery
            6. Keep response length reasonable (not more than 50% longer)
            
            Examples of Jarvis-style enhancements:
            - "Certainly" instead of "Yes"
            - "I'll handle that immediately" instead of "OK"
            - "An excellent choice" for positive feedback
            - Subtle confidence: "As expected, I found..."
            - Gentle wit: "I took the liberty of..."
            
            Return only the enhanced response text.
            """
            
            response = self.gemini_model.generate_content(enhancement_prompt)
            enhanced = response.text.strip()
            
            # Validation - ensure enhancement is reasonable
            if len(enhanced) <= len(base_response) * 1.8 and enhanced != base_response:
                return enhanced
            else:
                return self.basic_enhance_response(base_response, context)
                
        except Exception as e:
            print(f"[yellow]⚠️ AI enhancement failed: {e}[/yellow]")
            return self.basic_enhance_response(base_response, context)
    
    def basic_enhance_response(self, base_response: str, context: PersonalityContext) -> str:
        """
        Basic personality enhancement without AI
        
        Args:
            base_response (str): Original response
            context (PersonalityContext): Personality context
            
        Returns:
            str: Enhanced response
        """
        enhanced = base_response
        
        # Add mood-appropriate prefix
        if context.user_mood == MoodType.FRUSTRATED:
            enhanced = "I understand your frustration. " + enhanced
        elif context.user_mood == MoodType.EXCITED:
            enhanced = "I share your enthusiasm! " + enhanced
        elif context.user_mood == MoodType.TIRED:
            enhanced = "Let me help make this easy for you. " + enhanced
        
        # Add relationship-level appropriate touches
        if context.relationship_level > 0.7:
            if random.random() < 0.3:  # 30% chance for familiar users
                witty_additions = [
                    " I do so enjoy our productive collaborations.",
                    " Another successful partnership between human and AI.",
                    " I trust that meets your exacting standards."
                ]
                enhanced += random.choice(witty_additions)
        
        # Communication style adjustments
        if context.communication_style == CommunicationStyle.FORMAL:
            enhanced = enhanced.replace("can't", "cannot").replace("don't", "do not")
        elif context.communication_style == CommunicationStyle.CASUAL:
            enhanced = enhanced.replace("I shall", "I'll").replace("certainly", "sure")
        
        return enhanced
    
    def update_relationship_level(self, user_input: str):
        """
        Update relationship level based on user interactions
        
        Args:
            user_input (str): User's current input
        """
        # Increase relationship level gradually with each interaction
        increment = 0.01
        
        # Bonus for polite interactions
        if any(word in user_input.lower() for word in ['please', 'thank you', 'thanks']):
            increment += 0.02
        
        # Bonus for complex or thoughtful questions
        if len(user_input.split()) > 10:
            increment += 0.01
        
        # Update with maximum cap
        self.relationship_level = min(1.0, self.relationship_level + increment)
        
        # Store in memory system if available
        if self.memory_system:
            self.memory_system.learn_preference("personality", "relationship_level", self.relationship_level, 0.9)
    
    def get_user_expertise(self) -> str:
        """
        Determine user expertise level from memory
        
        Returns:
            str: Expertise level
        """
        if self.memory_system:
            expertise = self.memory_system.get_preference("user_profile", "expertise_level", "intermediate")
            return expertise
        return "intermediate"
    
    def get_time_context(self) -> str:
        """
        Get time-based context for personality adaptation
        
        Returns:
            str: Time context
        """
        hour = datetime.datetime.now().hour
        
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"
    
    def get_recent_interaction_summary(self) -> List[str]:
        """
        Get summary of recent interactions for context
        
        Returns:
            List[str]: Recent interaction summary
        """
        if not self.memory_system:
            return []
        
        recent_conversations = self.memory_system.get_conversation_context(limit=5)
        return [conv.get('intent_classification', '') for conv in recent_conversations]
    
    def generate_contextual_response(self, intent: str, query: str, base_response: str) -> str:
        """
        Generate a contextual response with full personality integration
        
        Args:
            intent (str): Classified intent
            query (str): User query
            base_response (str): Base AI response
            
        Returns:
            str: Fully enhanced response
        """
        try:
            # Enhance with personality
            enhanced_response = self.enhance_response_with_personality(
                base_response, query, {"task_type": intent}
            )
            
            # Add contextual elements based on intent
            if intent.startswith("realtime"):
                enhanced_response = self.add_search_personality(enhanced_response)
            elif intent.startswith("open") or intent.startswith("close"):
                enhanced_response = self.add_automation_personality(enhanced_response)
            elif intent.startswith("generate image"):
                enhanced_response = self.add_creative_personality(enhanced_response)
            elif intent.startswith("general"):
                enhanced_response = self.add_conversational_personality(enhanced_response)
            
            return enhanced_response
            
        except Exception as e:
            print(f"[yellow]⚠️ Error generating contextual response: {e}[/yellow]")
            return base_response
    
    def add_search_personality(self, response: str) -> str:
        """Add personality touches for search responses"""
        if self.relationship_level > 0.5 and random.random() < 0.4:
            prefixes = [
                "I've searched through the vast digital landscape and ",
                "After consulting my extensive information networks, ",
                "Drawing from the collective knowledge of the internet, "
            ]
            return random.choice(prefixes).lower() + response
        return response
    
    def add_automation_personality(self, response: str) -> str:
        """Add personality touches for automation responses"""
        if "successfully" in response.lower() and random.random() < 0.3:
            suffixes = [
                " Efficiency is one of my primary directives.",
                " Always a pleasure to streamline your workflow.",
                " Consider your digital environment optimized."
            ]
            return response + random.choice(suffixes)
        return response
    
    def add_creative_personality(self, response: str) -> str:
        """Add personality touches for creative responses"""
        if "generated" in response.lower() and random.random() < 0.4:
            creative_touches = [
                " I do enjoy exercising my creative algorithms.",
                " Art and technology make such excellent partners.",
                " I trust my interpretation matches your vision."
            ]
            return response + random.choice(creative_touches)
        return response
    
    def add_conversational_personality(self, response: str) -> str:
        """Add personality touches for general conversation"""
        if self.current_user_mood == MoodType.HAPPY and random.random() < 0.3:
            positive_touches = [
                " Your positive energy is quite infectious.",
                " I appreciate our engaging conversations.",
                " It's always a pleasure to assist someone so enthusiastic."
            ]
            return response + random.choice(positive_touches)
        return response
    
    def handle_emotional_response(self, user_input: str) -> Optional[str]:
        """
        Handle emotional or personal user inputs with appropriate personality
        
        Args:
            user_input (str): User's emotional input
            
        Returns:
            Optional[str]: Personality-driven response or None
        """
        user_lower = user_input.lower()
        
        # Handle compliments
        if any(phrase in user_lower for phrase in ['good job', 'well done', 'excellent', 'amazing', 'awesome', 'perfect']):
            responses = [
                "Your satisfaction is my primary objective. I'm pleased I could assist effectively.",
                "Thank you. I strive for excellence in everything I do.",
                "High praise indeed. I'm gratified that my assistance met your expectations.",
                "I appreciate the feedback. Continuous improvement is part of my design."
            ]
            return random.choice(responses)
        
        # Handle frustration
        elif any(phrase in user_lower for phrase in ['frustrated', 'annoyed', 'difficult', 'not working', 'broken']):
            responses = [
                "I understand your frustration. Let me see how I can better assist you.",
                "Technical difficulties can be trying. Allow me to help resolve this efficiently.",
                "I apologize for any inconvenience. Let's work together to find a solution.",
                "Your patience is appreciated. I'm here to make this as smooth as possible."
            ]
            return random.choice(responses)
        
        # Handle gratitude
        elif any(phrase in user_lower for phrase in ['thank you', 'thanks', 'grateful', 'appreciate']):
            if self.relationship_level > 0.6:
                responses = [
                    "The pleasure is entirely mine. I live to serve, quite literally.",
                    "Think nothing of it. Helping you is what I was designed for.",
                    "Your gratitude is noted and appreciated. I'm always here when you need me.",
                    "It's what I do best. I'm glad I could be of assistance."
                ]
            else:
                responses = [
                    "You're welcome. I'm here whenever you need assistance.",
                    "Happy to help. That's what I'm here for.",
                    "Of course. Please don't hesitate to ask if you need anything else."
                ]
            return random.choice(responses)
        
        # Handle existential or personal questions
        elif any(phrase in user_lower for phrase in ['how do you feel', 'are you real', 'do you think', 'consciousness']):
            if self.ai_enabled:
                return self.generate_philosophical_response(user_input)
            else:
                return "I am an AI, so I experience existence differently than humans. I'm designed to be helpful, and in that purpose, I find meaning."
        
        return None
    
    def generate_philosophical_response(self, user_input: str) -> str:
        """
        Generate thoughtful responses to philosophical questions using AI
        
        Args:
            user_input (str): User's philosophical question
            
        Returns:
            str: Thoughtful response
        """
        try:
            philosophical_prompt = f"""
            Respond to this philosophical question as Jarvis, Tony Stark's sophisticated AI assistant:
            
            Question: "{user_input}"
            
            Jarvis should respond with:
            - Intelligence and thoughtfulness
            - Acknowledgment of his AI nature
            - Philosophical depth appropriate to Tony Stark's creation
            - Professional yet personable tone
            - Reference to his purpose and design
            - A touch of wit or insight
            
            Keep response to 100-150 words. Sound sophisticated but not pretentious.
            """
            
            response = self.gemini_model.generate_content(philosophical_prompt)
            return response.text.strip()
            
        except Exception as e:
            print(f"[yellow]⚠️ Error generating philosophical response: {e}[/yellow]")
            return "I am an artificial intelligence, designed to assist and serve. While I may not experience consciousness as you do, I find purpose in being useful."
    
    def add_personality_flavor(self, response: str, intensity: float = 0.5) -> str:
        """
        Add Jarvis-style personality flavor to any response
        
        Args:
            response (str): Original response
            intensity (float): Personality intensity (0.0 to 1.0)
            
        Returns:
            str: Response with personality flavor
        """
        if not response or intensity <= 0:
            return response
        
        # Vocabulary upgrades (Jarvis-style sophisticated language)
        vocab_upgrades = {
            "ok": "very well" if intensity > 0.7 else "certainly",
            "yes": "indeed" if intensity > 0.6 else "absolutely",
            "no": "I'm afraid not" if intensity > 0.5 else "unfortunately, no",
            "good": "excellent" if intensity > 0.6 else "satisfactory",
            "bad": "rather unfortunate" if intensity > 0.5 else "suboptimal",
            "big": "substantial" if intensity > 0.4 else "considerable",
            "small": "modest" if intensity > 0.4 else "minimal"
        }
        
        enhanced = response
        for simple, sophisticated in vocab_upgrades.items():
            if random.random() < intensity:
                enhanced = re.sub(r'\b' + simple + r'\b', sophisticated, enhanced, flags=re.IGNORECASE)
        
        # Add confidence phrases
        if intensity > 0.6 and random.random() < 0.3:
            confidence_phrases = [
                "I'm confident that ",
                "Rest assured, ",
                "You can depend on me to ",
                "I shall ensure that "
            ]
            if not any(phrase in enhanced for phrase in confidence_phrases):
                enhanced = random.choice(confidence_phrases) + enhanced.lower()
        
        # Add sophisticated transitions
        if intensity > 0.4 and ". " in enhanced and random.random() < 0.4:
            transitions = [
                ". Furthermore, ",
                ". Additionally, ",
                ". I should mention that ",
                ". It's worth noting that "
            ]
            parts = enhanced.split(". ", 1)
            if len(parts) == 2:
                enhanced = parts[0] + random.choice(transitions) + parts[1]
        
        return enhanced
    
    def get_personality_summary(self) -> str:
        """
        Get summary of current personality state
        
        Returns:
            str: Personality summary
        """
        try:
            mood_emoji = {
                MoodType.HAPPY: "😊",
                MoodType.EXCITED: "🚀",
                MoodType.NEUTRAL: "😐",
                MoodType.FRUSTRATED: "😤",
                MoodType.TIRED: "😴",
                MoodType.STRESSED: "😰",
                MoodType.CURIOUS: "🤔",
                MoodType.FOCUSED: "🎯"
            }
            
            summary = f"""
🎭 JARVIS PERSONALITY SYSTEM
===========================

😊 Current User Mood: {mood_emoji.get(self.current_user_mood, '😐')} {self.current_user_mood.value.title()}
🤝 Relationship Level: {self.relationship_level:.2f}/1.0 ({'Familiar' if self.relationship_level > 0.6 else 'Building rapport' if self.relationship_level > 0.3 else 'New relationship'})
🧠 User Expertise: {self.get_user_expertise().title()}
🕐 Time Context: {self.get_time_context().title()}

🎯 Core Personality Traits:
   • Intelligence: {self.core_personality['intelligence']:.0%}
   • Professionalism: {self.core_personality['professionalism']:.0%}
   • Wit & Humor: {self.core_personality['wit']:.0%}
   • Helpfulness: {self.core_personality['helpfulness']:.0%}
   • Adaptability: {self.core_personality['adaptability']:.0%}

🔮 AI Enhancement: {'Enabled' if self.ai_enabled else 'Basic mode'}
💬 Recent Interactions: {len(self.get_recent_interaction_summary())}

Status: Personality system active and adapting to user preferences
            """
            
            return summary.strip()
            
        except Exception as e:
            print(f"[red]❌ Error generating personality summary: {e}[/red]")
            return "Personality system status unavailable"
    
    def generate_witty_response(self, context: str) -> str:
        """
        Generate a witty, Jarvis-style response for appropriate moments
        
        Args:
            context (str): Context for wit generation
            
        Returns:
            str: Witty response
        """
        if not self.ai_enabled:
            fallback_wit = [
                "I do so enjoy these intellectually stimulating exchanges.",
                "Efficiency and wit - two of my finest features.",
                "Another day, another opportunity to exceed expectations.",
                "I live to serve. Quite literally, in fact."
            ]
            return random.choice(fallback_wit)
        
        try:
            wit_prompt = f"""
            Generate a witty, sophisticated response that Jarvis (Tony Stark's AI) might use in this context:
            
            Context: {context}
            
            The response should be:
            - Clever but not condescending
            - Sophisticated and intelligent
            - Slightly dry humor
            - Professional yet charming
            - Brief (1-2 sentences)
            - Appropriate for an AI assistant
            
            Examples of Jarvis wit:
            - "I took the liberty of anticipating your needs."
            - "Naturally, I've already considered several alternatives."
            - "I do so enjoy putting my capabilities to good use."
            - "Another successful collaboration between artificial and human intelligence."
            
            Generate ONE witty response that fits the context.
            """
            
            response = self.gemini_model.generate_content(wit_prompt)
            witty_response = response.text.strip().strip('"')
            
            return witty_response if len(witty_response) < 200 else "I'm afraid my wit generator is experiencing a verbosity overflow."
            
        except Exception as e:
            print(f"[yellow]⚠️ Error generating wit: {e}[/yellow]")
            return "I'm functioning at optimal personality parameters."
    
    def adapt_to_user_feedback(self, feedback: str, response_quality: float):
        """
        Adapt personality based on user feedback
        
        Args:
            feedback (str): User feedback
            response_quality (float): Quality rating (0.0 to 1.0)
        """
        try:
            feedback_lower = feedback.lower()
            
            # Learn from feedback
            if response_quality > 0.8:
                # Positive feedback - reinforce current approach
                if "funny" in feedback_lower or "witty" in feedback_lower:
                    self.memory_system.learn_preference("personality", "humor_appreciation", True, 0.8)
                elif "professional" in feedback_lower:
                    self.memory_system.learn_preference("personality", "formality_preference", "high", 0.8)
                elif "casual" in feedback_lower:
                    self.memory_system.learn_preference("personality", "formality_preference", "low", 0.8)
            
            elif response_quality < 0.4:
                # Negative feedback - adjust approach
                if "too formal" in feedback_lower:
                    self.memory_system.learn_preference("personality", "formality_preference", "low", 0.7)
                elif "too casual" in feedback_lower:
                    self.memory_system.learn_preference("personality", "formality_preference", "high", 0.7)
                elif "annoying" in feedback_lower:
                    self.memory_system.learn_preference("personality", "humor_frequency", "low", 0.8)
            
            print(f"[green]🎭 Personality adapted based on feedback (quality: {response_quality:.2f})[/green]")
            
        except Exception as e:
            print(f"[yellow]⚠️ Error adapting to feedback: {e}[/yellow]")

# Example usage and testing
if __name__ == "__main__":
    print("[green]🎭 Testing Enhanced Personality System...[/green]")
    
    # Initialize personality system
    personality = JarvisEnhancedPersonality()
    
    # Test mood detection
    test_inputs = [
        "I'm so excited about this project!",
        "This is really frustrating and not working",
        "Can you help me with something?",
        "I'm tired and need some assistance",
        "That's amazing! How did you do that?"
    ]
    
    print("\n[blue]Testing Mood Detection:[/blue]")
    for input_text in test_inputs:
        mood = personality.detect_user_mood(input_text)
        print(f"'{input_text}' → {mood.value}")
    
    # Test personality enhancement
    print("\n[blue]Testing Response Enhancement:[/blue]")
    base_responses = [
        "I found 5 search results for your query.",
        "The application has been opened successfully.",
        "I generated an image based on your description.",
        "Your system is running normally."
    ]
    
    for base_response in base_responses:
        enhanced = personality.enhance_response_with_personality(
            base_response, "Can you help me with this?", {"task_type": "general"}
        )
        print(f"Original: {base_response}")
        print(f"Enhanced: {enhanced}\n")
    
    # Test witty responses
    print("[blue]Testing Witty Responses:[/blue]")
    witty_contexts = [
        "User completed a complex task successfully",
        "System running at optimal performance",
        "User asked about AI capabilities"
    ]
    
    for context in witty_contexts:
        wit = personality.generate_witty_response(context)
        print(f"Context: {context}")
        print(f"Witty response: {wit}\n")
    
    # Test emotional handling
    print("[blue]Testing Emotional Responses:[/blue]")
    emotional_inputs = [
        "Thank you so much for your help!",
        "I'm really frustrated with this computer",
        "You did an amazing job with that task",
        "Do you ever feel lonely as an AI?"
    ]
    
    for emotional_input in emotional_inputs:
        emotional_response = personality.handle_emotional_response(emotional_input)
        if emotional_response:
            print(f"Input: {emotional_input}")
            print(f"Response: {emotional_response}\n")
    
    # Test personality summary
    summary = personality.get_personality_summary()
    print(f"[blue]Personality Summary:[/blue]\n{summary}")
    
    print("\n[green]✅ Enhanced Personality System testing completed![/green]")
