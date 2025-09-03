#!/usr/bin/env python3
"""
Jarvis AI Assistant - Advanced Analytics Dashboard
=================================================

This module creates a comprehensive analytics dashboard featuring:
- Real-time system monitoring and visualization
- AI-powered user behavior analysis
- Interactive charts and metrics
- Performance insights and recommendations
- Predictive analytics and trends
"""

import json
import datetime
import os
import time
import threading
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import google.generativeai as genai
from dotenv import load_dotenv
from rich import print
import psutil
import sqlite3
from collections import defaultdict, deque

load_dotenv()

@dataclass
class SystemMetrics:
    """Real-time system metrics"""
    timestamp: datetime.datetime
    cpu_percent: float
    memory_percent: float
    disk_percent: float
    network_sent: int
    network_recv: int
    active_processes: int
    temperature: Optional[float] = None

@dataclass
class UserMetrics:
    """User interaction metrics"""
    timestamp: datetime.datetime
    interactions_count: int
    avg_response_time: float
    most_used_feature: str
    satisfaction_score: float
    session_duration: float

@dataclass
class AIMetrics:
    """AI performance metrics"""
    timestamp: datetime.datetime
    requests_processed: int
    avg_processing_time: float
    success_rate: float
    error_count: int
    memory_usage: float
    insights_generated: int

