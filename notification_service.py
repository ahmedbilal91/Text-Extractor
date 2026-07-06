"""
Notification service module for QuickOCR.
Provides desktop notifications for OCR results.
"""

import logging
import threading
import time
from typing import Optional


class NotificationService:
    """Desktop notification service for QuickOCR."""
    
    def __init__(self):
        """Initialize notification service."""
        self.logger = logging.getLogger(__name__)
    
    def show_success(self, message: str, duration: int = 3) -> None:
        """
        Show success notification.
        
        Args:
            message: Success message to display
            duration: Duration in seconds to show notification
        """
        self._show_notification("QuickOCR - Success", message, duration)
    
    def show_error(self, message: str, duration: int = 5) -> None:
        """
        Show error notification.
        
        Args:
            message: Error message to display
            duration: Duration in seconds to show notification
        """
        self._show_notification("QuickOCR - Error", message, duration)
    
    def show_info(self, message: str, duration: int = 3) -> None:
        """
        Show info notification.
        
        Args:
            message: Info message to display
            duration: Duration in seconds to show notification
        """
        self._show_notification("QuickOCR", message, duration)
    
    def _show_notification(self, title: str, message: str, duration: int) -> None:
        """
        Show desktop notification.
        
        Args:
            title: Notification title
            message: Notification message
            duration: Duration in seconds
        """
        try:
            # Use Windows toast notification via win10toast if available
            try:
                from win10toast import ToastNotifier
                toaster = ToastNotifier()
                toaster.show_toast(
                    title,
                    message,
                    duration=duration,
                    threaded=True
                )
                self.logger.info(f"Notification shown: {title} - {message}")
                return
            except ImportError:
                pass
            
            # Fallback: Use system tray balloon notification
            # This requires the tray service to be available
            self.logger.info(f"Notification (fallback): {title} - {message}")
            
        except Exception as e:
            self.logger.warning(f"Failed to show notification: {e}")
    
    def show_ocr_success(self, text_length: int, copied: bool = True) -> None:
        """
        Show OCR success notification.
        
        Args:
            text_length: Length of extracted text
            copied: Whether text was copied to clipboard
        """
        if copied:
            message = f"Extracted {text_length} characters and copied to clipboard"
        else:
            message = f"Extracted {text_length} characters"
        
        self.show_success(message)
    
    def show_ocr_error(self, error_type: str) -> None:
        """
        Show OCR error notification.
        
        Args:
            error_type: Type of error (e.g., "capture", "ocr", "clipboard")
        """
        messages = {
            "capture": "Failed to capture screen region",
            "ocr": "Failed to extract text from image",
            "clipboard": "Failed to copy text to clipboard",
            "selection": "Region selection cancelled"
        }
        
        message = messages.get(error_type, "An error occurred")
        self.show_error(message)
