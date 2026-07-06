"""
System tray service for QuickOCR.
Provides a tray icon with menu options for controlling the application.
"""

import logging
import threading
import time

import pystray
from PIL import Image, ImageDraw

from config import Config
from auto_startup import AutoStartup


class TrayService:
    """System tray service for QuickOCR."""
    
    def __init__(self, config: Config):
        """
        Initialize tray service.
        
        Args:
            config: Application configuration
        """
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.icon = None
        self._running = False
        
        # Initialize auto-startup manager
        self.auto_startup = AutoStartup("QuickOCR")
        
    def create_icon_image(self) -> Image.Image:
        """
        Create a simple icon image for the tray.
        
        Returns:
            PIL Image object for the tray icon
        """
        # Create a simple icon with "OCR" text
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), color=(0, 120, 215))
        draw = ImageDraw.Draw(image)
        
        # Draw a simple border
        draw.rectangle([2, 2, width-3, height-3], outline=(255, 255, 255), width=2)
        
        # Draw text
        try:
            draw.text((10, 20), "OCR", fill=(255, 255, 255))
        except Exception:
            # If font not available, just use the colored box
            pass
        
        return image
    
    def on_exit(self, icon, item) -> None:
        """
        Handle Exit menu item click.
        
        Args:
            icon: Tray icon instance
            item: Menu item that was clicked
        """
        self.logger.info("Exit requested from tray menu")
        self._running = False
        icon.stop()
    
    def on_show_config(self, icon, item) -> None:
        """
        Handle Show Config menu item click.
        
        Args:
            icon: Tray icon instance
            item: Menu item that was clicked
        """
        self.logger.info("Configuration requested from tray menu")
        self.logger.info(f"Current config: {self.config._config}")
    
    def on_toggle_startup(self, icon, item) -> None:
        """
        Handle Toggle Startup menu item click.
        
        Args:
            icon: Tray icon instance
            item: Menu item that was clicked
        """
        self.logger.info("Toggle startup requested from tray menu")
        
        if self.auto_startup.is_enabled():
            if self.auto_startup.disable():
                self.logger.info("Auto-startup disabled")
            else:
                self.logger.error("Failed to disable auto-startup")
        else:
            if self.auto_startup.enable():
                self.logger.info("Auto-startup enabled")
            else:
                self.logger.error("Failed to enable auto-startup")
    
    def get_startup_status_text(self) -> str:
        """
        Get the current startup status text for menu item.
        
        Returns:
            Menu item text showing current status
        """
        if self.auto_startup.is_enabled():
            return "Disable Auto-Startup"
        else:
            return "Enable Auto-Startup"
    
    def create_menu(self) -> pystray.Menu:
        """
        Create the tray menu.
        
        Returns:
            pystray Menu object
        """
        return pystray.Menu(
            pystray.MenuItem("Show Config", self.on_show_config),
            pystray.MenuItem(self.get_startup_status_text(), self.on_toggle_startup),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self.on_exit)
        )
    
    def run(self) -> None:
        """Run the tray service in the main thread."""
        self._running = True
        self.logger.info("Creating tray icon...")
        
        # Create icon image
        icon_image = self.create_icon_image()
        
        # Create menu
        menu = self.create_menu()
        
        # Create and run icon
        self.icon = pystray.Icon(
            "quickocr",
            icon_image,
            "QuickOCR - Text Extraction Tool",
            menu
        )
        
        self.logger.info("Tray icon created and running")
        self.icon.run()
        
        self.logger.info("Tray service stopped")
