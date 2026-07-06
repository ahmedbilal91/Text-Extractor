"""
Unit tests for configuration module.
"""

import unittest
import tempfile
import os
from pathlib import Path

from config import Config


class TestConfig(unittest.TestCase):
    """Test cases for Config class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.config_path = os.path.join(self.temp_dir, "test_config.json")
    
    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.config_path):
            os.remove(self.config_path)
        os.rmdir(self.temp_dir)
    
    def test_default_config(self):
        """Test that default configuration is loaded when file doesn't exist."""
        config = Config(self.config_path)
        self.assertEqual(config.hotkey, "ctrl+shift+o")
        self.assertEqual(config.ocr_language, "eng")
        self.assertTrue(config.auto_copy_to_clipboard)
    
    def test_get_set_config(self):
        """Test getting and setting configuration values."""
        config = Config(self.config_path)
        config.set("hotkey", "ctrl+alt+o")
        self.assertEqual(config.get("hotkey"), "ctrl+alt+o")
    
    def test_nested_config(self):
        """Test nested configuration access."""
        config = Config(self.config_path)
        self.assertEqual(config.get("window.default_width"), 800)
        config.set("window.default_width", 1024)
        self.assertEqual(config.get("window.default_width"), 1024)


if __name__ == "__main__":
    unittest.main()
