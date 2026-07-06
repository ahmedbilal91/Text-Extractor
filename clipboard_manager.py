"""
Clipboard manager module for QuickOCR.
Handles copying text to system clipboard.
"""

import logging
import pyperclip
from typing import Optional


class ClipboardManager:
    """Clipboard manager for copying extracted text."""
    
    def __init__(self):
        """Initialize clipboard manager."""
        self.logger = logging.getLogger(__name__)
        
        # Test clipboard availability
        try:
            pyperclip.paste()
            self.logger.info("Clipboard manager initialized successfully")
        except Exception as e:
            self.logger.warning(f"Clipboard may not be available: {e}")
    
    def copy_text(self, text: str) -> bool:
        """
        Copy text to system clipboard.
        
        Args:
            text: Text to copy to clipboard
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Validate input
            if text is None:
                self.logger.error("Cannot copy None to clipboard")
                return False
            
            if not isinstance(text, str):
                self.logger.error(f"Expected string, got {type(text)}")
                return False
            
            self.logger.info(f"Copying text to clipboard (length: {len(text)} characters)")
            
            # Copy to clipboard
            pyperclip.copy(text)
            
            # Verify the copy was successful
            clipboard_content = pyperclip.paste()
            if clipboard_content == text:
                self.logger.info("Text copied to clipboard successfully")
                return True
            else:
                self.logger.warning("Clipboard verification failed - content mismatch")
                return False
                
        except Exception as e:
            self.logger.error(f"Error copying text to clipboard: {e}", exc_info=True)
            return False
    
    def get_text(self) -> Optional[str]:
        """
        Get current text from clipboard.
        
        Returns:
            Current clipboard text as string, or None if unavailable
        """
        try:
            self.logger.debug("Getting text from clipboard")
            clipboard_content = pyperclip.paste()
            
            if clipboard_content:
                self.logger.info(f"Retrieved clipboard text (length: {len(clipboard_content)} characters)")
            else:
                self.logger.info("Clipboard is empty")
            
            return clipboard_content
            
        except Exception as e:
            self.logger.error(f"Error getting clipboard content: {e}", exc_info=True)
            return None
    
    def clear(self) -> bool:
        """
        Clear the clipboard.
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info("Clearing clipboard")
            pyperclip.copy("")
            self.logger.info("Clipboard cleared successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Error clearing clipboard: {e}", exc_info=True)
            return False
    
    def is_available(self) -> bool:
        """
        Check if clipboard is available.
        
        Returns:
            True if clipboard operations are available, False otherwise
        """
        try:
            pyperclip.paste()
            return True
        except Exception:
            return False
