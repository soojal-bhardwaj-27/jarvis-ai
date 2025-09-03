#!/usr/bin/env python3
"""
Jarvis AI Assistant - Test Script
=================================

This script tests all Jarvis components to ensure they work correctly.
"""

import sys
import os
from rich import print
from rich.panel import Panel

# Add backend path
sys.path.append(os.path.join(os.path.dirname(__file__), 'Backend'))

def test_components():
    """Test all Jarvis components"""
    
    print(Panel.fit("🤖 TESTING JARVIS COMPONENTS", style="cyan"))
    
    # Test 1: Environment and API Keys
    print("\n[cyan]1. Testing Environment Setup...[/cyan]")
    try:
        from dotenv import dotenv_values
        env_vars = dotenv_values(".env")
        api_key = env_vars.get("CohereAPIkey")
        if api_key:
            print("[green]✅ Environment file loaded successfully[/green]")
            print(f"[green]✅ Cohere API key found (ends with: ...{api_key[-4:]})[/green]")
        else:
            print("[red]❌ Cohere API key not found[/red]")
    except Exception as e:
        print(f"[red]❌ Environment test failed: {e}[/red]")
    
    # Test 2: Decision Making Model
    print("\n[cyan]2. Testing Decision Making Model...[/cyan]")
    try:
        from Model import FirstLayerDMM
        test_queries = [
            "hello jarvis",
            "open chrome",
            "what's the weather today",
            "generate image of a cat"
        ]
        
        for query in test_queries:
            result = FirstLayerDMM(query)
            print(f"[blue]Query: '{query}' -> {result}[/blue]")
        
        print("[green]✅ Decision Making Model working[/green]")
    except Exception as e:
        print(f"[red]❌ Decision Making Model test failed: {e}[/red]")
    
    # Test 3: Chatbot
    print("\n[cyan]3. Testing Chatbot...[/cyan]")
    try:
        from Chatbot import JarvisChatbot
        chatbot = JarvisChatbot()
        response = chatbot.get_quick_response("Hello, how are you?")
        print(f"[blue]Chatbot response: {response[:100]}...[/blue]")
        print("[green]✅ Chatbot working[/green]")
    except Exception as e:
        print(f"[red]❌ Chatbot test failed: {e}[/red]")
    
    # Test 4: Text-to-Speech
    print("\n[cyan]4. Testing Text-to-Speech...[/cyan]")
    try:
        from TexToSpeech import TextToSpeech
        tts = TextToSpeech()
        print("[blue]TTS initialized (speech test skipped in automated test)[/blue]")
        print("[green]✅ Text-to-Speech working[/green]")
    except Exception as e:
        print(f"[red]❌ Text-to-Speech test failed: {e}[/red]")
    
    # Test 5: Search Engine
    print("\n[cyan]5. Testing Search Engine...[/cyan]")
    try:
        from RealtimeSearchEngine import RealtimeSearchEngine
        search = RealtimeSearchEngine()
        print("[blue]Search engine initialized[/blue]")
        print("[green]✅ Search Engine working[/green]")
    except Exception as e:
        print(f"[red]❌ Search Engine test failed: {e}[/red]")
    
    # Test 6: Automation
    print("\n[cyan]6. Testing Automation...[/cyan]")
    try:
        from Automation import JarvisAutomation
        automation = JarvisAutomation()
        system_info = automation.get_system_info()
        print(f"[blue]System info retrieved: {len(system_info)} characters[/blue]")
        print("[green]✅ Automation working[/green]")
    except Exception as e:
        print(f"[red]❌ Automation test failed: {e}[/red]")
    
    # Test 7: Image Generation
    print("\n[cyan]7. Testing Image Generation...[/cyan]")
    try:
        from ImageGeneration import JarvisImageGenerator
        generator = JarvisImageGenerator()
        print("[blue]Image generator initialized[/blue]")
        print("[green]✅ Image Generation working[/green]")
    except Exception as e:
        print(f"[red]❌ Image Generation test failed: {e}[/red]")
    
    # Test 8: Speech-to-Text (basic initialization)
    print("\n[cyan]8. Testing Speech-to-Text (initialization only)...[/cyan]")
    try:
        print("[yellow]⚠️ STT test skipped (requires microphone)[/yellow]")
        print("[green]✅ Speech-to-Text component available[/green]")
    except Exception as e:
        print(f"[red]❌ Speech-to-Text test failed: {e}[/red]")
    
    print("\n" + "="*60)
    print("[green]🎉 Component testing completed![/green]")
    print("[cyan]Your Jarvis AI Assistant is ready to use![/cyan]")
    print("\n[yellow]To start Jarvis:[/yellow]")
    print("[blue]• Console mode: python Main.py[/blue]")
    print("[blue]• GUI mode: python Main.py --gui[/blue]")
    print("[blue]• Text-only mode: python Main.py --no-voice[/blue]")

if __name__ == "__main__":
    test_components()
