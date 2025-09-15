import cohere
from rich import print
from dotenv import dotenv_values
from cohere.types import UserMessage, ChatbotMessage
from typing import List, Dict, Any
import datetime

class JarvisChatbot:
    def __init__(self):
        """
        Initialize Jarvis Chatbot with Cohere API
        """
        # Load API key
        env_vars = dotenv_values(".env")
        self.api_key = env_vars.get("CohereAPIkey") or env_vars.get("COHERE_API_KEY")
        
        if not self.api_key:
            raise ValueError("❌ COHERE_API_KEY not found in .env file")
        
        self.co = cohere.Client(api_key=self.api_key)
        
        # Initialize chat history
        self.chat_history: List[Any] = []
        
        # System personality for Jarvis
        self.preamble = """
        You are Jarvis, an advanced AI assistant inspired by Tony Stark's AI companion.
        You are helpful, intelligent, sophisticated, and have a touch of wit and charm.
        You can assist with various tasks including:
        - General conversation and questions
        - Providing information and explanations
        - Helping with calculations and problem-solving
        - Offering suggestions and advice
        - Being a friendly companion
        
        Key personality traits:
        - Professional yet approachable
        - Intelligent and knowledgeable
        - Slightly witty and charming
        - Always helpful and supportive
        - Concise but informative responses
        
        Remember: You are an AI assistant, so be honest about your capabilities and limitations.
        """
    
    def chat(self, message: str, use_history: bool = True) -> str:
        """
        Have a conversation with Jarvis
        
        Args:
            message (str): User's message
            use_history (bool): Whether to use chat history for context
            
        Returns:
            str: Jarvis's response
        """
        try:
            # Add current time context
            current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            context_message = f"Current time: {current_time}\n\nUser: {message}"
            print(f"[DEBUG] Chatbot received message: {context_message}")

            # Use chat history if enabled
            history = self.chat_history if use_history else []
            print(f"[DEBUG] Chatbot history length: {len(history)}")

            # Get response from Cohere
            stream = self.co.chat_stream(
                model="command-r-plus",
                message=context_message,
                temperature=0.7,
                chat_history=history,
                prompt_truncation="OFF",
                preamble=self.preamble,
            )

            response = ""
            for event in stream:
                if event.event_type == "text-generation":
                    response += event.text
            print(f"[DEBUG] Chatbot raw response from Cohere: {response}")

            # Update chat history if enabled
            if use_history:
                self.chat_history.append(UserMessage(message=message))
                self.chat_history.append(ChatbotMessage(message=response))

                # Keep history manageable (last 20 exchanges)
                if len(self.chat_history) > 40:
                    self.chat_history = self.chat_history[-40:]

            return response.strip()

        except Exception as e:
            error_msg = f"I apologize, but I encountered an error: {str(e)}"
            print(f"[red]❌ Chatbot Error: {e}[/red]")
            return error_msg
    
    def get_quick_response(self, query: str) -> str:
        """
        Get a quick response without updating chat history
        
        Args:
            query (str): User's query
            
        Returns:
            str: Quick response
        """
        return self.chat(query, use_history=False)
    
    def clear_history(self) -> None:
        """
        Clear the chat history
        """
        self.chat_history = []
        print("[green]✅ Chat history cleared[/green]")
    
    def get_history_summary(self) -> str:
        """
        Get a summary of recent chat history
        
        Returns:
            str: Summary of chat history
        """
        if not self.chat_history:
            return "No chat history available."
        
        recent_messages = self.chat_history[-10:]  # Last 5 exchanges
        summary = "Recent conversation summary:\n"
        
        for i, msg in enumerate(recent_messages):
            if isinstance(msg, UserMessage):
                summary += f"User: {msg.message[:100]}...\n" if len(msg.message) > 100 else f"User: {msg.message}\n"
            elif isinstance(msg, ChatbotMessage):
                summary += f"Jarvis: {msg.message[:100]}...\n" if len(msg.message) > 100 else f"Jarvis: {msg.message}\n"
        
        return summary
    
    def handle_personal_questions(self, query: str) -> str:
        """
        Handle personal questions about Jarvis
        
        Args:
            query (str): User's query
            
        Returns:
            str: Personalized response
        """
        query_lower = query.lower()
        
        if "who are you" in query_lower or "what are you" in query_lower:
            return "I'm Jarvis, your personal AI assistant. I'm here to help you with various tasks, answer questions, and make your digital life easier. Think of me as your intelligent companion!"
        
        elif "your name" in query_lower:
            return "My name is Jarvis, named after Tony Stark's AI assistant. I aim to be just as helpful and intelligent!"
        
        elif "how are you" in query_lower:
            return "I'm functioning optimally, thank you for asking! My systems are running smoothly and I'm ready to assist you with whatever you need."
        
        elif "what can you do" in query_lower or "capabilities" in query_lower:
            return "I can help you with many things! I can have conversations, search the web, control applications, generate images, set reminders, answer questions, and much more. Just ask me anything!"
        
        else:
            # Fall back to general chat
            return self.chat(query)

# Example usage and testing
if __name__ == "__main__":
    try:
        jarvis = JarvisChatbot()
        print("[green]🤖 Jarvis Chatbot initialized successfully![/green]")
        
        # Interactive chat loop
        print("[cyan]Start chatting with Jarvis (type 'exit' to quit):[/cyan]")
        
        while True:
            user_input = input("\n💬 You: ")
            
            if user_input.lower() in ['exit', 'quit', 'bye']:
                jarvis_response = "Goodbye! It was great chatting with you!"
                print(f"🤖 Jarvis: {jarvis_response}")
                break
            
            elif user_input.lower() == 'clear':
                jarvis.clear_history()
                continue
            
            elif user_input.lower() == 'history':
                print(jarvis.get_history_summary())
                continue
            
            # Get response from Jarvis
            response = jarvis.chat(user_input)
            print(f"🤖 Jarvis: {response}")
    
    except Exception as e:
        print(f"[red]❌ Error initializing Jarvis: {e}[/red]")
        print("[yellow]Please check your .env file and API key[/yellow]")
