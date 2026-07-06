"""
Hotkey listener module for QuickOCR.
Monitors global keyboard shortcuts to trigger OCR actions.
"""

import logging
from threading import Thread
from pynput import keyboard
from pynput.keyboard import Key, KeyCode


class HotkeyListener:
    """Global hotkey listener for triggering OCR capture."""
    
    def __init__(self, hotkey: str):
        """
        Initialize hotkey listener.
        
        Args:
            hotkey: Hotkey combination (e.g., "ctrl+shift+t")
        """
        self.hotkey = hotkey.lower()
        self.logger = logging.getLogger(__name__)
        self._callback = None
        self._listener = None
        self._listener_thread = None
        self._running = False
    
    def set_callback(self, callback) -> None:
        """
        Set the callback function to execute when hotkey is pressed.
        
        Args:
            callback: Function to call when hotkey is triggered
        """
        self._callback = callback
        self.logger.info(f"Hotkey callback set for: {self.hotkey}")
    
    def _parse_hotkey(self, hotkey: str):
        """
        Parse hotkey string into pynput format.
        
        Args:
            hotkey: Hotkey string (e.g., "ctrl+shift+t")
            
        Returns:
            List of Key/KeyCode objects
        """
        parts = hotkey.split('+')
        keys = []
        
        for part in parts:
            part = part.strip().lower()
            if part == 'ctrl':
                keys.append(Key.ctrl)
            elif part == 'shift':
                keys.append(Key.shift)
            elif part == 'alt':
                keys.append(Key.alt)
            elif part == 'cmd' or part == 'win':
                keys.append(Key.cmd)
            elif len(part) == 1:
                keys.append(KeyCode.from_char(part))
            else:
                # Try to parse as special key
                try:
                    keys.append(getattr(Key, part))
                except AttributeError:
                    keys.append(KeyCode.from_char(part))
        
        return keys
    
    def _on_press(self, key):
        """
        Handle key press events.
        
        Args:
            key: The key that was pressed
        """
        try:
            if hasattr(key, 'char') and key.char:
                key_str = key.char.lower()
            else:
                key_str = str(key).lower()
            
            self.logger.debug(f"Key pressed: {key_str}")
        except AttributeError:
            self.logger.debug(f"Special key pressed: {key}")
    
    def _on_activate(self):
        """Handle hotkey activation."""
        self.logger.info(f"Hotkey activated: {self.hotkey}")
        if self._callback:
            try:
                self._callback()
            except Exception as e:
                self.logger.error(f"Error executing hotkey callback: {e}", exc_info=True)
    
    def start(self) -> None:
        """Start listening for hotkeys."""
        if self._running:
            self.logger.warning("Hotkey listener already running")
            return
        
        self.logger.info(f"Starting hotkey listener for: {self.hotkey}")
        
        # Convert hotkey string to pynput format
        # pynput expects format like '<ctrl>+<shift>+t'
        pynput_hotkey = self._convert_to_pynput_format(self.hotkey)
        
        # Create keyboard listener with hotkey
        self._listener = keyboard.GlobalHotKeys({
            pynput_hotkey: self._on_activate
        })
        
        self._running = True
        self._listener.start()
        
        self.logger.info(f"Hotkey listener started successfully for: {self.hotkey}")
    
    def _convert_to_pynput_format(self, hotkey: str) -> str:
        """
        Convert hotkey string to pynput format.
        
        Args:
            hotkey: Hotkey string (e.g., "ctrl+shift+t")
            
        Returns:
            pynput format string (e.g., "<ctrl>+<shift>+t")
        """
        parts = hotkey.split('+')
        converted_parts = []
        
        for part in parts:
            part = part.strip().lower()
            if part in ['ctrl', 'shift', 'alt', 'cmd', 'win']:
                converted_parts.append(f"<{part}>")
            else:
                converted_parts.append(part)
        
        return "+".join(converted_parts)
    
    def stop(self) -> None:
        """Stop listening for hotkeys."""
        if not self._running:
            self.logger.warning("Hotkey listener not running")
            return
        
        self.logger.info("Stopping hotkey listener")
        
        if self._listener:
            self._listener.stop()
            self._listener = None
        
        self._running = False
        self.logger.info("Hotkey listener stopped")