class JarvisAnalyticsDashboard:
    def __init__(self, memory_system=None, proactive_system=None):
        """
        Initialize advanced analytics dashboard
        
        Args:
            memory_system: Advanced memory system instance
            proactive_system: Proactive assistant instance
        """
        self.memory_system = memory_system
        self.proactive_system = proactive_system
        
        # Data storage
        self.system_metrics_history = deque(maxlen=1000)  # Keep last 1000 measurements
        self.user_metrics_history = deque(maxlen=500)
        self.ai_metrics_history = deque(maxlen=500)
        
        # Monitoring state
        self.is_monitoring = False
        self.monitoring_interval = 10  # seconds
        
        # Initialize Google AI Studio for advanced analytics
        self.google_api_key = os.getenv("GOOGLE_AI_API_KEY")
        if self.google_api_key:
            genai.configure(api_key=self.google_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            self.ai_enabled = True
            print("[green]📊 Advanced Analytics Dashboard with Google AI Studio initialized![/green]")
        else:
            self.ai_enabled = False
            print("[yellow]⚠️ Analytics running without Google AI Studio[/yellow]")
        
        # Performance tracking
        self.session_start_time = datetime.datetime.now()
        self.total_requests = 0
        self.total_processing_time = 0.0
        self.error_count = 0
        
        # Start monitoring
        self.start_monitoring()
    
    def start_monitoring(self):
        """Start real-time monitoring"""
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        monitor_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        monitor_thread.start()
        print("[cyan]📈 Real-time monitoring started[/cyan]")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        self.is_monitoring = False
        print("[yellow]🛑 Monitoring stopped[/yellow]")
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.is_monitoring:
            try:
                # Collect system metrics
                self.collect_system_metrics()
                
                # Collect AI metrics
                self.collect_ai_metrics()
                
                # Generate insights periodically (every 5 minutes)
                if len(self.system_metrics_history) % 30 == 0:  # Every 30 intervals
                    self.generate_performance_insights()
                
                time.sleep(self.monitoring_interval)
                
            except Exception as e:
                print(f"[red]❌ Error in monitoring loop: {e}[/red]")
                time.sleep(30)
    
    def collect_system_metrics(self):
        """Collect current system metrics"""
        try:
            # Get system information
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('C:' if os.name == 'nt' else '/')
            network = psutil.net_io_counters()
            
            metrics = SystemMetrics(
                timestamp=datetime.datetime.now(),
                cpu_percent=cpu_percent,
                memory_percent=memory.percent,
                disk_percent=(disk.used / disk.total) * 100,
                network_sent=network.bytes_sent,
                network_recv=network.bytes_recv,
                active_processes=len(psutil.pids())
            )
            
            self.system_metrics_history.append(metrics)
            
        except Exception as e:
            print(f"[yellow]⚠️ Error collecting system metrics: {e}[/yellow]")
    
    def collect_ai_metrics(self):
        """Collect AI performance metrics"""
        try:
            # Calculate AI metrics
            success_rate = ((self.total_requests - self.error_count) / max(self.total_requests, 1)) * 100
            avg_processing_time = self.total_processing_time / max(self.total_requests, 1)
            
            metrics = AIMetrics(
                timestamp=datetime.datetime.now(),
                requests_processed=self.total_requests,
                avg_processing_time=avg_processing_time,
                success_rate=success_rate,
                error_count=self.error_count,
                memory_usage=psutil.Process().memory_info().rss / 1024 / 1024,  # MB
                insights_generated=len(self.ai_metrics_history)
            )
            
            self.ai_metrics_history.append(metrics)
            
        except Exception as e:
            print(f"[yellow]⚠️ Error collecting AI metrics: {e}[/yellow]")
    
    def track_request(self, processing_time: float, success: bool = True):
        """
        Track a request for performance metrics
        
        Args:
            processing_time (float): Time taken to process request
            success (bool): Whether request was successful
        """
        self.total_requests += 1
        self.total_processing_time += processing_time
        
        if not success:
            self.error_count += 1
    
    def generate_performance_insights(self):
        """Generate AI-powered performance insights"""
        if not self.ai_enabled or len(self.system_metrics_history) < 10:
            return
        
        try:
            # Prepare data for analysis
            recent_metrics = list(self.system_metrics_history)[-20:]  # Last 20 measurements
            
            avg_cpu = sum(m.cpu_percent for m in recent_metrics) / len(recent_metrics)
            avg_memory = sum(m.memory_percent for m in recent_metrics) / len(recent_metrics)
            max_cpu = max(m.cpu_percent for m in recent_metrics)
            max_memory = max(m.memory_percent for m in recent_metrics)
            
            analysis_data = {
                'avg_cpu': avg_cpu,
                'avg_memory': avg_memory,
                'max_cpu': max_cpu,
                'max_memory': max_memory,
                'total_requests': self.total_requests,
                'error_rate': (self.error_count / max(self.total_requests, 1)) * 100,
                'uptime_hours': (datetime.datetime.now() - self.session_start_time).total_seconds() / 3600
            }
            
            # Generate AI insights
            insight_prompt = f"""
            Analyze this system performance data and provide intelligent insights:
            
            Performance Data:
            {json.dumps(analysis_data, indent=2)}
            
            Provide insights in JSON format with:
            1. overall_health: System health rating (excellent/good/fair/poor)
            2. performance_trend: Current performance trend (improving/stable/declining)
            3. bottlenecks: Identified performance bottlenecks
            4. optimization_recommendations: Specific optimization suggestions
            5. alert_level: Current alert level (none/low/medium/high)
            6. key_metrics_summary: Summary of key performance indicators
            
            Focus on actionable insights and recommendations.
            """
            
            response = self.gemini_model.generate_content(insight_prompt)
            insights_text = response.text.strip()
            
            try:
                insights = json.loads(insights_text)
                self.store_performance_insight(insights)
                print("[cyan]🔮 Performance insights generated[/cyan]")
            except json.JSONDecodeError:
                self.store_performance_insight({"raw_insight": insights_text})
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating performance insights: {e}[/yellow]")
    
    def store_performance_insight(self, insight: Dict[str, Any]):
        """Store performance insight in memory system"""
        if self.memory_system:
            self.memory_system.store_ai_insight("performance_analysis", insight, 0.8)
    
    def get_real_time_dashboard(self) -> Dict[str, Any]:
        """
        Get real-time dashboard data
        
        Returns:
            Dict: Complete dashboard data
        """
        try:
            current_time = datetime.datetime.now()
            
            # System overview
            if self.system_metrics_history:
                latest_system = self.system_metrics_history[-1]
                system_overview = {
                    'cpu_percent': latest_system.cpu_percent,
                    'memory_percent': latest_system.memory_percent,
                    'disk_percent': latest_system.disk_percent,
                    'active_processes': latest_system.active_processes,
                    'status': self.get_system_health_status(latest_system)
                }
            else:
                system_overview = {'status': 'No data available'}
            
            # AI performance
            if self.ai_metrics_history:
                latest_ai = self.ai_metrics_history[-1]
                ai_overview = {
                    'requests_processed': latest_ai.requests_processed,
                    'success_rate': latest_ai.success_rate,
                    'avg_processing_time': latest_ai.avg_processing_time,
                    'error_count': latest_ai.error_count,
                    'memory_usage': latest_ai.memory_usage
                }
            else:
                ai_overview = {'requests_processed': 0, 'success_rate': 100.0}
            
            # Session information
            uptime = current_time - self.session_start_time
            session_info = {
                'uptime_seconds': uptime.total_seconds(),
                'uptime_formatted': str(uptime).split('.')[0],  # Remove microseconds
                'session_start': self.session_start_time.strftime('%Y-%m-%d %H:%M:%S'),
                'current_time': current_time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Proactive tasks summary
            proactive_summary = {}
            if self.proactive_system:
                pending_tasks = self.proactive_system.get_pending_tasks()
                proactive_summary = {
                    'pending_count': len(pending_tasks),
                    'high_priority_count': len([t for t in pending_tasks if t.priority > 0.7]),
                    'recent_tasks': [
                        {
                            'title': task.title,
                            'priority': task.priority,
                            'type': task.task_type
                        }
                        for task in pending_tasks[:5]
                    ]
                }
            
            # Compile dashboard data
            dashboard = {
                'timestamp': current_time.isoformat(),
                'system_overview': system_overview,
                'ai_performance': ai_overview,
                'session_info': session_info,
                'proactive_tasks': proactive_summary,
                'memory_stats': self.get_memory_stats(),
                'trends': self.get_trend_analysis(),
                'recommendations': self.get_ai_recommendations()
            }
            
            return dashboard
            
        except Exception as e:
            print(f"[red]❌ Error generating dashboard: {e}[/red]")
            return {'error': str(e), 'timestamp': datetime.datetime.now().isoformat()}
    
    def get_system_health_status(self, metrics: SystemMetrics) -> str:
        """Determine system health status based on metrics"""
        cpu_status = "good" if metrics.cpu_percent < 70 else "warning" if metrics.cpu_percent < 85 else "critical"
        memory_status = "good" if metrics.memory_percent < 80 else "warning" if metrics.memory_percent < 90 else "critical"
        
        if cpu_status == "critical" or memory_status == "critical":
            return "critical"
        elif cpu_status == "warning" or memory_status == "warning":
            return "warning"
        else:
            return "good"
    
    def get_memory_stats(self) -> Dict[str, Any]:
        """Get memory system statistics"""
        if not self.memory_system:
            return {'error': 'Memory system not available'}
        
        try:
            # Get memory database stats
            with sqlite3.connect(self.memory_system.db_path) as conn:
                cursor = conn.cursor()
                
                # Conversation stats
                cursor.execute('SELECT COUNT(*) FROM conversation_context')
                total_conversations = cursor.fetchone()[0]
                
                cursor.execute('''
                    SELECT COUNT(*) FROM conversation_context 
                    WHERE timestamp > datetime('now', '-24 hours')
                ''')
                recent_conversations = cursor.fetchone()[0]
                
                # Preference stats
                cursor.execute('SELECT COUNT(*) FROM user_preferences')
                total_preferences = cursor.fetchone()[0]
                
                # AI insights stats
                cursor.execute('SELECT COUNT(*) FROM ai_insights WHERE is_active = 1')
                active_insights = cursor.fetchone()[0]
                
                return {
                    'total_conversations': total_conversations,
                    'recent_conversations_24h': recent_conversations,
                    'learned_preferences': total_preferences,
                    'active_ai_insights': active_insights,
                    'database_size_mb': round(os.path.getsize(self.memory_system.db_path) / 1024 / 1024, 2) if os.path.exists(self.memory_system.db_path) else 0
                }
                
        except Exception as e:
            return {'error': f'Memory stats error: {str(e)}'}
    
    def get_trend_analysis(self) -> Dict[str, Any]:
        """Analyze trends in system and user metrics"""
        try:
            trends = {}
            
            # System performance trends
            if len(self.system_metrics_history) >= 10:
                recent_10 = list(self.system_metrics_history)[-10:]
                older_10 = list(self.system_metrics_history)[-20:-10] if len(self.system_metrics_history) >= 20 else []
                
                if older_10:
                    recent_avg_cpu = sum(m.cpu_percent for m in recent_10) / len(recent_10)
                    older_avg_cpu = sum(m.cpu_percent for m in older_10) / len(older_10)
                    cpu_trend = "improving" if recent_avg_cpu < older_avg_cpu else "stable" if abs(recent_avg_cpu - older_avg_cpu) < 5 else "declining"
                    
                    recent_avg_memory = sum(m.memory_percent for m in recent_10) / len(recent_10)
                    older_avg_memory = sum(m.memory_percent for m in older_10) / len(older_10)
                    memory_trend = "improving" if recent_avg_memory < older_avg_memory else "stable" if abs(recent_avg_memory - older_avg_memory) < 5 else "declining"
                    
                    trends['system_performance'] = {
                        'cpu_trend': cpu_trend,
                        'memory_trend': memory_trend,
                        'recent_avg_cpu': round(recent_avg_cpu, 2),
                        'recent_avg_memory': round(recent_avg_memory, 2)
                    }
            
            # AI performance trends
            if len(self.ai_metrics_history) >= 5:
                recent_ai = list(self.ai_metrics_history)[-5:]
                avg_success_rate = sum(m.success_rate for m in recent_ai) / len(recent_ai)
                avg_processing_time = sum(m.avg_processing_time for m in recent_ai) / len(recent_ai)
                
                trends['ai_performance'] = {
                    'avg_success_rate': round(avg_success_rate, 2),
                    'avg_processing_time': round(avg_processing_time, 3),
                    'total_insights': sum(m.insights_generated for m in recent_ai)
                }
            
            return trends
            
        except Exception as e:
            print(f"[yellow]⚠️ Error analyzing trends: {e}[/yellow]")
            return {}
    
    def get_ai_recommendations(self) -> List[str]:
        """Get AI-powered recommendations for optimization"""
        if not self.ai_enabled:
            return ["AI recommendations require Google AI Studio integration."]
        
        try:
            # Prepare data for AI analysis
            dashboard_data = self.get_real_time_dashboard()
            
            recommendation_prompt = f"""
            Based on this Jarvis AI system performance data, provide intelligent optimization recommendations:
            
            Current Status:
            {json.dumps(dashboard_data, indent=2, default=str)}
            
            Generate 3-5 specific, actionable recommendations for:
            1. System performance optimization
            2. AI efficiency improvements
            3. User experience enhancements
            4. Resource utilization optimization
            5. Proactive assistance improvements
            
            Return as JSON array of recommendation strings.
            Focus on practical, implementable suggestions.
            
            Example: ["Optimize memory usage by clearing old cache files", "Enable predictive loading for frequently used features"]
            """
            
            response = self.gemini_model.generate_content(recommendation_prompt)
            recommendations_text = response.text.strip()
            
            try:
                import re
                json_match = re.search(r'\[.*\]', recommendations_text, re.DOTALL)
                if json_match:
                    recommendations = json.loads(json_match.group())
                else:
                    recommendations = json.loads(recommendations_text)
                
                return recommendations if isinstance(recommendations, list) else [str(recommendations)]
                
            except json.JSONDecodeError:
                # Extract bullet points from text
                lines = recommendations_text.split('\n')
                recommendations = [line.strip('- ').strip() for line in lines if line.strip() and ('•' in line or '-' in line or line.strip().startswith(('1.', '2.', '3.')))]
                return recommendations[:5]
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating AI recommendations: {e}[/yellow]")
            return ["Unable to generate recommendations at this time."]
    
    def generate_comprehensive_report(self) -> str:
        """
        Generate a comprehensive analytics report using AI
        
        Returns:
            str: Detailed analytics report
        """
        if not self.ai_enabled:
            return "Comprehensive reporting requires Google AI Studio integration."
        
        try:
            dashboard_data = self.get_real_time_dashboard()
            
            report_prompt = f"""
            Create a comprehensive analytics report for Jarvis AI Assistant based on this data:
            
            System Data:
            {json.dumps(dashboard_data, indent=2, default=str)}
            
            Generate a professional report including:
            
            1. **Executive Summary**
               - Overall system health and performance
               - Key achievements and metrics
               - Critical issues or concerns
            
            2. **Performance Analysis**
               - System resource utilization trends
               - AI processing efficiency
               - Response time analysis
               - Error rate and reliability metrics
            
            3. **User Interaction Insights**
               - Usage patterns and behaviors
               - Most popular features
               - User satisfaction indicators
            
            4. **AI Intelligence Metrics**
               - AI request processing statistics
               - Learning and adaptation progress
               - Insight generation effectiveness
            
            5. **Recommendations**
               - Immediate optimization opportunities
               - Long-term improvement strategies
               - Feature enhancement suggestions
            
            6. **Future Outlook**
               - Predicted trends and patterns
               - Capacity planning recommendations
               - Innovation opportunities
            
            Style: Professional, data-driven, and actionable
            Length: 800-1200 words
            Include specific metrics and percentages where available
            """
            
            response = self.gemini_model.generate_content(report_prompt)
            report = response.text.strip()
            
            # Add timestamp and metadata
            full_report = f"""
# 🤖 JARVIS AI ASSISTANT - COMPREHENSIVE ANALYTICS REPORT
Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Report Period: Last 24 hours
System Uptime: {dashboard_data.get('session_info', {}).get('uptime_formatted', 'Unknown')}

{report}

---
*This report was generated by Jarvis AI using Google AI Studio for advanced analytics and insights.*
            """
            
            return full_report
            
        except Exception as e:
            print(f"[red]❌ Error generating comprehensive report: {e}[/red]")
            return f"Error generating report: {str(e)}"
    
    def get_user_behavior_analysis(self) -> Dict[str, Any]:
        """Analyze user behavior patterns using AI"""
        if not self.ai_enabled or not self.memory_system:
            return {}
        
        try:
            # Get user patterns from memory
            patterns = self.memory_system.analyze_user_patterns()
            
            if not patterns or patterns.get('total_conversations', 0) == 0:
                return {'status': 'Insufficient data for analysis'}
            
            # Create AI analysis prompt
            analysis_prompt = f"""
            Analyze these user interaction patterns and provide behavioral insights:
            
            User Interaction Data:
            {json.dumps(patterns, indent=2)}
            
            Provide comprehensive analysis in JSON format:
            
            {{
                "user_profile": {{
                    "interaction_style": "casual|formal|technical|mixed",
                    "expertise_level": "beginner|intermediate|advanced",
                    "primary_use_cases": ["list", "of", "main", "uses"],
                    "communication_preference": "brief|detailed|conversational"
                }},
                "behavioral_patterns": {{
                    "most_active_hours": ["list", "of", "hours"],
                    "preferred_features": ["list", "of", "features"],
                    "task_complexity": "simple|moderate|complex",
                    "session_frequency": "daily|weekly|occasional"
                }},
                "productivity_insights": {{
                    "efficiency_score": 85,
                    "focus_periods": ["morning", "afternoon"],
                    "distraction_indicators": ["list", "of", "patterns"],
                    "optimization_potential": "high|medium|low"
                }},
                "personalization_opportunities": [
                    "list of specific personalization suggestions"
                ]
            }}
            
            Base all insights on the actual data provided.
            """
            
            response = self.gemini_model.generate_content(analysis_prompt)
            analysis_text = response.text.strip()
            
            try:
                # Extract JSON from response
                import re
                json_match = re.search(r'\{.*\}', analysis_text, re.DOTALL)
                if json_match:
                    analysis = json.loads(json_match.group())
                else:
                    analysis = json.loads(analysis_text)
                
                return analysis
                
            except json.JSONDecodeError:
                return {'analysis_text': analysis_text, 'status': 'AI analysis available as text'}
                
        except Exception as e:
            print(f"[yellow]⚠️ Error analyzing user behavior: {e}[/yellow]")
            return {'error': str(e)}
    
    def get_predictive_analytics(self) -> Dict[str, Any]:
        """Generate predictive analytics using AI"""
        if not self.ai_enabled:
            return {'status': 'Predictive analytics require AI integration'}
        
        try:
            # Prepare historical data
            system_history = list(self.system_metrics_history)[-50:] if len(self.system_metrics_history) >= 10 else []
            ai_history = list(self.ai_metrics_history)[-20:] if len(self.ai_metrics_history) >= 5 else []
            
            if not system_history:
                return {'status': 'Insufficient data for predictions'}
            
            # Create prediction prompt
            prediction_prompt = f"""
            Based on historical performance data, generate predictive insights for Jarvis AI system:
            
            Historical Trends:
            - System metrics data points: {len(system_history)}
            - AI performance data points: {len(ai_history)}
            - Average CPU usage: {sum(m.cpu_percent for m in system_history) / len(system_history):.1f}%
            - Average memory usage: {sum(m.memory_percent for m in system_history) / len(system_history):.1f}%
            - Current time: {datetime.datetime.now().strftime('%A %H:%M')}
            
            Generate predictions in JSON format:
            
            {{
                "performance_forecast": {{
                    "next_hour_cpu": "estimated CPU usage percentage",
                    "next_hour_memory": "estimated memory usage percentage",
                    "peak_usage_time": "predicted peak usage period",
                    "optimal_performance_window": "best performance time window"
                }},
                "capacity_planning": {{
                    "resource_pressure_points": ["list of potential bottlenecks"],
                    "scaling_recommendations": ["list of scaling suggestions"],
                    "maintenance_suggestions": ["list of maintenance tasks"]
                }},
                "user_behavior_predictions": {{
                    "likely_next_requests": ["predicted user requests"],
                    "optimal_suggestion_timing": "when to make proactive suggestions",
                    "feature_usage_forecast": ["features likely to be used soon"]
                }},
                "risk_assessment": {{
                    "performance_risks": ["potential performance issues"],
                    "reliability_concerns": ["reliability considerations"],
                    "mitigation_strategies": ["risk mitigation approaches"]
                }}
            }}
            
            Base predictions on observable trends and patterns.
            """
            
            response = self.gemini_model.generate_content(prediction_prompt)
            predictions_text = response.text.strip()
            
            try:
                import re
                json_match = re.search(r'\{.*\}', predictions_text, re.DOTALL)
                if json_match:
                    predictions = json.loads(json_match.group())
                else:
                    predictions = json.loads(predictions_text)
                
                return predictions
                
            except json.JSONDecodeError:
                return {'predictions_text': predictions_text, 'status': 'Predictions available as text'}
                
        except Exception as e:
            print(f"[yellow]⚠️ Error generating predictive analytics: {e}[/yellow]")
            return {'error': str(e)}
    
    def export_analytics_data(self, format: str = "json") -> str:
        """
        Export analytics data for external analysis
        
        Args:
            format (str): Export format ('json', 'csv', 'report')
            
        Returns:
            str: Exported data or file path
        """
        try:
            dashboard_data = self.get_real_time_dashboard()
            behavior_analysis = self.get_user_behavior_analysis()
            predictive_analytics = self.get_predictive_analytics()
            
            export_data = {
                'export_metadata': {
                    'generated_at': datetime.datetime.now().isoformat(),
                    'format': format,
                    'jarvis_version': '2.0-Advanced',
                    'data_points': len(self.system_metrics_history)
                },
                'dashboard_data': dashboard_data,
                'behavior_analysis': behavior_analysis,
                'predictive_analytics': predictive_analytics,
                'system_metrics_summary': self.get_metrics_summary()
            }
            
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format == "json":
                filename = f"jarvis_analytics_{timestamp}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(export_data, f, indent=2, default=str)
                return f"Analytics data exported to: {filename}"
            
            elif format == "report":
                filename = f"jarvis_report_{timestamp}.md"
                report_content = self.generate_comprehensive_report()
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                return f"Comprehensive report exported to: {filename}"
            
            else:
                return "Unsupported export format. Use 'json' or 'report'."
                
        except Exception as e:
            print(f"[red]❌ Error exporting analytics data: {e}[/red]")
            return f"Export error: {str(e)}"
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of all collected metrics"""
        try:
            summary = {
                'data_collection': {
                    'system_metrics_count': len(self.system_metrics_history),
                    'ai_metrics_count': len(self.ai_metrics_history),
                    'monitoring_duration_hours': (datetime.datetime.now() - self.session_start_time).total_seconds() / 3600
                },
                'performance_summary': {},
                'ai_summary': {}
            }
            
            # System performance summary
            if self.system_metrics_history:
                system_data = list(self.system_metrics_history)
                summary['performance_summary'] = {
                    'avg_cpu': round(sum(m.cpu_percent for m in system_data) / len(system_data), 2),
                    'avg_memory': round(sum(m.memory_percent for m in system_data) / len(system_data), 2),
                    'max_cpu': max(m.cpu_percent for m in system_data),
                    'max_memory': max(m.memory_percent for m in system_data),
                    'avg_processes': round(sum(m.active_processes for m in system_data) / len(system_data))
                }
            
            # AI performance summary
            if self.ai_metrics_history:
                ai_data = list(self.ai_metrics_history)
                summary['ai_summary'] = {
                    'total_requests': max(m.requests_processed for m in ai_data),
                    'avg_success_rate': round(sum(m.success_rate for m in ai_data) / len(ai_data), 2),
                    'avg_response_time': round(sum(m.avg_processing_time for m in ai_data) / len(ai_data), 3),
                    'total_insights': sum(m.insights_generated for m in ai_data)
                }
            
            return summary
            
        except Exception as e:
            print(f"[red]❌ Error generating metrics summary: {e}[/red]")
            return {'error': str(e)}
    
    def get_dashboard_summary(self) -> str:
        """
        Get a formatted summary of the analytics dashboard
        
        Returns:
            str: Dashboard summary
        """
        try:
            dashboard_data = self.get_real_time_dashboard()
            
            summary = f"""
📊 JARVIS ANALYTICS DASHBOARD
============================

🖥️ System Status: {dashboard_data.get('system_overview', {}).get('status', 'Unknown').upper()}
📈 CPU Usage: {dashboard_data.get('system_overview', {}).get('cpu_percent', 0):.1f}%
💾 Memory Usage: {dashboard_data.get('system_overview', {}).get('memory_percent', 0):.1f}%
💿 Disk Usage: {dashboard_data.get('system_overview', {}).get('disk_percent', 0):.1f}%

🤖 AI Performance:
   • Requests Processed: {dashboard_data.get('ai_performance', {}).get('requests_processed', 0)}
   • Success Rate: {dashboard_data.get('ai_performance', {}).get('success_rate', 0):.1f}%
   • Avg Response Time: {dashboard_data.get('ai_performance', {}).get('avg_processing_time', 0):.3f}s

📊 Session Information:
   • Uptime: {dashboard_data.get('session_info', {}).get('uptime_formatted', 'Unknown')}
   • Started: {dashboard_data.get('session_info', {}).get('session_start', 'Unknown')}

🧠 Memory System:
   • Conversations: {dashboard_data.get('memory_stats', {}).get('total_conversations', 0)}
   • Preferences Learned: {dashboard_data.get('memory_stats', {}).get('learned_preferences', 0)}
   • AI Insights: {dashboard_data.get('memory_stats', {}).get('active_ai_insights', 0)}

💡 Proactive Tasks:
   • Pending: {dashboard_data.get('proactive_tasks', {}).get('pending_count', 0)}
   • High Priority: {dashboard_data.get('proactive_tasks', {}).get('high_priority_count', 0)}

🔮 Monitoring: {'Active' if self.is_monitoring else 'Inactive'}
📈 Data Points: {len(self.system_metrics_history)} system metrics collected
🕐 Last Updated: {datetime.datetime.now().strftime('%H:%M:%S')}
            """
            
            return summary.strip()
            
        except Exception as e:
            print(f"[red]❌ Error generating dashboard summary: {e}[/red]")
            return f"Dashboard summary error: {str(e)}"

# Example usage and testing
if __name__ == "__main__":
    print("[green]📊 Testing Advanced Analytics Dashboard...[/green]")
    
    # Initialize dashboard
    dashboard = JarvisAnalyticsDashboard()
    
    # Simulate some activity for testing
    print("\n[cyan]Simulating system activity...[/cyan]")
    
    # Track some requests
    dashboard.track_request(0.5, True)
    dashboard.track_request(1.2, True)
    dashboard.track_request(0.8, False)  # Failed request
    dashboard.track_request(0.3, True)
    
    # Wait for some metrics to be collected
    time.sleep(2)
    
    # Test real-time dashboard
    real_time_data = dashboard.get_real_time_dashboard()
    print(f"\n[blue]Real-time Dashboard Data:[/blue]")
    print(json.dumps(real_time_data, indent=2, default=str))
    
    # Test user behavior analysis
    behavior_analysis = dashboard.get_user_behavior_analysis()
    if behavior_analysis:
        print(f"\n[blue]User Behavior Analysis:[/blue]")
        print(json.dumps(behavior_analysis, indent=2))
    
    # Test AI recommendations
    recommendations = dashboard.get_ai_recommendations()
    print(f"\n[blue]AI Recommendations:[/blue]")
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
    
    # Test dashboard summary
    summary = dashboard.get_dashboard_summary()
    print(f"\n[blue]Dashboard Summary:[/blue]\n{summary}")
    
    # Test comprehensive report
    report = dashboard.generate_comprehensive_report()
    print(f"\n[blue]Comprehensive Report (excerpt):[/blue]\n{report[:500]}...")
    
    # Test export functionality
    export_result = dashboard.export_analytics_data("json")
    print(f"\n[blue]Export Result:[/blue]\n{export_result}")
    
    print("\n[green]✅ Advanced Analytics Dashboard testing completed![/green]")
    
    # Stop monitoring
    dashboard.stop_monitoring()
