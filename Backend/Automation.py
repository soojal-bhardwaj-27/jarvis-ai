#!/usr/bin/env python3
"""
Jarvis AI Assistant - Advanced PC Automation Module
==================================================

Complete PC automation and control system for Jarvis AI.
Provides comprehensive system control, application management,
file operations, and advanced automation features.
"""

import os
import subprocess
import psutil
import time
import webbrowser
import pyautogui
import shutil
import json
import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
from rich import print

# Handle AppOpener import gracefully
try:
    from AppOpener import open as app_open, close as app_close
    APP_OPENER_AVAILABLE = True
except ImportError:
    APP_OPENER_AVAILABLE = False
    print("[yellow]⚠️ AppOpener not available. Install with: pip install AppOpener[/yellow]")

# Handle Windows-specific imports gracefully
try:
    import win32gui
    import win32con
    import win32api
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False
    print("[yellow]⚠️ Win32 libraries not available. Install with: pip install pywin32[/yellow]")

# Handle keyboard library gracefully
try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False
    print("[yellow]⚠️ Keyboard library not available. Install with: pip install keyboard[/yellow]")

# Handle PIL and screenshot functionality
try:
    from PIL import ImageGrab
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("[yellow]⚠️ PIL not available. Install with: pip install Pillow[/yellow]")

# Handle clipboard functionality
try:
    import pyperclip
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False
    print("[yellow]⚠️ Pyperclip not available. Install with: pip install pyperclip[/yellow]")

# For Windows volume control
try:
    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    from ctypes import cast, POINTER
    from comtypes import CLSCTX_ALL
    VOLUME_CONTROL_AVAILABLE = True
except ImportError:
    VOLUME_CONTROL_AVAILABLE = False
    print("[yellow]⚠️ Volume control not available. Install pycaw for volume control.[/yellow]")

