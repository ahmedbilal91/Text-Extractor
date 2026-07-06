"""
Capture engine module for QuickOCR.
Handles screen capture functionality.
"""

import logging
from typing import Optional
import mss
import mss.tools
from PIL import Image


class CaptureEngine:
    """Screen capture engine for OCR processing."""
    
    def __init__(self):
        """Initialize capture engine."""
        self.logger = logging.getLogger(__name__)
        self.sct = mss.mss()
    
    def capture_region(self, x: int, y: int, width: int, height: int) -> Optional[Image.Image]:
        """
        Capture a specific region of the screen.
        
        Args:
            x: Starting X coordinate
            y: Starting Y coordinate
            width: Width of region to capture
            height: Height of region to capture
            
        Returns:
            Captured image as PIL Image object, or None if capture fails
        """
        try:
            self.logger.info(f"Capturing region: x={x}, y={y}, w={width}, h={height}")
            
            # Validate coordinates
            if width <= 0 or height <= 0:
                self.logger.error(f"Invalid dimensions: width={width}, height={height}")
                return None
            
            # Define the monitor region to capture
            monitor = {
                "top": y,
                "left": x,
                "width": width,
                "height": height
            }
            
            # Capture the screen region
            screenshot = self.sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            self.logger.info(f"Successfully captured region: {width}x{height}")
            return img
            
        except Exception as e:
            self.logger.error(f"Error capturing region: {e}", exc_info=True)
            return None
    
    def capture_full_screen(self) -> Optional[Image.Image]:
        """
        Capture the entire screen.
        
        Returns:
            Captured image as PIL Image object, or None if capture fails
        """
        try:
            self.logger.info("Capturing full screen")
            
            # Get the primary monitor
            monitor = self.sct.monitors[1]  # monitors[0] is all monitors combined
            
            # Capture the screen
            screenshot = self.sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            self.logger.info(f"Successfully captured full screen: {img.width}x{img.height}")
            return img
            
        except Exception as e:
            self.logger.error(f"Error capturing full screen: {e}", exc_info=True)
            return None
    
    def capture_monitor(self, monitor_index: int = 1) -> Optional[Image.Image]:
        """
        Capture a specific monitor.
        
        Args:
            monitor_index: Index of monitor to capture (1-based)
            
        Returns:
            Captured image as PIL Image object, or None if capture fails
        """
        try:
            self.logger.info(f"Capturing monitor {monitor_index}")
            
            # Validate monitor index
            if monitor_index < 1 or monitor_index >= len(self.sct.monitors):
                self.logger.error(f"Invalid monitor index: {monitor_index}")
                return None
            
            # Get the specified monitor
            monitor = self.sct.monitors[monitor_index]
            
            # Capture the monitor
            screenshot = self.sct.grab(monitor)
            
            # Convert to PIL Image
            img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
            
            self.logger.info(f"Successfully captured monitor {monitor_index}: {img.width}x{img.height}")
            return img
            
        except Exception as e:
            self.logger.error(f"Error capturing monitor {monitor_index}: {e}", exc_info=True)
            return None
    
    def get_monitor_info(self) -> list:
        """
        Get information about available monitors.
        
        Returns:
            List of monitor dictionaries
        """
        try:
            monitors = self.sct.monitors
            self.logger.info(f"Found {len(monitors) - 1} monitor(s)")
            return monitors
        except Exception as e:
            self.logger.error(f"Error getting monitor info: {e}", exc_info=True)
            return []
    
    def close(self):
        """Clean up resources."""
        try:
            if self.sct:
                self.sct.close()
                self.logger.info("Capture engine closed")
        except Exception as e:
            self.logger.error(f"Error closing capture engine: {e}", exc_info=True)
