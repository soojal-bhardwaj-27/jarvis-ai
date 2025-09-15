#!/usr/bin/env python3
"""
Jarvis AI Assistant - Proactive Intelligence System
==================================================

This module implements advanced proactive AI capabilities:
- Predictive task suggestions based on user patterns
- Context-aware assistance and automation
- Intelligent notifications and reminders
- Adaptive learning and improvement
- Real-time monitoring and insights
"""

import asyncio
import threading
import time
import datetime
import json
import os
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass
import google.generativeai as genai
from dotenv import load_dotenv
from rich import print
import schedule
import psutil
import os
import pygame

load_dotenv()

@dataclass
class ProactiveTask:
    """Represents a proactive task or suggestion"""
    id: str
    title: str
    description: str
    priority: float  # 0.0 to 1.0
    suggested_time: datetime.datetime
    task_type: str  # 'reminder', 'automation', 'information', 'suggestion'
    action_data: Dict[str, Any]
    created_at: datetime.datetime

@dataclass
class UserContext:
    """Current user context information"""
    current_activity: str
    location: str
    time_of_day: str
    recent_intents: List[str]
    system_status: Dict[str, Any]
    productivity_mode: bool

class JarvisProactiveAssistant:
    def __init__(self, memory_system=None):
        """
        Initialize proactive AI assistant
        
        Args:
            memory_system: Advanced memory system instance
        """
        self.memory_system = memory_system
        self.is_monitoring = False
        self.notification_callbacks: List[Callable] = []
        self.proactive_tasks: List[ProactiveTask] = []
        
        # Initialize Google AI Studio
        self.google_api_key = os.getenv("GOOGLE_AI_API_KEY")
        print(f"[DEBUG] GOOGLE_AI_API_KEY: {self.google_api_key}")
        if self.google_api_key:
            genai.configure(api_key=self.google_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            self.ai_enabled = True
            print("[green]🚀 Proactive AI Assistant with Google AI Studio initialized![/green]")
        else:
            self.ai_enabled = False
            print("[yellow]⚠️ Proactive AI running without Google AI Studio[/yellow]")
        
        # Start background monitoring
        self.start_monitoring()
    
    def start_monitoring(self):
        """Start background monitoring for proactive assistance"""
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        monitor_thread.start()
        
        print("[cyan]👁️ Proactive monitoring started[/cyan]")
    
    def stop_monitoring(self):
        """Stop background monitoring"""
        self.is_monitoring = False
        print("[yellow]🛑 Proactive monitoring stopped[/yellow]")
    
    def _monitoring_loop(self):
        """Main monitoring loop that runs in background"""
        while self.is_monitoring:
            try:
                # Check every 30 seconds for proactive opportunities
                self.check_proactive_opportunities()
                time.sleep(30)
                
            except Exception as e:
                print(f"[red]❌ Error in monitoring loop: {e}[/red]")
                time.sleep(60)  # Wait longer on error
    
    def check_proactive_opportunities(self):
        """Check for proactive assistance opportunities"""
        try:
            current_context = self.get_current_context()
            
            # Generate proactive suggestions using AI
            if self.ai_enabled:
                suggestions = self.generate_intelligent_suggestions(current_context)
                
                for suggestion in suggestions:
                    self.add_proactive_task(suggestion)
            
            # Check system health and suggest optimizations
            self.check_system_health()
            
            # Check for time-based reminders
            self.check_time_based_tasks()
            
        except Exception as e:
            print(f"[yellow]⚠️ Error checking proactive opportunities: {e}[/yellow]")
    
    def get_current_context(self) -> UserContext:
        """
        Get current user context for proactive assistance
        
        Returns:
            UserContext: Current context information
        """
        try:
            current_time = datetime.datetime.now()
            
            # Determine time of day
            hour = current_time.hour
            if 6 <= hour < 12:
                time_of_day = "morning"
            elif 12 <= hour < 17:
                time_of_day = "afternoon"
            elif 17 <= hour < 21:
                time_of_day = "evening"
            else:
                time_of_day = "night"
            
            # Get recent intents from memory
            recent_intents = []
            if self.memory_system:
                recent_conversations = self.memory_system.get_conversation_context(limit=5)
                recent_intents = [conv.get('intent_classification', '') for conv in recent_conversations]
            
            # Get system status
            system_status = {
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory_percent': psutil.virtual_memory().percent,
                'disk_percent': psutil.disk_usage('/').percent if os.name == 'posix' else psutil.disk_usage('C:').percent,
                'active_processes': len(psutil.pids())
            }
            
            # Determine productivity mode (high system usage or work hours)
            productivity_mode = (
                (9 <= hour <= 17) or  # Work hours
                system_status['cpu_percent'] > 70 or  # High CPU usage
                len([p for p in psutil.process_iter() if 'code' in p.name().lower() or 'studio' in p.name().lower()]) > 0  # Dev tools running
            )
            
            return UserContext(
                current_activity="working" if productivity_mode else "general",
                location="local",  # Could be enhanced with location services
                time_of_day=time_of_day,
                recent_intents=recent_intents,
                system_status=system_status,
                productivity_mode=productivity_mode
            )
            
        except Exception as e:
            print(f"[red]❌ Error getting current context: {e}[/red]")
            return UserContext("unknown", "local", "day", [], {}, False)
    
    def generate_intelligent_suggestions(self, context: UserContext) -> List[ProactiveTask]:
        """
        Generate intelligent proactive suggestions using AI
        
        Args:
            context (UserContext): Current user context
            
        Returns:
            List[ProactiveTask]: Generated suggestions
        """
        if not self.ai_enabled:
            return []
        
        try:
            # Create AI prompt for proactive suggestions
            suggestion_prompt = f"""
            You are Jarvis, Tony Stark's AI assistant. Based on the current context, generate 2-3 proactive, intelligent suggestions:
            
            Current Context:
            - Time of day: {context.time_of_day}
            - Activity mode: {context.current_activity}
            - Productivity mode: {context.productivity_mode}
            - Recent user intents: {context.recent_intents}
            - System status: CPU {context.system_status.get('cpu_percent', 0):.1f}%, Memory {context.system_status.get('memory_percent', 0):.1f}%
            - Current time: {datetime.datetime.now().strftime('%H:%M on %A, %B %d')}
            
            Generate suggestions that are:
            1. Contextually intelligent and helpful
            2. Time-appropriate and relevant
            3. Proactive but not intrusive
            4. Actionable and specific
            5. Sound like something Tony Stark's Jarvis would suggest
            
            Consider:
            - System optimization if CPU/memory is high
            - Time-based suggestions (morning routines, end-of-day tasks)
            - Productivity enhancements during work hours
            - Information updates and alerts
            - Automation opportunities
            
            Return as JSON array with objects containing:
            {{"title": "Brief title", "description": "Detailed description", "priority": 0.8, "type": "suggestion|automation|information|reminder"}}
            
            Example: [{{"title": "System Optimization", "description": "I notice high CPU usage. Would you like me to close unnecessary applications?", "priority": 0.9, "type": "automation"}}]
            """
            
            response = self.gemini_model.generate_content(suggestion_prompt)
            suggestions_text = response.text.strip()
            
            # Parse AI response
            try:
                # Extract JSON from response
                import re
                json_match = re.search(r'\[.*\]', suggestions_text, re.DOTALL)
                if json_match:
                    suggestions_data = json.loads(json_match.group())
                else:
                    suggestions_data = json.loads(suggestions_text)
                
                tasks = []
                for i, suggestion in enumerate(suggestions_data):
                    task = ProactiveTask(
                        id=f"proactive_{int(time.time())}_{i}",
                        title=suggestion.get('title', 'Suggestion'),
                        description=suggestion.get('description', ''),
                        priority=suggestion.get('priority', 0.5),
                        suggested_time=datetime.datetime.now(),
                        task_type=suggestion.get('type', 'suggestion'),
                        action_data=suggestion,
                        created_at=datetime.datetime.now()
                    )
                    tasks.append(task)
                
                return tasks
                
            except (json.JSONDecodeError, KeyError) as e:
                print(f"[yellow]⚠️ Could not parse AI suggestions: {e}[/yellow]")
                return []
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating intelligent suggestions: {e}[/yellow]")
            return []
    
    def check_system_health(self):
        """Check system health and suggest optimizations"""
        try:
            # Get system metrics
            cpu_percent = psutil.cpu_percent(interval=1)
            memory_percent = psutil.virtual_memory().percent
            
            # High resource usage alerts
            if cpu_percent > 80:
                self.create_system_alert(
                    "High CPU Usage Detected",
                    f"CPU usage is at {cpu_percent:.1f}%. Would you like me to help identify and close resource-heavy applications?",
                    priority=0.9,
                    task_type="automation"
                )
            
            if memory_percent > 85:
                self.create_system_alert(
                    "High Memory Usage",
                    f"Memory usage is at {memory_percent:.1f}%. I can help free up memory by closing unused applications.",
                    priority=0.8,
                    task_type="automation"
                )
            
            # Low disk space warning
            disk_usage = psutil.disk_usage('C:' if os.name == 'nt' else '/')
            disk_percent = (disk_usage.used / disk_usage.total) * 100
            
            if disk_percent > 90:
                self.create_system_alert(
                    "Low Disk Space",
                    f"Disk space is {disk_percent:.1f}% full. I can help clean up temporary files and find large files to remove.",
                    priority=0.7,
                    task_type="automation"
                )
                
        except Exception as e:
            print(f"[yellow]⚠️ Error checking system health: {e}[/yellow]")
    
    def check_time_based_tasks(self):
        """Check for time-based proactive tasks"""
        try:
            current_time = datetime.datetime.now()
            hour = current_time.hour
            minute = current_time.minute
            
            # Morning briefing (9:00 AM)
            if hour == 9 and minute == 0:
                self.create_time_based_task(
                    "Morning Briefing",
                    "Good morning! Would you like me to provide your daily briefing with weather, news, and schedule?",
                    priority=0.8
                )
            
            # Lunch break reminder (12:30 PM)
            elif hour == 12 and minute == 30:
                self.create_time_based_task(
                    "Lunch Break Reminder",
                    "It's lunch time! Remember to take a break. Would you like me to find nearby restaurants or recipes?",
                    priority=0.6
                )
            
            # End of workday (6:00 PM)
            elif hour == 18 and minute == 0:
                self.create_time_based_task(
                    "End of Day Summary",
                    "End of workday! Would you like me to help you wrap up tasks or prepare for tomorrow?",
                    priority=0.7
                )
            
            # Evening wind-down (9:00 PM)
            elif hour == 21 and minute == 0:
                self.create_time_based_task(
                    "Evening Wind-down",
                    "Time to wind down! I can help you set tomorrow's reminders or find relaxing content.",
                    priority=0.5
                )
                
        except Exception as e:
            print(f"[yellow]⚠️ Error checking time-based tasks: {e}[/yellow]")
    
    def create_system_alert(self, title: str, description: str, priority: float, task_type: str):
        """Create a system health alert"""
        task = ProactiveTask(
            id=f"alert_{int(time.time())}",
            title=title,
            description=description,
            priority=priority,
            suggested_time=datetime.datetime.now(),
            task_type=task_type,
            action_data={"alert_type": "system_health"},
            created_at=datetime.datetime.now()
        )
        self.add_proactive_task(task)
    
    def create_time_based_task(self, title: str, description: str, priority: float):
        """Create a time-based proactive task"""
        task = ProactiveTask(
            id=f"time_{int(time.time())}",
            title=title,
            description=description,
            priority=priority,
            suggested_time=datetime.datetime.now(),
            task_type="reminder",
            action_data={"time_based": True},
            created_at=datetime.datetime.now()
        )
        self.add_proactive_task(task)
    
    def add_proactive_task(self, task: ProactiveTask):
        """Add a proactive task to the queue"""
        # Check if similar task already exists (avoid duplicates)
        existing = [t for t in self.proactive_tasks if t.title == task.title]
        if existing:
            return
        
        self.proactive_tasks.append(task)
        
        # Trigger notifications for high-priority tasks
        if task.priority > 0.8:
            self.trigger_notification(task)
        
        print(f"[cyan]💡 Proactive task added: {task.title}[/cyan]")
    
    def trigger_notification(self, task: ProactiveTask):
        """Trigger notification for a proactive task"""
        print(f"[cyan]🔔 Triggering notification for task: {task.description}[/cyan]")
        
        # Play sound for reminders
        if task.task_type == "reminder":
            sound_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "simple_beep.mp3")
            if os.path.exists(sound_file):
                try:
                    pygame.mixer.music.load(sound_file)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        pygame.time.Clock().tick(10) # Limit CPU usage
                except Exception as e:
                    print(f"[red]❌ Error playing sound: {e}[/red]")
            else:
                print(f"[red]❌ Sound file not found: {sound_file}[/red]")

        for callback in self.notification_callbacks:
            try:
                callback(task)
            except Exception as e:
                print(f"[red]❌ Error triggering notification: {e}[/red]")
    
    def register_notification_callback(self, callback: Callable[[ProactiveTask], None]):
        """Register a callback for proactive notifications"""
        self.notification_callbacks.append(callback)
    
    def get_pending_tasks(self, limit: int = 10) -> List[ProactiveTask]:
        """
        Get pending proactive tasks sorted by priority
        
        Args:
            limit (int): Maximum number of tasks to return
            
        Returns:
            List[ProactiveTask]: Pending tasks
        """
        # Sort by priority (highest first) and recency
        sorted_tasks = sorted(
            self.proactive_tasks,
            key=lambda t: (t.priority, t.created_at),
            reverse=True
        )
        
        return sorted_tasks[:limit]
    
    def execute_proactive_task(self, task_id: str, automation_system=None) -> str:
        """
        Execute a proactive task
        
        Args:
            task_id (str): Task ID to execute
            automation_system: Automation system for task execution
            
        Returns:
            str: Execution result
        """
        try:
            # Find the task
            task = next((t for t in self.proactive_tasks if t.id == task_id), None)
            if not task:
                return f"Task {task_id} not found"
            
            result = ""
            
            # Execute based on task type
            if task.task_type == "automation" and automation_system:
                if "system_health" in task.action_data:
                    # System optimization task
                    if "CPU" in task.title:
                        result = automation_system.get_running_processes()
                    elif "Memory" in task.title:
                        result = "Memory optimization suggestions provided"
                    elif "Disk" in task.title:
                        result = automation_system.get_disk_space()
                
            elif task.task_type == "reminder":
                result = f"Reminder acknowledged: {task.description}"
            
            elif task.task_type == "information":
                result = f"Information provided: {task.description}"
            
            else:
                result = f"Suggestion noted: {task.description}"
            
            # Remove completed task
            self.proactive_tasks = [t for t in self.proactive_tasks if t.id != task_id]
            
            return result
            
        except Exception as e:
            print(f"[red]❌ Error executing proactive task: {e}[/red]")
            return f"Error executing task: {str(e)}"
    
    def generate_intelligent_suggestions(self, context: UserContext) -> List[ProactiveTask]:
        """
        Generate intelligent suggestions using AI based on context
        
        Args:
            context (UserContext): Current user context
            
        Returns:
            List[ProactiveTask]: Generated suggestions
        """
        if not self.ai_enabled:
            return []
        
        try:
            # Create context-aware prompt
            suggestion_prompt = f"""
            You are Jarvis, an advanced AI assistant. Based on the current context, generate intelligent proactive suggestions:
            
            Context Analysis:
            - Time: {context.time_of_day} ({datetime.datetime.now().strftime('%H:%M %A')})
            - Activity: {context.current_activity}
            - Productivity mode: {context.productivity_mode}
            - Recent user patterns: {context.recent_intents}
            - System status: CPU {context.system_status.get('cpu_percent', 0):.1f}%, Memory {context.system_status.get('memory_percent', 0):.1f}%
            
            Generate 1-2 intelligent, contextual suggestions that would be valuable right now. Consider:
            
            1. Time-appropriate assistance (morning setup, work breaks, evening wrap-up)
            2. System optimization opportunities
            3. Productivity enhancements
            4. Information that might be useful
            5. Automation possibilities
            
            Return as JSON array with format:
            [{{"title": "Brief Title", "description": "Helpful description", "priority": 0.1-1.0, "type": "automation|information|reminder|suggestion"}}]
            
            Keep suggestions practical and immediately useful.
            """
            
            response = self.gemini_model.generate_content(suggestion_prompt)
            suggestions_text = response.text.strip()
            
            # Parse response
            try:
                import re
                json_match = re.search(r'\[.*\]', suggestions_text, re.DOTALL)
                if json_match:
                    suggestions_data = json.loads(json_match.group())
                else:
                    suggestions_data = json.loads(suggestions_text)
                
                tasks = []
                for i, suggestion in enumerate(suggestions_data):
                    task = ProactiveTask(
                        id=f"ai_suggestion_{int(time.time())}_{i}",
                        title=suggestion.get('title', 'AI Suggestion'),
                        description=suggestion.get('description', ''),
                        priority=suggestion.get('priority', 0.5),
                        suggested_time=datetime.datetime.now(),
                        task_type=suggestion.get('type', 'suggestion'),
                        action_data={"ai_generated": True, "context": context.__dict__},
                        created_at=datetime.datetime.now()
                    )
                    tasks.append(task)
                
                return tasks
                
            except (json.JSONDecodeError, KeyError):
                return []
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating AI suggestions: {e}[/yellow]")
            return []
    
    def analyze_productivity_patterns(self) -> Dict[str, Any]:
        """
        Analyze productivity patterns and provide insights
        
        Returns:
            Dict: Productivity analysis
        """
        if not self.ai_enabled or not self.memory_system:
            return {}
        
        try:
            # Get user patterns from memory
            patterns = self.memory_system.analyze_user_patterns()
            
            # Create AI analysis prompt
            analysis_prompt = f"""
            Analyze these user interaction patterns and provide productivity insights:
            
            User Data:
            {json.dumps(patterns, indent=2)}
            
            Provide analysis in JSON format with:
            1. productivity_score: Overall productivity rating (0-100)
            2. peak_hours: Most productive hours of the day
            3. common_distractions: Patterns that might indicate distractions
            4. optimization_suggestions: Specific ways to improve productivity
            5. automation_opportunities: Tasks that could be automated
            6. focus_recommendations: Suggestions for maintaining focus
            
            Base analysis on actual data patterns and provide actionable insights.
            """
            
            response = self.gemini_model.generate_content(analysis_prompt)
            analysis_text = response.text.strip()
            
            try:
                analysis = json.loads(analysis_text)
                return analysis
            except json.JSONDecodeError:
                return {"analysis_text": analysis_text}
                
        except Exception as e:
            print(f"[yellow]⚠️ Error analyzing productivity: {e}[/yellow]")
            return {}
    
    def predict_next_user_action(self) -> Optional[str]:
        """
        Predict what the user might want to do next based on patterns
        
        Returns:
            Optional[str]: Predicted action or None
        """
        if not self.ai_enabled or not self.memory_system:
            return None
        
        try:
            # Get recent conversation context
            recent_context = self.memory_system.get_conversation_context(limit=10)
            current_time = datetime.datetime.now()
            
            if not recent_context:
                return None
            
            # Create prediction prompt
            prediction_prompt = f"""
            Based on this user's recent interaction patterns, predict what they might want to do next:
            
            Recent Interactions:
            {json.dumps(recent_context[-5:], indent=2)}
            
            Current Context:
            - Time: {current_time.strftime('%H:%M on %A')}
            - Recent pattern analysis
            
            Predict the most likely next action or request. Consider:
            1. Sequential patterns in their requests
            2. Time-based routines
            3. Task completion flows
            4. Common follow-up actions
            
            Return a single, specific prediction string or "None" if no clear pattern.
            Example: "search for weather", "open development tools", "generate another image"
            """
            
            response = self.gemini_model.generate_content(prediction_prompt)
            prediction = response.text.strip().strip('"').lower()
            
            if prediction and prediction != "none" and len(prediction) < 100:
                return prediction
            else:
                return None
                
        except Exception as e:
            print(f"[yellow]⚠️ Error predicting next action: {e}[/yellow]")
            return None
    
    def generate_daily_briefing(self) -> str:
        """
        Generate a comprehensive daily briefing using AI
        
        Returns:
            str: Daily briefing
        """
        if not self.ai_enabled:
            return "Daily briefing requires Google AI Studio integration."
        
        try:
            current_time = datetime.datetime.now()
            context = self.get_current_context()
            
            # Get system info
            system_info = {
                'cpu': context.system_status.get('cpu_percent', 0),
                'memory': context.system_status.get('memory_percent', 0),
                'processes': context.system_status.get('active_processes', 0)
            }
            
            briefing_prompt = f"""
            Create a comprehensive daily briefing for Jarvis AI assistant user:
            
            Current Context:
            - Date & Time: {current_time.strftime('%A, %B %d, %Y at %H:%M')}
            - System Status: CPU {system_info['cpu']:.1f}%, Memory {system_info['memory']:.1f}%
            - Active Processes: {system_info['processes']}
            - User Activity Level: {context.current_activity}
            
            Create a briefing that includes:
            1. Personalized greeting appropriate for time of day
            2. System status summary
            3. Suggested priorities for the day
            4. Available assistance capabilities
            5. Any recommended optimizations or actions
            6. Motivational or helpful note
            
            Style: Professional, intelligent, and helpful like Tony Stark's Jarvis
            Length: 200-300 words
            """
            
            response = self.gemini_model.generate_content(briefing_prompt)
            briefing = response.text.strip()
            
            return briefing
            
        except Exception as e:
            print(f"[red]❌ Error generating daily briefing: {e}[/red]")
            return f"I encountered an error generating your briefing: {str(e)}"
    
    def get_proactive_summary(self) -> str:
        """
        Get summary of proactive assistant status
        
        Returns:
            str: Status summary
        """
        try:
            pending_count = len(self.proactive_tasks)
            high_priority_count = len([t for t in self.proactive_tasks if t.priority > 0.7])
            
            summary = f"""
🚀 Proactive Assistant Status
============================
🔄 Monitoring: {'Active' if self.is_monitoring else 'Inactive'}
💡 Pending Tasks: {pending_count}
🔥 High Priority: {high_priority_count}
🧠 AI Insights: {'Enabled' if self.ai_enabled else 'Disabled'}
📊 Callbacks Registered: {len(self.notification_callbacks)}

Background Services:
- System health monitoring
- Time-based task scheduling
- Pattern analysis and prediction
- Intelligent suggestion generation

Last Check: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            if pending_count > 0:
                summary += "\n\nRecent Suggestions:"
                for task in self.get_pending_tasks(limit=3):
                    summary += f"\n• {task.title} (Priority: {task.priority:.1f})"
            
            return summary.strip()
            
        except Exception as e:
            print(f"[red]❌ Error getting proactive summary: {e}[/red]")
            return "Proactive assistant status unavailable"
    
    def clear_completed_tasks(self):
        """Clear old completed tasks"""
        cutoff_time = datetime.datetime.now() - datetime.timedelta(hours=24)
        initial_count = len(self.proactive_tasks)
        
        self.proactive_tasks = [
            task for task in self.proactive_tasks 
            if task.created_at > cutoff_time or task.priority > 0.8
        ]
        
        cleared_count = initial_count - len(self.proactive_tasks)
        if cleared_count > 0:
            print(f"[green]🧹 Cleared {cleared_count} old proactive tasks[/green]")

# Example usage and testing
if __name__ == "__main__":
    # Import memory system for testing
    import sys
    sys.path.append('.')
    from AdvancedMemory import JarvisAdvancedMemory
    
    print("[green]🚀 Testing Proactive AI Assistant...[/green]")
    
    # Initialize with memory system
    memory = JarvisAdvancedMemory()
    proactive = JarvisProactiveAssistant(memory_system=memory)
    
    # Test context gathering
    context = proactive.get_current_context()
    print(f"\n[blue]Current Context:[/blue]")
    print(f"Time of day: {context.time_of_day}")
    print(f"Activity: {context.current_activity}")
    print(f"Productivity mode: {context.productivity_mode}")
    print(f"System CPU: {context.system_status.get('cpu_percent', 0):.1f}%")
    
    # Test intelligent suggestions
    suggestions = proactive.generate_intelligent_suggestions(context)
    if suggestions:
        print(f"\n[blue]AI-Generated Suggestions:[/blue]")
        for suggestion in suggestions:
            print(f"• {suggestion.title}: {suggestion.description}")
    
    # Test daily briefing
    briefing = proactive.generate_daily_briefing()
    print(f"\n[blue]Daily Briefing:[/blue]\n{briefing}")
    
    # Test productivity analysis
    productivity = proactive.analyze_productivity_patterns()
    if productivity:
        print(f"\n[blue]Productivity Analysis:[/blue]\n{json.dumps(productivity, indent=2)}")
    
    # Test pending tasks
    pending = proactive.get_pending_tasks()
    print(f"\n[blue]Pending Proactive Tasks ({len(pending)}):[/blue]")
    for task in pending:
        print(f"• {task.title} (Priority: {task.priority:.1f})")
    
    # Test proactive summary
    summary = proactive.get_proactive_summary()
    print(f"\n[blue]Proactive Assistant Summary:[/blue]\n{summary}")
    
    print("\n[green]✅ Proactive AI Assistant testing completed![/green]")
    
    # Stop monitoring for clean test exit
    proactive.stop_monitoring()
