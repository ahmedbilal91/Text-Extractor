"""
Auto-startup module for QuickOCR.
Manages Windows startup registration for automatic application launch.
"""

import logging
import os
import sys
from pathlib import Path
from typing import Optional
import winreg


class AutoStartup:
    """Manages Windows auto-startup for QuickOCR application."""
    
    def __init__(self, app_name: str = "QuickOCR"):
        """
        Initialize auto-startup manager.
        
        Args:
            app_name: Name of the application for registry entry
        """
        self.app_name = app_name
        self.logger = logging.getLogger(__name__)
        
        # Get the path to the current executable
        if getattr(sys, 'frozen', False):
            # Running as compiled executable
            self.app_path = sys.executable
        else:
            # Running as Python script
            self.app_path = str(Path(__file__).parent / "main.py")
        
        self.logger.info(f"Auto-startup initialized for: {self.app_name}")
        self.logger.info(f"Application path: {self.app_path}")
    
    def is_enabled(self) -> bool:
        """
        Check if auto-startup is currently enabled.
        
        Returns:
            True if auto-startup is enabled, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_READ
            )
            
            try:
                value, _ = winreg.QueryValueEx(key, self.app_name)
                return value == self.app_path
            except FileNotFoundError:
                return False
            finally:
                winreg.CloseKey(key)
                
        except Exception as e:
            self.logger.error(f"Error checking auto-startup status: {e}")
            return False
    
    def enable(self) -> bool:
        """
        Enable auto-startup for the application.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            
            winreg.SetValueEx(
                key,
                self.app_name,
                0,
                winreg.REG_SZ,
                self.app_path
            )
            
            winreg.CloseKey(key)
            self.logger.info(f"Auto-startup enabled for {self.app_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error enabling auto-startup: {e}")
            return False
    
    def disable(self) -> bool:
        """
        Disable auto-startup for the application.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run",
                0,
                winreg.KEY_SET_VALUE
            )
            
            try:
                winreg.DeleteValue(key, self.app_name)
                self.logger.info(f"Auto-startup disabled for {self.app_name}")
                return True
            except FileNotFoundError:
                self.logger.warning(f"Auto-startup was not enabled for {self.app_name}")
                return True
            finally:
                winreg.CloseKey(key)
                
        except Exception as e:
            self.logger.error(f"Error disabling auto-startup: {e}")
            return False
    
    def toggle(self) -> bool:
        """
        Toggle auto-startup status.
        
        Returns:
            True if enabled after toggle, False if disabled
        """
        if self.is_enabled():
            self.disable()
            return False
        else:
            self.enable()
            return True
    
    def get_startup_command(self) -> str:
        """
        Get the command that would be used for startup.
        
        Returns:
            Command string for startup
        """
        return self.app_path
    
    def create_shortcut(self, startup_folder: Optional[Path] = None) -> bool:
        """
        Create a shortcut in the Windows startup folder (alternative method).
        
        Args:
            startup_folder: Path to startup folder. If None, uses default.
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if startup_folder is None:
                startup_folder = Path(
                    os.getenv('APPDATA') or 
                    os.path.expanduser('~/AppData/Roaming')
                ) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
            
            startup_folder.mkdir(parents=True, exist_ok=True)
            
            shortcut_path = startup_folder / f"{self.app_name}.lnk"
            
            # Use PowerShell to create shortcut
            import subprocess
            ps_script = f"""
            $WshShell = New-Object -comObject WScript.Shell
            $Shortcut = $WshShell.CreateShortcut("{shortcut_path}")
            $Shortcut.TargetPath = "{self.app_path}"
            $Shortcut.WorkingDirectory = "{Path(self.app_path).parent}"
            $Shortcut.Description = "QuickOCR - Text extraction from screen"
            $Shortcut.Save()
            """
            
            result = subprocess.run(
                ["powershell", "-Command", ps_script],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f"Shortcut created in startup folder: {shortcut_path}")
                return True
            else:
                self.logger.error(f"Failed to create shortcut: {result.stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error creating shortcut: {e}")
            return False
    
    def remove_shortcut(self, startup_folder: Optional[Path] = None) -> bool:
        """
        Remove shortcut from Windows startup folder.
        
        Args:
            startup_folder: Path to startup folder. If None, uses default.
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if startup_folder is None:
                startup_folder = Path(
                    os.getenv('APPDATA') or 
                    os.path.expanduser('~/AppData/Roaming')
                ) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
            
            shortcut_path = startup_folder / f"{self.app_name}.lnk"
            
            if shortcut_path.exists():
                shortcut_path.unlink()
                self.logger.info(f"Shortcut removed from startup folder: {shortcut_path}")
                return True
            else:
                self.logger.warning(f"Shortcut not found: {shortcut_path}")
                return True
                
        except Exception as e:
            self.logger.error(f"Error removing shortcut: {e}")
            return False