class JarvisAutomation:
    def __init__(self):
        """
        Initialize Jarvis Automation system
        """
        self.reminders_file = "reminders.json"
        self.load_reminders()
        
        # Initialize volume control for Windows
        if VOLUME_CONTROL_AVAILABLE:
            try:
                devices = AudioUtilities.GetSpeakers()
                interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                self.volume = cast(interface, POINTER(IAudioEndpointVolume))
            except Exception as e:
                print(f"[yellow]⚠️ Volume control initialization failed: {e}[/yellow]")
                self.volume = None
        else:
            self.volume = None
    
    def open_application(self, app_name: str) -> str:
        """
        Opens a specified application.
        """
        try:
            if "notepad" in app_name.lower():
                subprocess.Popen(["notepad.exe"])
                time.sleep(1) # Give Notepad time to open
                # Attempt to bring Notepad to the foreground
                notepad_windows = pyautogui.getWindowsWithTitle("Untitled - Notepad")
                if notepad_windows:
                    notepad_windows[0].activate()
                return f"Opening Notepad."
            elif "word" in app_name.lower() or "microsoft word" in app_name.lower():
                subprocess.Popen(["start", "winword"], shell=True)
                return f"Opening Microsoft Word."
            else:
                # Attempt to open other applications using start command
                subprocess.Popen(["start", app_name], shell=True)
                return f"Attempting to open {app_name}."
        except Exception as e:
            return f"Error opening {app_name}: {e}"

    def type_text(self, text: str) -> str:
        """
        Types the given text using keyboard simulation.
        """
        try:
            print(f"[DEBUG] type_text called with text: {text}")
            try:
                # Empty try block is not valid, adding except
                pass
            except Exception as e:
                print(f"[red]❌ Error: {e}[/red]")
                # Attempt to find Notepad window and activate it
                notepad_window = None
                for window in pyautogui.getAllWindows():
                    if "notepad" in window.title.lower() and "untitled" in window.title.lower():
                        notepad_window = window
                        break
            
            if notepad_window:
                print(f"[DEBUG] Found Notepad window: {notepad_window.title}")
                notepad_window.activate()
                # Give some time for the window to activate
                time.sleep(0.5)
                print(f"[DEBUG] Notepad window activated. Attempting to type: {text}")
                pyautogui.write(text)
                print(f"[DEBUG] Successfully typed: {text}")
            else:
                print("[DEBUG] Notepad window not found or not active. Typing without explicit activation.")
                pyautogui.write(text)
                print(f"[DEBUG] Successfully typed (without explicit activation): {text}")
            # Simulate typing using pyautogui
            # pyautogui.write(text) # Removed duplicate call
            print(f"[DEBUG] pyautogui.write called with: {text}")
            return f"Typed: {text}"
        except Exception as e:
            return f"Error typing text: {e}"
    
    def close_application(self, app_name: str) -> str:
        """
        Closes a specified application.
        """
        try:
            print(f"[cyan]🚫 Closing {app_name}...[/cyan]")
            
            if "notepad" in app_name.lower():
                print(f"[cyan]Attempting to close Notepad with taskkill /F /IM notepad.exe[/cyan]")
                result = subprocess.run(
                    "taskkill /F /IM notepad.exe",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                print(f"[cyan]taskkill result: {result.returncode}, stdout: {result.stdout}, stderr: {result.stderr}[/cyan]")
                if result.returncode == 0:
                    return f"Successfully closed Notepad."
                else:
                    return f"Could not close Notepad. Process may not be running or access denied."
            
            if APP_OPENER_AVAILABLE:
                app_close(app_name, match_closest=True)
                return f"Successfully closed {app_name}"
            else:
                # Fallback to taskkill for Windows
                try:
                    # Try to close using taskkill
                    result = subprocess.run(
                        f"taskkill /F /IM {app_name}.exe",
                        shell=True,
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        return f"Successfully closed {app_name}"
                    else:
                        # Try without .exe extension
                        result = subprocess.run(
                            f"taskkill /F /IM {app_name}",
                            shell=True,
                            capture_output=True,
                            text=True
                        )
                        
                        if result.returncode == 0:
                            return f"Successfully closed {app_name}"
                        else:
                            return f"Could not close {app_name}. Process may not be running."
                            
                except Exception:
                    return f"Attempted to close {app_name}, but couldn't verify success."
            
        except Exception as e:
            print(f"[red]❌ Error closing {app_name}: {e}[/red]")
            return f"I couldn't close {app_name}. Error: {str(e)}"
    
    def set_volume(self, level: int) -> str:
        """
        Set system volume level
        
        Args:
            level (int): Volume level (0-100)
            
        Returns:
            str: Result message
        """
        try:
            if not self.volume:
                return "Volume control is not available on this system."
            
            # Clamp volume between 0 and 100
            level = max(0, min(100, level))
            
            # Convert to 0.0-1.0 range
            volume_scalar = level / 100.0
            
            self.volume.SetMasterScalarVolume(volume_scalar, None)
            print(f"[green]🔊 Volume set to {level}%[/green]")
            return f"Volume set to {level}%"
            
        except Exception as e:
            print(f"[red]❌ Error setting volume: {e}[/red]")
            return f"I couldn't set the volume. Error: {str(e)}"
    
    def get_volume(self) -> str:
        """
        Get current system volume level
        
        Returns:
            str: Current volume level
        """
        try:
            if not self.volume:
                return "Volume control is not available on this system."
            
            current_volume = self.volume.GetMasterScalarVolume()
            volume_percent = int(current_volume * 100)
            return f"Current volume is {volume_percent}%"
            
        except Exception as e:
            print(f"[red]❌ Error getting volume: {e}[/red]")
            return f"I couldn't get the current volume. Error: {str(e)}"
    
    def mute_volume(self) -> str:
        """
        Mute system volume
        
        Returns:
            str: Result message
        """
        try:
            if not self.volume:
                return "Volume control is not available on this system."
            
            self.volume.SetMute(1, None)
            print("[green]🔇 Volume muted[/green]")
            return "Volume muted"
            
        except Exception as e:
            print(f"[red]❌ Error muting volume: {e}[/red]")
            return f"I couldn't mute the volume. Error: {str(e)}"
    
    def unmute_volume(self) -> str:
        """
        Unmute system volume
        
        Returns:
            str: Result message
        """
        try:
            if not self.volume:
                return "Volume control is not available on this system."
            
            self.volume.SetMute(0, None)
            print("[green]🔊 Volume unmuted[/green]")
            return "Volume unmuted"
            
        except Exception as e:
            print(f"[red]❌ Error unmuting volume: {e}[/red]")
            return f"I couldn't unmute the volume. Error: {str(e)}"
    
    def get_system_info(self) -> str:
        """
        Get basic system information
        
        Returns:
            str: System information
        """
        try:
            # Get CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Get memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used = round(memory.used / (1024**3), 2)  # GB
            memory_total = round(memory.total / (1024**3), 2)  # GB
            
            # Get disk usage (Windows C: drive)
            try:
                disk = psutil.disk_usage('C:\\')
                disk_percent = (disk.used / disk.total) * 100
                disk_used = round(disk.used / (1024**3), 2)  # GB
                disk_total = round(disk.total / (1024**3), 2)  # GB
            except Exception:
                # Fallback for other systems
                try:
                    disk = psutil.disk_usage('/')
                    disk_percent = (disk.used / disk.total) * 100
                    disk_used = round(disk.used / (1024**3), 2)  # GB
                    disk_total = round(disk.total / (1024**3), 2)  # GB
                except Exception:
                    disk_percent, disk_used, disk_total = 0, 0, 0
            
            # Get battery info (if available)
            try:
                battery = psutil.sensors_battery()
                if battery:
                    battery_info = f"Battery: {battery.percent}% {'(Charging)' if battery.power_plugged else '(Not Charging)'}"
                else:
                    battery_info = "Battery: Not available (Desktop/AC powered)"
            except:
                battery_info = "Battery: Information not available"
            
            system_info = f"""
System Information:
==================
📊 CPU Usage: {cpu_percent}%
💾 Memory: {memory_used}GB / {memory_total}GB ({memory_percent}% used)
💿 Disk: {disk_used}GB / {disk_total}GB ({disk_percent:.1f}% used)
🔋 {battery_info}
🕰️ System Time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
            return system_info
            
        except Exception as e:
            print(f"[red]❌ Error getting system info: {e}[/red]")
            return f"I couldn't get system information. Error: {str(e)}"
    
    def create_reminder(self, reminder_text: str, reminder_time: str) -> str:
        """
        Create a reminder
        
        Args:
            reminder_text (str): Reminder content
            reminder_time (str): When to remind (e.g., "2024-01-15 14:30")
            
        Returns:
            str: Result message
        """
        try:
            reminder = {
                "id": str(int(time.time())),
                "text": reminder_text,
                "time": reminder_time,
                "created": datetime.datetime.now().isoformat(),
                "completed": False
            }
            
            self.reminders.append(reminder)
            self.save_reminders()
            
            return f"Reminder created: '{reminder_text}' for {reminder_time}"
            
        except Exception as e:
            print(f"[red]❌ Error creating reminder: {e}[/red]")
            return f"I couldn't create the reminder. Error: {str(e)}"
    
    def get_reminders(self) -> str:
        """
        Get all active reminders
        
        Returns:
            str: Formatted list of reminders
        """
        try:
            active_reminders = [r for r in self.reminders if not r['completed']]
            
            if not active_reminders:
                return "You have no active reminders."
            
            reminder_list = "Your active reminders:\n\n"
            for i, reminder in enumerate(active_reminders, 1):
                reminder_list += f"{i}. {reminder['text']}\n"
                reminder_list += f"   Time: {reminder['time']}\n\n"
            
            return reminder_list
            
        except Exception as e:
            print(f"[red]❌ Error getting reminders: {e}[/red]")
            return f"I couldn't get your reminders. Error: {str(e)}"
    
    def load_reminders(self) -> None:
        """
        Load reminders from file
        """
        try:
            if os.path.exists(self.reminders_file):
                with open(self.reminders_file, 'r') as f:
                    self.reminders = json.load(f)
            else:
                self.reminders = []
        except Exception as e:
            print(f"[yellow]⚠️ Error loading reminders: {e}[/yellow]")
            self.reminders = []
    
    def save_reminders(self) -> None:
        """
        Save reminders to file
        """
        try:
            with open(self.reminders_file, 'w') as f:
                json.dump(self.reminders, f, indent=2)
        except Exception as e:
            print(f"[red]❌ Error saving reminders: {e}[/red]")
    
    def run_command(self, command: str) -> str:
        """
        Run a system command (use with caution)
        
        Args:
            command (str): Command to run
            
        Returns:
            str: Command output or error message
        """
        try:
            print(f"[cyan]💻 Running command: {command}[/cyan]")
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                return f"Command executed successfully:\n{result.stdout}"
            else:
                return f"Command failed with error:\n{result.stderr}"
                
        except subprocess.TimeoutExpired:
            return "Command timed out after 30 seconds."
        except Exception as e:
            print(f"[red]❌ Error running command: {e}[/red]")
            return f"I couldn't run the command. Error: {str(e)}"
    
    def shutdown_system(self, delay_minutes: int = 0) -> str:
        """
        Shutdown the system (with confirmation)
        
        Args:
            delay_minutes (int): Minutes to wait before shutdown
            
        Returns:
            str: Result message
        """
        try:
            if delay_minutes > 0:
                command = f"shutdown /s /t {delay_minutes * 60}"
                subprocess.run(command, shell=True)
                return f"System will shutdown in {delay_minutes} minutes."
            else:
                # Immediate shutdown (typically requires confirmation)
                return "Are you sure you want to shutdown the system immediately? This action requires manual confirmation."
                
        except Exception as e:
            print(f"[red]❌ Error initiating shutdown: {e}[/red]")
            return f"I couldn't initiate shutdown. Error: {str(e)}"
    
    def restart_system(self, delay_minutes: int = 0) -> str:
        """
        Restart the system
        
        Args:
            delay_minutes (int): Minutes to wait before restart
            
        Returns:
            str: Result message
        """
        try:
            if delay_minutes > 0:
                command = f"shutdown /r /t {delay_minutes * 60}"
                subprocess.run(command, shell=True)
                return f"System will restart in {delay_minutes} minutes."
            else:
                return "Are you sure you want to restart the system immediately? This action requires manual confirmation."
                
        except Exception as e:
            print(f"[red]❌ Error initiating restart: {e}[/red]")
            return f"I couldn't initiate restart. Error: {str(e)}"
    
    def get_running_processes(self) -> str:
        """
        Get list of running processes
        
        Returns:
            str: Formatted list of processes
        """
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    if proc.info['cpu_percent'] > 0 or proc.info['memory_percent'] > 1:
                        processes.append(proc.info)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            
            process_list = "Top running processes:\n\n"
            for i, proc in enumerate(processes[:10], 1):
                process_list += f"{i}. {proc['name']} (PID: {proc['pid']})\n"
                process_list += f"   CPU: {proc['cpu_percent']:.1f}%, Memory: {proc['memory_percent']:.1f}%\n\n"
            
            return process_list
            
        except Exception as e:
            print(f"[red]❌ Error getting processes: {e}[/red]")
            return f"I couldn't get the process list. Error: {str(e)}"
    
    def take_screenshot(self, filename: Optional[str] = None) -> str:
        """
        Take a screenshot
        
        Args:
            filename (str, optional): Custom filename for screenshot
            
        Returns:
            str: Result message
        """
        try:
            if not filename:
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
            
            filepath = os.path.join("screenshots", filename)
            
            # Create screenshots directory if it doesn't exist
            os.makedirs("screenshots", exist_ok=True)
            
            if PIL_AVAILABLE:
                # Use PIL ImageGrab for better screenshot control
                try:
                    screenshot = ImageGrab.grab()
                    screenshot.save(filepath, 'PNG')
                    print(f"[green]✅ Screenshot saved: {filepath}[/green]")
                    return f"📷 Screenshot saved as: {filepath}"
                except Exception as pil_error:
                    print(f"[yellow]⚠️ PIL screenshot failed: {pil_error}[/yellow]")
                    # Fallback to Windows method
                    pass
            
            # Fallback: Use Windows built-in screenshot tools
            try:
                # Use Windows Snipping Tool or PrintScreen
                command = 'powershell -command "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.SendKeys]::SendWait(\'{PRTSC}\')"'
                subprocess.run(command, shell=True, timeout=5)
                return f"📷 Screenshot taken (saved to clipboard). Manual save required as {filename}"
            except Exception as win_error:
                print(f"[yellow]⚠️ Windows screenshot failed: {win_error}[/yellow]")
                return "Screenshot functionality requires PIL (pip install Pillow) or manual PrintScreen key press."
            
        except Exception as e:
            print(f"[red]❌ Error taking screenshot: {e}[/red]")
            return f"I couldn't take a screenshot. Error: {str(e)}"
    
    def open_website(self, url: str) -> str:
        """
        Open a website in the default browser
        
        Args:
            url (str): Website URL
            
        Returns:
            str: Result message
        """
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            
            print(f"[cyan]🌐 Opening website: {url}[/cyan]")
            os.startfile(url)  # Windows specific
            return f"Opened {url} in your default browser"
            
        except Exception as e:
            print(f"[red]❌ Error opening website: {e}[/red]")
            return f"I couldn't open {url}. Error: {str(e)}"
    
    def search_files(self, filename: str, search_path: str = None) -> str:
        """
        Search for files on the system
        
        Args:
            filename (str): Name or pattern of file to search
            search_path (str): Path to search in (default: user's home directory)
            
        Returns:
            str: Search results
        """
        try:
            if not search_path:
                search_path = os.path.expanduser("~")
            
            print(f"[cyan]🔍 Searching for files matching '{filename}'...[/cyan]")
            
            found_files = []
            for root, dirs, files in os.walk(search_path):
                for file in files:
                    if filename.lower() in file.lower():
                        full_path = os.path.join(root, file)
                        found_files.append(full_path)
                        
                        # Limit to 10 results to avoid overwhelming output
                        if len(found_files) >= 10:
                            break
                if len(found_files) >= 10:
                    break
            
            if found_files:
                result = f"Found {len(found_files)} file(s) matching '{filename}':\n\n"
                for i, file_path in enumerate(found_files, 1):
                    result += f"{i}. {file_path}\n"
                return result
            else:
                return f"No files found matching '{filename}' in {search_path}"
                
        except Exception as e:
            print(f"[red]❌ Error searching files: {e}[/red]")
            return f"I couldn't search for files. Error: {str(e)}"
    
    def open_file_or_folder(self, path: str) -> str:
        """
        Open a file or folder
        
        Args:
            path (str): Path to file or folder
            
        Returns:
            str: Result message
        """
        try:
            if os.path.exists(path):
                os.startfile(path)
                return f"Opened: {path}"
            else:
                return f"File or folder not found: {path}"
                
        except Exception as e:
            print(f"[red]❌ Error opening file/folder: {e}[/red]")
            return f"I couldn't open {path}. Error: {str(e)}"
    
    def create_folder(self, folder_path: str) -> str:
        """
        Create a new folder
        
        Args:
            folder_path (str): Path where to create the folder
            
        Returns:
            str: Result message
        """
        try:
            os.makedirs(folder_path, exist_ok=True)
            return f"Folder created: {folder_path}"
            
        except Exception as e:
            print(f"[red]❌ Error creating folder: {e}[/red]")
            return f"I couldn't create the folder. Error: {str(e)}"
    
    def copy_file(self, source: str, destination: str) -> str:
        """
        Copy a file
        
        Args:
            source (str): Source file path
            destination (str): Destination path
            
        Returns:
            str: Result message
        """
        try:
            shutil.copy2(source, destination)
            return f"File copied from {source} to {destination}"
            
        except Exception as e:
            print(f"[red]❌ Error copying file: {e}[/red]")
            return f"I couldn't copy the file. Error: {str(e)}"
    
    def delete_file(self, file_path: str) -> str:
        """
        Delete a file (with safety check)
        
        Args:
            file_path (str): Path to file to delete
            
        Returns:
            str: Result message
        """
        try:
            if os.path.exists(file_path):
                # Safety check - don't delete system files
                system_paths = ['C:\\Windows', 'C:\\Program Files', 'C:\\Program Files (x86)']
                if any(file_path.startswith(path) for path in system_paths):
                    return "I cannot delete system files for safety reasons."
                
                os.remove(file_path)
                return f"File deleted: {file_path}"
            else:
                return f"File not found: {file_path}"
                
        except Exception as e:
            print(f"[red]❌ Error deleting file: {e}[/red]")
            return f"I couldn't delete the file. Error: {str(e)}"
    
    def get_wifi_networks(self) -> str:
        """
        Get available WiFi networks
        
        Returns:
            str: List of WiFi networks
        """
        try:
            result = subprocess.run(
                "netsh wlan show profiles",
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                lines = result.stdout.split('\n')
                networks = []
                for line in lines:
                    if 'All User Profile' in line:
                        network_name = line.split(':')[1].strip()
                        networks.append(network_name)
                
                if networks:
                    return f"Available WiFi networks:\n\n" + "\n".join(f"{i}. {net}" for i, net in enumerate(networks, 1))
                else:
                    return "No WiFi networks found."
            else:
                return "Could not retrieve WiFi network information."
                
        except Exception as e:
            print(f"[red]❌ Error getting WiFi networks: {e}[/red]")
            return f"I couldn't get WiFi networks. Error: {str(e)}"
    
    def lock_screen(self) -> str:
        """
        Lock the computer screen
        
        Returns:
            str: Result message
        """
        try:
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            return "Screen locked successfully"
            
        except Exception as e:
            print(f"[red]❌ Error locking screen: {e}[/red]")
            return f"I couldn't lock the screen. Error: {str(e)}"
    
    def empty_recycle_bin(self) -> str:
        """
        Empty the recycle bin
        
        Returns:
            str: Result message
        """
        try:
            import win32api
            import win32con
            
            win32api.SHEmptyRecycleBin(None, None, win32con.SHERB_NOCONFIRMATION | win32con.SHERB_NOPROGRESSUI | win32con.SHERB_NOSOUND)
            return "Recycle bin emptied successfully"
            
        except Exception as e:
            print(f"[red]❌ Error emptying recycle bin: {e}[/red]")
            return f"I couldn't empty the recycle bin. Error: {str(e)}"
    
    def get_disk_space(self, drive: str = "C:") -> str:
        """
        Get disk space information for a specific drive
        
        Args:
            drive (str): Drive letter (default: C:)
            
        Returns:
            str: Disk space information
        """
        try:
            if not drive.endswith(':'):
                drive += ':'
            
            usage = shutil.disk_usage(drive)
            total = usage.total / (1024**3)  # GB
            used = usage.used / (1024**3)   # GB
            free = usage.free / (1024**3)   # GB
            
            percent_used = (used / total) * 100
            
            return f"""
Disk Space for {drive}
===================
💾 Total: {total:.2f} GB
📁 Used: {used:.2f} GB ({percent_used:.1f}%)
💽 Free: {free:.2f} GB
"""
            
        except Exception as e:
            print(f"[red]❌ Error getting disk space: {e}[/red]")
            return f"I couldn't get disk space information. Error: {str(e)}"
    
    def minimize_all_windows(self) -> str:
        """
        Minimize all open windows
        
        Returns:
            str: Result message
        """
        try:
            # Windows key + D to show desktop
            keyboard.press_and_release('win+d')
            return "All windows minimized - showing desktop"
            
        except Exception as e:
            print(f"[red]❌ Error minimizing windows: {e}[/red]")
            return f"I couldn't minimize windows. Error: {str(e)}"
    
    def open_control_panel(self, section: str = "") -> str:
        """
        Open Windows Control Panel
        
        Args:
            section (str): Specific control panel section to open
            
        Returns:
            str: Result message
        """
        try:
            if section:
                command = f"control {section}"
            else:
                command = "control"
            
            subprocess.run(command, shell=True)
            return f"Opened Control Panel{' - ' + section if section else ''}"
            
        except Exception as e:
            print(f"[red]❌ Error opening Control Panel: {e}[/red]")
            return f"I couldn't open Control Panel. Error: {str(e)}"
    
    def open_task_manager(self) -> str:
        """
        Open Windows Task Manager
        
        Returns:
            str: Result message
        """
        try:
            subprocess.run("taskmgr", shell=True)
            return "Task Manager opened"
            
        except Exception as e:
            print(f"[red]❌ Error opening Task Manager: {e}[/red]")
            return f"I couldn't open Task Manager. Error: {str(e)}"
    
    def open_calculator(self) -> str:
        """
        Open Windows Calculator
        
        Returns:
            str: Result message
        """
        try:
            subprocess.run("calc", shell=True)
            return "Calculator opened"
            
        except Exception as e:
            print(f"[red]❌ Error opening Calculator: {e}[/red]")
            return f"I couldn't open Calculator. Error: {str(e)}"
    
    def open_notepad(self, file_path: str = "") -> str:
        """
        Open Notepad with optional file
        
        Args:
            file_path (str): Optional file to open in Notepad
            
        Returns:
            str: Result message
        """
        try:
            if file_path and os.path.exists(file_path):
                subprocess.run(["notepad", file_path], shell=True)
                return f"Opened {file_path} in Notepad"
            else:
                subprocess.run("notepad", shell=True)
                return "Notepad opened"
                
        except Exception as e:
            print(f"[red]❌ Error opening Notepad: {e}[/red]")
            return f"I couldn't open Notepad. Error: {str(e)}"
    
    def get_weather_info_local(self) -> str:
        """
        Get basic weather information using system location
        
        Returns:
            str: Weather information or message to use search engine
        """
        return "For weather information, please ask me to 'search for weather' or 'get weather for [your city]'."
    
    def set_wallpaper(self, image_path: str) -> str:
        """
        Set desktop wallpaper
        
        Args:
            image_path (str): Path to image file
            
        Returns:
            str: Result message
        """
        try:
            if not os.path.exists(image_path):
                return f"Image file not found: {image_path}"
            
            import win32gui
            import win32con
            
            # Set wallpaper
            win32gui.SystemParametersInfo(
                win32con.SPI_SETDESKWALLPAPER,
                0,
                image_path,
                win32con.SPIF_UPDATEINIFILE | win32con.SPIF_SENDCHANGE
            )
            
            return f"Desktop wallpaper set to: {image_path}"
            
        except Exception as e:
            print(f"[red]❌ Error setting wallpaper: {e}[/red]")
            return f"I couldn't set the wallpaper. Error: {str(e)}"
    
    def get_clipboard_content(self) -> str:
        """
        Get current clipboard content
        
        Returns:
            str: Clipboard content or message
        """
        try:
            import pyperclip
            content = pyperclip.paste()
            
            if content:
                # Limit output length for safety
                if len(content) > 200:
                    return f"Clipboard content (first 200 chars): {content[:200]}..."
                else:
                    return f"Clipboard content: {content}"
            else:
                return "Clipboard is empty"
                
        except Exception as e:
            print(f"[red]❌ Error getting clipboard: {e}[/red]")
            return f"I couldn't access the clipboard. Error: {str(e)}"
    
    def set_clipboard_content(self, text: str) -> str:
        """
        Set clipboard content
        
        Args:
            text (str): Text to copy to clipboard
            
        Returns:
            str: Result message
        """
        try:
            import pyperclip
            pyperclip.copy(text)
            return f"Text copied to clipboard: {text[:50]}{'...' if len(text) > 50 else ''}"
            
        except Exception as e:
            print(f"[red]❌ Error setting clipboard: {e}[/red]")
            return f"I couldn't set the clipboard. Error: {str(e)}"
    
    def press_key_combination(self, keys: str) -> str:
        """
        Press a key combination
        
        Args:
            keys (str): Key combination (e.g., 'ctrl+c', 'alt+tab')
            
        Returns:
            str: Result message
        """
        try:
            keyboard.press_and_release(keys)
            return f"Key combination pressed: {keys}"
            
        except Exception as e:
            print(f"[red]❌ Error pressing keys: {e}[/red]")
            return f"I couldn't press the key combination. Error: {str(e)}"
    
    def type_text(self, text: str) -> str:
        """
        Types the given text using keyboard simulation.
        """
        try:
            print(f"[DEBUG] type_text called with text: {text}")
            try:
                # Empty try block is not valid, so we'll pass and handle in except
                pass
            except Exception as e:
                print(f"[red]❌ Error: {e}[/red]")
                # Attempt to find Notepad window and activate it
                notepad_window = None
                for window in pyautogui.getAllWindows():
                    if "notepad" in window.title.lower() and "untitled" in window.title.lower():
                        notepad_window = window
                        break
            
            if notepad_window:
                print(f"[DEBUG] Found Notepad window: {notepad_window.title}")
                notepad_window.activate()
                # Give some time for the window to activate
                time.sleep(0.5)
                print(f"[DEBUG] Notepad window activated. Attempting to type: {text}")
                pyautogui.write(text)
                print(f"[DEBUG] Successfully typed: {text}")
            else:
                print("[DEBUG] Notepad window not found or not active. Typing without explicit activation.")
                pyautogui.write(text)
                print(f"[DEBUG] Successfully typed (without explicit activation): {text}")
            # Simulate typing using pyautogui
            # pyautogui.write(text) # Removed duplicate call
            print(f"[DEBUG] pyautogui.write called with: {text}")
            return f"Typed: {text}"
        except Exception as e:
            return f"Error typing text: {e}"
    
    def advanced_screenshot(self, region: tuple = None) -> str:
        """
        Take an advanced screenshot with optional region
        
        Args:
            region (tuple): Optional (x, y, width, height) region to capture
            
        Returns:
            str: Result message
        """
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jarvis_screenshot_{timestamp}.png"
            filepath = os.path.join("screenshots", filename)
            
            # Create screenshots directory if it doesn't exist
            os.makedirs("screenshots", exist_ok=True)
            
            if PIL_AVAILABLE:
                # Use PIL for advanced screenshot functionality
                try:
                    if region:
                        # Capture specific region
                        screenshot = ImageGrab.grab(bbox=region)
                    else:
                        # Capture full screen
                        screenshot = ImageGrab.grab()
                    
                    screenshot.save(filepath, 'PNG')
                    print(f"[green]✅ Screenshot saved: {filepath}[/green]")
                    return f"📷 Screenshot saved as: {filepath}"
                    
                except Exception as pil_error:
                    print(f"[yellow]⚠️ PIL screenshot error: {pil_error}[/yellow]")
                    return f"PIL screenshot failed: {str(pil_error)}"
            else:
                return "Advanced screenshot requires PIL. Install with: pip install Pillow"
            
        except Exception as e:
            print(f"[red]❌ Error taking screenshot: {e}[/red]")
            return f"I couldn't take a screenshot. Error: {str(e)}"
    
    def sleep_system(self) -> str:
        """
        Put the system to sleep
        
        Returns:
            str: Result message
        """
        try:
            subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
            return "System is going to sleep"
            
        except Exception as e:
            print(f"[red]❌ Error putting system to sleep: {e}[/red]")
            return f"I couldn't put the system to sleep. Error: {str(e)}"
    
    def open_youtube_video(self, search_query: str) -> str:
        """
        Open YouTube and search for a video
        
        Args:
            search_query (str): Video search query
            
        Returns:
            str: Result message
        """
        try:
            search_url = f"https://www.youtube.com/results?search_query={search_query.replace(' ', '+')}"
            webbrowser.open(search_url)
            return f"Opened YouTube search for: {search_query}"
            
        except Exception as e:
            print(f"[red]❌ Error opening YouTube: {e}[/red]")
            return f"I couldn't open YouTube. Error: {str(e)}"
    
    def open_google_search(self, query: str) -> str:
        """
        Open Google search in browser
        
        Args:
            query (str): Search query
            
        Returns:
            str: Result message
        """
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            return f"Opened Google search for: {query}"
            
        except Exception as e:
            print(f"[red]❌ Error opening Google search: {e}[/red]")
            return f"I couldn't open Google search. Error: {str(e)}"
    
    def get_network_info(self) -> str:
        """
        Get network information
        
        Returns:
            str: Network information
        """
        try:
            # Get network interfaces
            interfaces = psutil.net_if_addrs()
            active_interfaces = []
            
            for interface_name, interface_addresses in interfaces.items():
                for address in interface_addresses:
                    if address.family == 2:  # IPv4
                        active_interfaces.append(f"{interface_name}: {address.address}")
            
            # Get network statistics
            net_io = psutil.net_io_counters()
            
            info = f"""
Network Information:
==================
🌐 Active Interfaces:
{chr(10).join(active_interfaces[:5])}  # Show first 5

📊 Network Statistics:
📈 Bytes Sent: {net_io.bytes_sent / (1024**2):.2f} MB
📉 Bytes Received: {net_io.bytes_recv / (1024**2):.2f} MB
📦 Packets Sent: {net_io.packets_sent:,}
📥 Packets Received: {net_io.packets_recv:,}
"""
            return info
            
        except Exception as e:
            print(f"[red]❌ Error getting network info: {e}[/red]")
            return f"I couldn't get network information. Error: {str(e)}"
    
    def kill_process(self, process_name: str) -> str:
        """
        Terminate a process by name (use with caution)
        
        Args:
            process_name (str): Name of the process to terminate
            
        Returns:
            str: Result message
        """
        try:
            # Safety check - don't kill critical system processes
            critical_processes = ['explorer.exe', 'winlogon.exe', 'csrss.exe', 'lsass.exe', 'services.exe']
            if process_name.lower() in [p.lower() for p in critical_processes]:
                return f"I cannot terminate {process_name} as it's a critical system process."
            
            killed = False
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'].lower() == process_name.lower():
                        proc.terminate()
                        killed = True
                        print(f"[green]✅ Terminated process: {process_name}[/green]")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if killed:
                return f"Process '{process_name}' terminated successfully"
            else:
                return f"Process '{process_name}' not found or already terminated"
                
        except Exception as e:
            print(f"[red]❌ Error killing process: {e}[/red]")
            return f"I couldn't terminate the process. Error: {str(e)}"
    
    def create_text_file(self, filename: str, content: str, directory: str = ".") -> str:
        """
        Create a text file with content
        
        Args:
            filename (str): Name of the file to create
            content (str): Content to write to file
            directory (str): Directory to create file in
            
        Returns:
            str: Result message
        """
        try:
            filepath = os.path.join(directory, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return f"Text file created: {filepath}"
            
        except Exception as e:
            print(f"[red]❌ Error creating text file: {e}[/red]")
            return f"I couldn't create the text file. Error: {str(e)}"

# Example usage and testing
if __name__ == "__main__":
    automation = JarvisAutomation()
    
    print("[green]🤖 Jarvis Automation initialized![/green]")
    
    # Test system info
    print("\n[blue]System Information:[/blue]")
    print(automation.get_system_info())
    
    # Test volume control
    if automation.volume:
        print("\n[blue]Volume Control:[/blue]")
        print(automation.get_volume())
    
    # Test process list
    print("\n[blue]Running Processes:[/blue]")
    print(automation.get_running_processes())
    
    print("[green]✅ Automation testing completed![/green]")
