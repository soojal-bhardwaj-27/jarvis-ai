#!/usr/bin/env python3
"""
Jarvis AI Assistant - Advanced Image & Video Generation Module
============================================================

This module handles AI-powered image and video generation using:
- Google AI Studio (Gemini for prompts and analysis)
- OpenAI DALL-E
- Stability AI
- Hugging Face
- AI-Enhanced local generation
"""

import os
import sys
import requests
import json
import base64
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from rich import print
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

class JarvisImageGenerator:
    def __init__(self):
        """
        Initialize Jarvis Advanced Image & Video Generator
        """
        self.output_dir = "generated_images"
        self.video_output_dir = "generated_videos"
        self.ensure_output_directories()
        
        # Initialize Google AI Studio
        self.google_api_key = os.getenv("GOOGLE_AI_API_KEY")
        if self.google_api_key:
            genai.configure(api_key=self.google_api_key)
            # Use the current Gemini model name
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
            print("[green]✅ Google AI Studio configured![/green]")
        else:
            print("[yellow]⚠️ Google AI Studio API key not found. Some features may be limited.[/yellow]")
            self.gemini_model = None
        
        # Available services
        self.available_services = ["google", "dalle", "stability", "huggingface", "placeholder"]
        
        print("[green]🎨 Jarvis Advanced Image Generator initialized![/green]")
    
    def ensure_output_directories(self) -> None:
        """
        Ensure output directories exist
        """
        for directory in [self.output_dir, self.video_output_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
                print(f"[green]✅ Created directory: {directory}[/green]")
    
    def enhance_prompt_with_ai(self, user_prompt: str, style: str = "photorealistic") -> str:
        """
        Use Google AI to enhance and optimize the image generation prompt
        
        Args:
            user_prompt (str): User's original prompt
            style (str): Desired style
            
        Returns:
            str: Enhanced prompt for better image generation
        """
        try:
            if not self.gemini_model:
                return user_prompt
            
            enhancement_request = f"""
            You are an expert at creating detailed, artistic prompts for AI image generation.
            Take this user prompt and enhance it to create a more detailed, artistic description
            that will produce stunning, high-quality images.
            
            Original prompt: "{user_prompt}"
            Desired style: {style}
            
            Please provide an enhanced version that includes:
            - More vivid descriptions and details
            - Artistic style and technique suggestions
            - Lighting, composition, and camera angle details
            - Color palette and mood descriptions
            - Quality enhancers (4K, detailed, masterpiece, etc.)
            
            Make it optimized for AI image generation. Return only the enhanced prompt.
            """
            
            response = self.gemini_model.generate_content(enhancement_request)
            enhanced_prompt = response.text.strip()
            
            # Clean up the enhanced prompt
            enhanced_prompt = enhanced_prompt.replace('"', '').strip()
            
            print(f"[cyan]🔮 AI Enhanced prompt: {enhanced_prompt[:100]}...[/cyan]")
            return enhanced_prompt
            
        except Exception as e:
            print(f"[yellow]⚠️ Could not enhance prompt: {e}[/yellow]")
            return user_prompt
    
    def generate_video_concept(self, prompt: str) -> str:
        """
        Generate video concept and storyboard using Google AI
        
        Args:
            prompt (str): Video description prompt
            
        Returns:
            str: Video concept and storyboard
        """
        try:
            if not self.gemini_model:
                return "Google AI Studio not available for video concept generation."
            
            video_request = f"""
            Create a detailed video concept and storyboard for this prompt: "{prompt}"
            
            Please provide:
            1. Video title and concept
            2. Duration estimate
            3. Scene-by-scene breakdown (5-8 scenes)
            4. Visual style and mood
            5. Key visual elements
            6. Suggested transitions
            
            Format as a professional storyboard description.
            """
            
            response = self.gemini_model.generate_content(video_request)
            concept = response.text.strip()
            
            # Save concept to file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"video_concept_{timestamp}.txt"
            filepath = os.path.join(self.video_output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"Video Concept for: {prompt}\n")
                f.write("=" * 50 + "\n\n")
                f.write(concept)
                f.write(f"\n\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            print(f"[green]✅ Video concept generated: {filepath}[/green]")
            
            return f"🎬 Video concept created!\n\n{concept}\n\n📁 Full concept saved to: {filepath}"
            
        except Exception as e:
            print(f"[red]❌ Error generating video concept: {e}[/red]")
            return f"I couldn't generate the video concept. Error: {str(e)}"
    
    def generate_ai_enhanced_image(self, enhanced_prompt: str, original_prompt: str, style: str, width: int = 1024, height: int = 1024) -> str:
        """
        Generate a sophisticated AI-enhanced image with artistic styling
        
        Args:
            enhanced_prompt (str): AI-enhanced prompt
            original_prompt (str): Original user prompt
            style (str): Style preference
            width (int): Image width
            height (int): Image height
            
        Returns:
            str: Result message with file path
        """
        try:
            # Create base image with dynamic gradient
            img = Image.new('RGB', (width, height))
            pixels = img.load()
            
            # Analyze prompt for color scheme
            base_colors = self.analyze_prompt_colors(original_prompt)
            
            # Create sophisticated gradient
            for y in range(height):
                for x in range(width):
                    progress_x = x / width
                    progress_y = y / height
                    
                    # Create dynamic color mixing
                    r = int(base_colors[0][0] * (1 - progress_y) + base_colors[1][0] * progress_y)
                    g = int(base_colors[0][1] * (1 - progress_x) + base_colors[1][1] * progress_x)
                    b = int(base_colors[0][2] * (1 - progress_y) + base_colors[1][2] * progress_y)
                    
                    # Add some noise for texture
                    import random
                    noise = random.randint(-10, 10)
                    r = max(0, min(255, r + noise))
                    g = max(0, min(255, g + noise))
                    b = max(0, min(255, b + noise))
                    
                    pixels[x, y] = (r, g, b)
            
            draw = ImageDraw.Draw(img)
            
            # Load fonts
            try:
                font_title = ImageFont.truetype("arial.ttf", 48)
                font_subtitle = ImageFont.truetype("arial.ttf", 28)
                font_detail = ImageFont.truetype("arial.ttf", 20)
                font_meta = ImageFont.truetype("arial.ttf", 16)
            except:
                font_title = ImageFont.load_default()
                font_subtitle = font_title
                font_detail = font_title
                font_meta = font_title
            
            # Main title with glow effect
            title = "🎨 JARVIS AI STUDIO"
            self.draw_text_with_glow(draw, title, width // 2, 80, font_title, '#ffffff', '#00d4ff')
            
            # Style subtitle
            subtitle = f"Style: {style.title()} | Google AI Enhanced"
            self.draw_text_centered(draw, subtitle, width // 2, 150, font_subtitle, '#00d4ff')
            
            # Original prompt
            prompt_label = "Original Request:"
            self.draw_text_centered(draw, prompt_label, width // 2, 220, font_detail, '#ffffff')
            
            wrapped_original = self.wrap_text(f'"{original_prompt}"', width - 100, font_detail, draw)
            y_offset = 250
            for line in wrapped_original[:2]:
                self.draw_text_centered(draw, line, width // 2, y_offset, font_detail, '#ffff88')
                y_offset += 30
            
            # Enhanced prompt section
            enhanced_label = "AI Enhanced Description:"
            self.draw_text_centered(draw, enhanced_label, width // 2, y_offset + 40, font_detail, '#ffffff')
            
            wrapped_enhanced = self.wrap_text(enhanced_prompt, width - 100, font_detail, draw)
            y_offset += 80
            for line in wrapped_enhanced[:8]:  # Limit to 8 lines
                self.draw_text_centered(draw, line, width // 2, y_offset, font_detail, '#a0a0a0')
                y_offset += 25
            
            # Add artistic frame and decorations
            self.draw_artistic_frame(draw, width, height)
            
            # Add AI signature
            signature = f"🤖 Generated by JARVIS AI Studio • {datetime.now().strftime('%Y-%m-%d %H:%M')} • Powered by Google AI"
            self.draw_text_centered(draw, signature, width // 2, height - 40, font_meta, '#888888')
            
            # Save image
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jarvis_ai_studio_{timestamp}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            img.save(filepath, "PNG", quality=95)
            print(f"[green]✅ AI-enhanced image generated: {filepath}[/green]")
            
            return f"🎨 AI-Enhanced image created successfully!\n📁 Saved as: {filepath}\n🔮 Style: {style}\n🤖 Enhanced with Google AI Studio\n\n📝 Original: {original_prompt}\n🎯 Enhanced: {enhanced_prompt[:100]}..."
            
        except Exception as e:
            print(f"[red]❌ Error generating AI-enhanced image: {e}[/red]")
            return f"I couldn't generate the AI-enhanced image. Error: {str(e)}"
    
    def wrap_text(self, text: str, max_width: int, font, draw) -> List[str]:
        """
        Wrap text to fit within specified width
        """
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            bbox = draw.textbbox((0, 0), test_line, font=font)
            if bbox[2] - bbox[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def analyze_prompt_colors(self, prompt: str) -> List[tuple]:
        """
        Analyze prompt to suggest colors for the gradient
        """
        prompt_lower = prompt.lower()
        
        color_map = {
            'sunset': [(255, 140, 0), (255, 69, 0)],
            'sunrise': [(255, 223, 0), (255, 140, 0)],
            'ocean': [(0, 119, 190), (0, 180, 216)],
            'sea': [(0, 119, 190), (0, 180, 216)],
            'forest': [(34, 139, 34), (0, 100, 0)],
            'night': [(25, 25, 112), (72, 61, 139)],
            'fire': [(255, 69, 0), (220, 20, 60)],
            'ice': [(176, 224, 230), (135, 206, 250)],
            'snow': [(255, 250, 250), (176, 224, 230)],
            'space': [(25, 25, 112), (123, 104, 238)],
            'galaxy': [(72, 61, 139), (138, 43, 226)],
            'gold': [(255, 215, 0), (255, 140, 0)],
            'nature': [(107, 142, 35), (154, 205, 50)],
            'city': [(105, 105, 105), (169, 169, 169)],
            'cyber': [(0, 255, 255), (138, 43, 226)],
            'futuristic': [(0, 191, 255), (138, 43, 226)],
            'vintage': [(210, 180, 140), (160, 82, 45)],
            'dream': [(221, 160, 221), (147, 112, 219)],
            'mystic': [(138, 43, 226), (75, 0, 130)]
        }
        
        for keyword, colors in color_map.items():
            if keyword in prompt_lower:
                return colors
        
        # Default AI-themed gradient
        return [(26, 26, 46), (66, 66, 132)]
    
    def draw_text_with_glow(self, draw, text: str, x: int, y: int, font, text_color: str, glow_color: str):
        """
        Draw text with glow effect
        """
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_x = x - text_width // 2
        
        # Draw glow
        for offset in range(1, 4):
            for dx in range(-offset, offset + 1):
                for dy in range(-offset, offset + 1):
                    if dx != 0 or dy != 0:
                        draw.text((text_x + dx, y + dy), text, fill=glow_color, font=font)
        
        # Draw main text
        draw.text((text_x, y), text, fill=text_color, font=font)
    
    def draw_text_centered(self, draw, text: str, x: int, y: int, font, color: str):
        """
        Draw centered text
        """
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        draw.text((x - text_width // 2, y), text, fill=color, font=font)
    
    def draw_artistic_frame(self, draw, width: int, height: int):
        """
        Draw sophisticated artistic frame
        """
        frame_width = 8
        corner_size = 50
        
        # Main frame with gradient effect
        for i in range(frame_width):
            alpha = 1 - (i / frame_width)
            color_value = int(0 + alpha * 150)
            draw.rectangle([i, i, width - 1 - i, height - 1 - i], outline=(color_value, color_value, color_value + 50), width=1)
        
        # Corner decorations with JARVIS-style design
        # Top-left
        draw.line([(20, 20), (20 + corner_size, 20)], fill='#00d4ff', width=4)
        draw.line([(20, 20), (20, 20 + corner_size)], fill='#00d4ff', width=4)
        draw.line([(25, 25), (25 + corner_size - 10, 25)], fill='#ffffff', width=2)
        draw.line([(25, 25), (25, 25 + corner_size - 10)], fill='#ffffff', width=2)
        
        # Top-right
        draw.line([(width - 20 - corner_size, 20), (width - 20, 20)], fill='#00d4ff', width=4)
        draw.line([(width - 20, 20), (width - 20, 20 + corner_size)], fill='#00d4ff', width=4)
        draw.line([(width - 25 - corner_size + 10, 25), (width - 25, 25)], fill='#ffffff', width=2)
        draw.line([(width - 25, 25), (width - 25, 25 + corner_size - 10)], fill='#ffffff', width=2)
        
        # Bottom-left
        draw.line([(20, height - 20 - corner_size), (20, height - 20)], fill='#00d4ff', width=4)
        draw.line([(20, height - 20), (20 + corner_size, height - 20)], fill='#00d4ff', width=4)
        draw.line([(25, height - 25 - corner_size + 10), (25, height - 25)], fill='#ffffff', width=2)
        draw.line([(25, height - 25), (25 + corner_size - 10, height - 25)], fill='#ffffff', width=2)
        
        # Bottom-right
        draw.line([(width - 20 - corner_size, height - 20), (width - 20, height - 20)], fill='#00d4ff', width=4)
        draw.line([(width - 20, height - 20), (width - 20, height - 20 - corner_size)], fill='#00d4ff', width=4)
        draw.line([(width - 25 - corner_size + 10, height - 25), (width - 25, height - 25)], fill='#ffffff', width=2)
        draw.line([(width - 25, height - 25), (width - 25, height - 25 - corner_size + 10)], fill='#ffffff', width=2)
    
    def generate_placeholder_image(self, prompt: str, width: int = 512, height: int = 512) -> str:
        """
        Generate a placeholder image (for demonstration)
        
        Args:
            prompt (str): Text prompt for image generation
            width (int): Image width
            height (int): Image height
            
        Returns:
            str: Path to generated image or error message
        """
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # Create a simple placeholder image
            img = Image.new('RGB', (width, height), color='lightblue')
            draw = ImageDraw.Draw(img)
            
            # Try to use a font, fall back to default if not available
            try:
                font = ImageFont.truetype("arial.ttf", 24)
            except:
                font = ImageFont.load_default()
            
            # Add text to image
            text_lines = [
                "Generated Image",
                f"Video: {prompt[:30]}...",
                f"Size: {width}x{height}",
                f"Created: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            ]
            
            y_offset = height // 4
            for line in text_lines:
                bbox = draw.textbbox((0, 0), line, font=font)
                text_width = bbox[2] - bbox[0]
                x = (width - text_width) // 2
                draw.text((x, y_offset), line, fill='black', font=font)
                y_offset += 40
            
            # Save image
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jarvis_image_{timestamp}.png"
            filepath = os.path.join(self.output_dir, filename)
            
            img.save(filepath)
            print(f"[green]✅ Placeholder image generated: {filepath}[/green]")
            
            return f"Image generated successfully! Saved as: {filepath}"
            
        except Exception as e:
            print(f"[red]❌ Error generating placeholder image: {e}[/red]")
            return f"I couldn't generate the image. Error: {str(e)}"
    
    def generate_image_with_dalle(self, prompt: str, size: str = "512x512") -> str:
        """
        Generate image using OpenAI DALL-E API (requires API key)
        
        Args:
            prompt (str): Text prompt for image generation
            size (str): Image size (256x256, 512x512, 1024x1024)
            
        Returns:
            str: Path to generated image or error message
        """
        try:
            from dotenv import dotenv_values
            
            # Load OpenAI API key
            env_vars = dotenv_values(".env")
            api_key = env_vars.get("OPENAI_API_KEY")
            
            if not api_key:
                return "OpenAI API key not found. Please add OPENAI_API_KEY to your .env file, or I'll create a placeholder image instead."
            
            # OpenAI API call (requires openai library)
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "prompt": prompt,
                "n": 1,
                "size": size,
                "response_format": "url"
            }
            
            response = requests.post(
                "https://api.openai.com/v1/images/generations",
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                image_url = result['data'][0]['url']
                
                # Download and save the image
                img_response = requests.get(image_url)
                if img_response.status_code == 200:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"dalle_image_{timestamp}.png"
                    filepath = os.path.join(self.output_dir, filename)
                    
                    with open(filepath, 'wb') as f:
                        f.write(img_response.content)
                    
                    print(f"[green]✅ DALL-E image generated: {filepath}[/green]")
                    return f"Image generated successfully with DALL-E! Saved as: {filepath}"
                else:
                    return "Failed to download the generated image."
            else:
                error_msg = response.json().get('error', {}).get('message', 'Unknown error')
                return f"DALL-E API error: {error_msg}"
                
        except Exception as e:
            print(f"[red]❌ Error with DALL-E generation: {e}[/red]")
            return f"I couldn't generate the image with DALL-E. Error: {str(e)}"
    
    def generate_image_with_stability(self, prompt: str, width: int = 512, height: int = 512) -> str:
        """
        Generate image using Stability AI API (requires API key)
        
        Args:
            prompt (str): Text prompt for image generation
            width (int): Image width
            height (int): Image height
            
        Returns:
            str: Path to generated image or error message
        """
        try:
            from dotenv import dotenv_values
            
            # Load Stability AI API key
            env_vars = dotenv_values(".env")
            api_key = env_vars.get("STABILITY_API_KEY")
            
            if not api_key:
                return "Stability AI API key not found. Please add STABILITY_API_KEY to your .env file, or I'll create a placeholder image instead."
            
            # Stability AI API call
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "text_prompts": [{"text": prompt}],
                "cfg_scale": 7,
                "width": width,
                "height": height,
                "samples": 1,
                "steps": 30
            }
            
            response = requests.post(
                "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image",
                headers=headers,
                json=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Decode and save the image
                for i, artifact in enumerate(result['artifacts']):
                    if artifact['finishReason'] == 'SUCCESS':
                        image_data = base64.b64decode(artifact['base64'])
                        
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        filename = f"stability_image_{timestamp}.png"
                        filepath = os.path.join(self.output_dir, filename)
                        
                        with open(filepath, 'wb') as f:
                            f.write(image_data)
                        
                        print(f"[green]✅ Stability AI image generated: {filepath}[/green]")
                        return f"Image generated successfully with Stability AI! Saved as: {filepath}"
                
                return "No successful image generation from Stability AI."
            else:
                error_msg = response.json().get('message', 'Unknown error')
                return f"Stability AI API error: {error_msg}"
                
        except Exception as e:
            print(f"[red]❌ Error with Stability AI generation: {e}[/red]")
            return f"I couldn't generate the image with Stability AI. Error: {str(e)}"
    
    def generate_image(self, prompt: str, service: str = "auto", width: int = 1024, height: int = 1024, style: str = "photorealistic") -> str:
        """
        Generate an image using available services with Google AI enhancement
        
        Args:
            prompt (str): Text prompt for image generation
            service (str): Service to use ("google", "dalle", "stability", "huggingface", "placeholder", "auto")
            width (int): Image width
            height (int): Image height
            style (str): Style preference
            
        Returns:
            str: Result message with file path
        """
        try:
            print(f"[cyan]🎨 Generating image for: '{prompt}'[/cyan]")
            
            # Enhance the prompt with Google AI if available
            enhanced_prompt = self.enhance_prompt_with_ai(prompt, style)
            
            if service == "google":
                return self.generate_ai_enhanced_image(enhanced_prompt, prompt, style, width, height)
            elif service == "dalle":
                return self.generate_image_with_dalle(enhanced_prompt, f"{width}x{height}")
            elif service == "stability":
                return self.generate_image_with_stability(enhanced_prompt, width, height)
            elif service == "huggingface":
                return self.generate_with_huggingface(enhanced_prompt)
            elif service == "placeholder":
                return self.generate_ai_enhanced_image(enhanced_prompt, prompt, style, width, height)
            elif service == "auto":
                # Try Google AI enhanced first
                if self.google_api_key:
                    return self.generate_ai_enhanced_image(enhanced_prompt, prompt, style, width, height)
                
                # Try other services in order of preference
                services_to_try = ["dalle", "stability", "huggingface"]
                
                for svc in services_to_try:
                    result = self.generate_image(enhanced_prompt, svc, width, height, style)
                    if "successfully" in result.lower():
                        return result
                
                # Fall back to AI-enhanced placeholder
                return self.generate_ai_enhanced_image(enhanced_prompt, prompt, style, width, height)
            else:
                return f"Unknown service '{service}'. Available: {', '.join(self.available_services)}"
                
        except Exception as e:
            print(f"[red]❌ Error in image generation: {e}[/red]")
            return f"I couldn't generate the image. Error: {str(e)}"
    
    def list_generated_images(self) -> str:
        """
        List all generated images
        
        Returns:
            str: List of generated images
        """
        try:
            if not os.path.exists(self.output_dir):
                return "No images have been generated yet."
            
            image_files = [f for f in os.listdir(self.output_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            if not image_files:
                return "No images found in the output directory."
            
            # Sort by creation time (newest first)
            image_files.sort(key=lambda x: os.path.getctime(os.path.join(self.output_dir, x)), reverse=True)
            
            result = f"Generated images ({len(image_files)} total):\n\n"
            for i, img_file in enumerate(image_files[:10], 1):  # Show last 10
                filepath = os.path.join(self.output_dir, img_file)
                file_size = os.path.getsize(filepath) / 1024  # KB
                created_time = datetime.fromtimestamp(os.path.getctime(filepath))
                
                result += f"{i}. {img_file}\n"
                result += f"   Size: {file_size:.1f} KB\n"
                result += f"   Created: {created_time.strftime('%Y-%m-%d %H:%M:%S')}\n\n"
            
            return result
            
        except Exception as e:
            print(f"[red]❌ Error listing images: {e}[/red]")
            return f"I couldn't list the generated images. Error: {str(e)}"
    
    def open_image(self, filename: str) -> str:
        """
        Open a generated image
        
        Args:
            filename (str): Name of the image file
            
        Returns:
            str: Result message
        """
        try:
            filepath = os.path.join(self.output_dir, filename)
            
            if not os.path.exists(filepath):
                return f"Image '{filename}' not found in {self.output_dir}"
            
            # Open with default image viewer
            os.startfile(filepath)  # Windows specific
            return f"Opened {filename} in your default image viewer"
            
        except Exception as e:
            print(f"[red]❌ Error opening image: {e}[/red]")
            return f"I couldn't open the image. Error: {str(e)}"
    
    def delete_image(self, filename: str) -> str:
        """
        Delete a generated image
        
        Args:
            filename (str): Name of the image file
            
        Returns:
            str: Result message
        """
        try:
            filepath = os.path.join(self.output_dir, filename)
            
            if not os.path.exists(filepath):
                return f"Image '{filename}' not found in {self.output_dir}"
            
            os.remove(filepath)
            print(f"[green]✅ Deleted image: {filename}[/green]")
            return f"Successfully deleted {filename}"
            
        except Exception as e:
            print(f"[red]❌ Error deleting image: {e}[/red]")
            return f"I couldn't delete the image. Error: {str(e)}"
    
    def get_image_info(self, filename: str) -> str:
        """
        Get information about a generated image
        
        Args:
            filename (str): Name of the image file
            
        Returns:
            str: Image information
        """
        try:
            filepath = os.path.join(self.output_dir, filename)
            
            if not os.path.exists(filepath):
                return f"Image '{filename}' not found in {self.output_dir}"
            
            # Get file stats
            stat = os.stat(filepath)
            file_size = stat.st_size / 1024  # KB
            created_time = datetime.fromtimestamp(stat.st_ctime)
            modified_time = datetime.fromtimestamp(stat.st_mtime)
            
            # Get image dimensions
            with Image.open(filepath) as img:
                width, height = img.size
                format_type = img.format
                mode = img.mode
            
            info = f"""
Image Information: {filename}
================================
💾 Size: {file_size:.1f} KB
📏 Dimensions: {width} x {height} pixels
🎨 Format: {format_type}
🌈 Mode: {mode}
🕰️ Created: {created_time.strftime('%Y-%m-%d %H:%M:%S')}
📝 Modified: {modified_time.strftime('%Y-%m-%d %H:%M:%S')}
📁 Path: {filepath}
"""
            return info
            
        except Exception as e:
            print(f"[red]❌ Error getting image info: {e}[/red]")
            return f"I couldn't get image information. Error: {str(e)}"
    
    def generate_with_huggingface(self, prompt: str, model: str = "runwayml/stable-diffusion-v1-5") -> str:
        """
        Generate image using Hugging Face API (free tier available)
        
        Args:
            prompt (str): Text prompt for image generation
            model (str): Hugging Face model to use
            
        Returns:
            str: Result message
        """
        try:
            from dotenv import dotenv_values
            
            # Load Hugging Face API key
            env_vars = dotenv_values(".env")
            api_key = env_vars.get("HUGGINGFACE_API_KEY")
            
            if not api_key:
                return "Hugging Face API key not found. Please add HUGGINGFACE_API_KEY to your .env file, or I'll create a placeholder image instead."
            
            headers = {"Authorization": f"Bearer {api_key}"}
            api_url = f"https://api-inference.huggingface.co/models/{model}"
            
            data = {"inputs": prompt}
            
            print(f"[cyan]🤗 Generating image with Hugging Face...[/cyan]")
            response = requests.post(api_url, headers=headers, json=data, timeout=60)
            
            if response.status_code == 200:
                # Save the image
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"hf_image_{timestamp}.png"
                filepath = os.path.join(self.output_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"[green]✅ Hugging Face image generated: {filepath}[/green]")
                return f"Image generated successfully with Hugging Face! Saved as: {filepath}"
            else:
                error_msg = response.json().get('error', 'Unknown error')
                return f"Hugging Face API error: {error_msg}"
                
        except Exception as e:
            print(f"[red]❌ Error with Hugging Face generation: {e}[/red]")
            return f"I couldn't generate the image with Hugging Face. Error: {str(e)}"

# Example usage and testing
if __name__ == "__main__":
    generator = JarvisImageGenerator()
    
    print("[green]🎨 Jarvis Image Generator initialized![/green]")
    
    # Test placeholder image generation
    test_prompt = "A beautiful sunset over mountains"
    result = generator.generate_placeholder_image(test_prompt)
    print(f"\n[blue]Generation Result:[/blue]\n{result}")
    
    # List generated images
    print(f"\n[blue]Generated Images:[/blue]")
    print(generator.list_generated_images())
    
    print("[green]✅ Image generation testing completed![/green]")
