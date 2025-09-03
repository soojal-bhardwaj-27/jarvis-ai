import requests
from bs4 import BeautifulSoup
from googlesearch import search
import pywhatkit
from rich import print
from typing import List, Dict, Optional
import re
import time

class RealtimeSearchEngine:
    def __init__(self):
        """
        Initialize the Real-time Search Engine
        """
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def google_search(self, query: str, num_results: int = 5) -> List[Dict[str, str]]:
        """
        Perform Google search and return results
        
        Args:
            query (str): Search query
            num_results (int): Number of results to return
            
        Returns:
            List[Dict]: Search results with title, url, and snippet
        """
        try:
            print(f"[cyan]🔍 Searching Google for: '{query}'[/cyan]")
            
            results = []
            search_results = search(query, num_results=num_results, stop=num_results, pause=2)
            
            for i, url in enumerate(search_results):
                try:
                    # Get page content
                    response = requests.get(url, headers=self.headers, timeout=10)
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Extract title
                    title = soup.find('title')
                    title_text = title.text.strip() if title else "No title"
                    
                    # Extract meta description or first paragraph
                    description = soup.find('meta', attrs={'name': 'description'})
                    if description:
                        snippet = description.get('content', '').strip()
                    else:
                        # Try to get first paragraph
                        paragraphs = soup.find_all('p')
                        snippet = ""
                        for p in paragraphs[:3]:
                            text = p.get_text().strip()
                            if len(text) > 50:
                                snippet = text[:200] + "..."
                                break
                    
                    results.append({
                        'title': title_text,
                        'url': url,
                        'snippet': snippet or "No description available"
                    })
                    
                except Exception as e:
                    print(f"[yellow]⚠️ Error processing {url}: {e}[/yellow]")
                    continue
            
            return results
            
        except Exception as e:
            print(f"[red]❌ Google search error: {e}[/red]")
            return []
    
    def get_website_content(self, url: str, max_length: int = 1000) -> str:
        """
        Get main content from a website
        
        Args:
            url (str): Website URL
            max_length (int): Maximum content length
            
        Returns:
            str: Website content
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text()
            
            # Clean up text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = '\n'.join(chunk for chunk in chunks if chunk)
            
            # Limit length
            if len(text) > max_length:
                text = text[:max_length] + "..."
            
            return text
            
        except Exception as e:
            print(f"[red]❌ Error getting website content: {e}[/red]")
            return f"Error retrieving content from {url}"
    
    def search_and_summarize(self, query: str, num_results: int = 3) -> str:
        """
        Search and provide a summary of results
        
        Args:
            query (str): Search query
            num_results (int): Number of results to analyze
            
        Returns:
            str: Formatted summary of search results
        """
        try:
            results = self.google_search(query, num_results)
            
            if not results:
                return f"I couldn't find any results for '{query}'. Please try a different search term."
            
            summary = f"Here's what I found about '{query}':\n\n"
            
            for i, result in enumerate(results, 1):
                summary += f"{i}. **{result['title']}**\n"
                summary += f"   {result['snippet']}\n"
                summary += f"   Source: {result['url']}\n\n"
            
            return summary
            
        except Exception as e:
            print(f"[red]❌ Search and summarize error: {e}[/red]")
            return f"I encountered an error while searching for '{query}'. Please try again."
    
    def youtube_search(self, query: str) -> str:
        """
        Search and play YouTube videos
        
        Args:
            query (str): Search query for YouTube
            
        Returns:
            str: Result message
        """
        try:
            print(f"[cyan]🎥 Searching YouTube for: '{query}'[/cyan]")
            pywhatkit.playonyt(query)
            return f"Playing '{query}' on YouTube"
            
        except Exception as e:
            print(f"[red]❌ YouTube search error: {e}[/red]")
            return f"I couldn't play '{query}' on YouTube. Error: {str(e)}"
    
    def get_weather_info(self, location: str = "current location") -> str:
        """
        Get weather information (basic implementation)
        
        Args:
            location (str): Location for weather info
            
        Returns:
            str: Weather information
        """
        try:
            # Use a simple weather search
            query = f"weather in {location} today"
            results = self.google_search(query, num_results=2)
            
            if results:
                weather_info = f"Weather information for {location}:\n\n"
                for result in results[:2]:
                    if 'weather' in result['title'].lower():
                        weather_info += f"{result['snippet']}\n"
                        weather_info += f"Source: {result['url']}\n\n"
                        break
                return weather_info
            else:
                return f"I couldn't find weather information for {location}."
                
        except Exception as e:
            print(f"[red]❌ Weather search error: {e}[/red]")
            return f"I couldn't get weather information. Error: {str(e)}"
    
    def get_news(self, topic: str = "latest news", num_results: int = 5) -> str:
        """
        Get latest news on a topic
        
        Args:
            topic (str): News topic to search for
            num_results (int): Number of news articles
            
        Returns:
            str: Formatted news results
        """
        try:
            query = f"{topic} news today"
            results = self.google_search(query, num_results)
            
            if not results:
                return f"I couldn't find any recent news about '{topic}'."
            
            news_summary = f"Latest news about '{topic}':\n\n"
            
            for i, result in enumerate(results, 1):
                news_summary += f"{i}. {result['title']}\n"
                news_summary += f"   {result['snippet']}\n"
                news_summary += f"   Source: {result['url']}\n\n"
            
            return news_summary
            
        except Exception as e:
            print(f"[red]❌ News search error: {e}[/red]")
            return f"I couldn't get news about '{topic}'. Error: {str(e)}"
    
    def search_definition(self, word: str) -> str:
        """
        Search for word definition
        
        Args:
            word (str): Word to define
            
        Returns:
            str: Definition of the word
        """
        try:
            query = f"define {word} meaning"
            results = self.google_search(query, num_results=2)
            
            if results:
                definition = f"Definition of '{word}':\n\n"
                for result in results:
                    if any(keyword in result['title'].lower() for keyword in ['definition', 'meaning', 'dictionary']):
                        definition += f"{result['snippet']}\n"
                        definition += f"Source: {result['url']}\n"
                        break
                return definition
            else:
                return f"I couldn't find a definition for '{word}'."
                
        except Exception as e:
            print(f"[red]❌ Definition search error: {e}[/red]")
            return f"I couldn't get the definition for '{word}'. Error: {str(e)}"

# Example usage and testing
if __name__ == "__main__":
    search_engine = RealtimeSearchEngine()
    
    # Test different search functionalities
    print("[green]🔍 Testing Real-time Search Engine...[/green]")
    
    # Test Google search
    test_query = "Python programming"
    results = search_engine.search_and_summarize(test_query, 3)
    print(f"\n[blue]Search Results:[/blue]\n{results}")
    
    # Test definition search
    definition = search_engine.search_definition("artificial intelligence")
    print(f"\n[blue]Definition:[/blue]\n{definition}")
    
    # Test news search
    news = search_engine.get_news("technology", 3)
    print(f"\n[blue]News:[/blue]\n{news}")
    
    print("[green]✅ Search engine testing completed![/green]")
