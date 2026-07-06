"""
Configuration management for QuickOCR.
Handles loading and saving application settings.
"""

import json
import os
from pathlib import Path
from typing import Dict, Any


class Config:
    """Configuration manager for QuickOCR application."""
    
    DEFAULT_CONFIG = {
        "hotkey": "ctrl+shift+t",
        "ocr_language": "eng",
        "auto_copy_to_clipboard": True,
        "show_notifications": True,
        "auto_start": False,
        "log_level": "INFO",
        "window": {
            "default_width": 800,
            "default_height": 600
        }
    }
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration manager.
        
        Args:
            config_path: Path to configuration file. If None, uses default location.
        """
        if config_path is None:
            self.config_dir = Path.home() / ".quickocr"
            self.config_dir.mkdir(exist_ok=True)
            self.config_path = self.config_dir / "config.json"
        else:
            self.config_path = Path(config_path)
        
        self._config: Dict[str, Any] = {}
        self.load()
    
    def load(self) -> None:
        """Load configuration from file."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    self._config = json.load(f)
                # Merge with defaults to ensure all keys exist
                self._config = self._merge_with_defaults(self._config)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config: {e}. Using defaults.")
                self._config = self.DEFAULT_CONFIG.copy()
        else:
            self._config = self.DEFAULT_CONFIG.copy()
            self.save()
    
    def save(self) -> None:
        """Save configuration to file."""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, indent=4)
        except IOError as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.
        
        Args:
            key: Configuration key (supports nested keys with dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value.
        
        Args:
            key: Configuration key (supports nested keys with dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
        self.save()
    
    def _merge_with_defaults(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """Merge loaded config with defaults to ensure all keys exist."""
        merged = self.DEFAULT_CONFIG.copy()
        for key, value in config.items():
            if isinstance(value, dict) and key in merged and isinstance(merged[key], dict):
                merged[key] = {**merged[key], **value}
            else:
                merged[key] = value
        return merged
    
    @property
    def hotkey(self) -> str:
        """Get the configured hotkey."""
        return self.get("hotkey", "ctrl+shift+o")
    
    @property
    def ocr_language(self) -> str:
        """Get the OCR language."""
        return self.get("ocr_language", "eng")
    
    @property
    def auto_copy_to_clipboard(self) -> bool:
        """Get auto-copy to clipboard setting."""
        return self.get("auto_copy_to_clipboard", True)
    
    @property
    def show_notifications(self) -> bool:
        """Get show notifications setting."""
        return self.get("show_notifications", True)
    
    @property
    def log_level(self) -> str:
        """Get log level setting."""
        return self.get("log_level", "INFO")
    
    @property
    def auto_start(self) -> bool:
        """Get auto-start setting."""
        return self.get("auto_start", False)
