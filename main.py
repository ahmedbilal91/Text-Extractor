"""
Main entry point for QuickOCR application.
Initializes logging, configuration, and starts the system tray service.
"""

import logging
import sys
from pathlib import Path

from config import Config
from tray_service import TrayService
from hotkey_listener import HotkeyListener
from region_selector import RegionSelector
from capture_engine import CaptureEngine
from ocr_engine import OCREngine
from clipboard_manager import ClipboardManager
from notification_service import NotificationService
from auto_startup import AutoStartup


def setup_logging(log_level: str = "INFO") -> None:
    """
    Configure application logging.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    log_dir = Path.home() / ".quickocr" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    log_file = log_dir / "quickocr.log"
    
    # Configure logging format
    log_format = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format = "%Y-%m-%d %H:%M:%S"
    
    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    logger = logging.getLogger(__name__)
    logger.info(f"Logging initialized. Log file: {log_file}")
    logger.info(f"Log level: {log_level}")


def main() -> None:
    """Main application entry point."""
    try:
        # Load configuration
        config = Config()
        
        # Setup logging
        setup_logging(config.log_level)
        logger = logging.getLogger(__name__)
        
        logger.info("=" * 50)
        logger.info("QuickOCR Application Starting")
        logger.info("=" * 50)
        logger.info(f"Configured hotkey: {config.hotkey}")
        
        # Check auto-startup status
        auto_startup = AutoStartup("QuickOCR")
        if auto_startup.is_enabled():
            logger.info("Auto-startup is enabled - QuickOCR will start with Windows")
        else:
            logger.info("Auto-startup is disabled - QuickOCR will not start with Windows")
        
        # Enable auto-startup if configured
        if config.auto_start and not auto_startup.is_enabled():
            logger.info("Auto-startup is enabled in config, enabling Windows startup...")
            if auto_startup.enable():
                logger.info("Auto-startup successfully enabled")
            else:
                logger.error("Failed to enable auto-startup")
        
        # Initialize region selector
        region_selector = RegionSelector()
        
        # Initialize capture engine
        capture_engine = CaptureEngine()
        
        # Initialize OCR engine
        ocr_engine = OCREngine(language=config.ocr_language)
        
        # Check if Tesseract is available
        if not ocr_engine.is_available():
            logger.warning("Tesseract OCR is not available. Text extraction will not work.")
            logger.warning("Please install Tesseract OCR from: https://github.com/UB-Mannheim/tesseract/wiki")
        
        # Initialize clipboard manager
        clipboard_manager = ClipboardManager()
        
        # Check if clipboard is available
        if not clipboard_manager.is_available():
            logger.warning("Clipboard may not be available. Auto-copy functionality may not work.")
        
        # Initialize notification service
        notification_service = NotificationService()
        
        # Initialize hotkey listener
        hotkey_listener = HotkeyListener(config.hotkey)
        
        # Define callback for hotkey activation
        def on_hotkey_activated():
            """Callback function when hotkey is pressed - Complete OCR workflow."""
            logger.info("HOTKEY ACTIVATED! Starting OCR workflow...")
            
            try:
                # Step 1: Region Selection
                logger.info("Step 1/5: Opening region selector...")
                result = region_selector.select_region()
                
                if not result:
                    logger.info("Region selection cancelled or too small")
                    if config.show_notifications:
                        notification_service.show_ocr_error("selection")
                    return
                
                x, y, width, height = result
                logger.info(f"Step 1/5: Region selected - x={x}, y={y}, width={width}, height={height}")
                
                # Step 2: Screen Capture
                logger.info("Step 2/5: Capturing screen region...")
                captured_image = capture_engine.capture_region(x, y, width, height)
                
                if not captured_image:
                    logger.error("Step 2/5: Failed to capture screen region")
                    if config.show_notifications:
                        notification_service.show_ocr_error("capture")
                    return
                
                logger.info(f"Step 2/5: Screen captured successfully - {captured_image.width}x{captured_image.height}")
                
                # Step 3: OCR Text Extraction
                logger.info("Step 3/5: Extracting text with OCR...")
                extracted_text = ocr_engine.extract_text(captured_image)
                
                if not extracted_text:
                    logger.warning("Step 3/5: No text extracted from image")
                    if config.show_notifications:
                        notification_service.show_ocr_error("ocr")
                    return
                
                logger.info(f"Step 3/5: Text extracted successfully - {len(extracted_text)} characters")
                logger.debug(f"Extracted text preview: {extracted_text[:100]}...")
                
                # Step 4: Clipboard Copy
                clipboard_success = False
                if config.auto_copy_to_clipboard:
                    logger.info("Step 4/5: Copying text to clipboard...")
                    clipboard_success = clipboard_manager.copy_text(extracted_text)
                    
                    if clipboard_success:
                        logger.info("Step 4/5: Text copied to clipboard successfully")
                    else:
                        logger.error("Step 4/5: Failed to copy text to clipboard")
                        if config.show_notifications:
                            notification_service.show_ocr_error("clipboard")
                        return
                else:
                    logger.info("Step 4/5: Auto-copy to clipboard is disabled")
                
                # Step 5: Success Notification
                logger.info("Step 5/5: OCR workflow completed successfully")
                if config.show_notifications:
                    notification_service.show_ocr_success(len(extracted_text), clipboard_success)
                
                logger.info("=" * 50)
                logger.info("OCR WORKFLOW COMPLETE")
                logger.info(f"Text length: {len(extracted_text)} characters")
                logger.info(f"Copied to clipboard: {clipboard_success}")
                logger.info("=" * 50)
                
            except Exception as e:
                logger.error(f"OCR workflow failed: {e}", exc_info=True)
                if config.show_notifications:
                    notification_service.show_error("OCR workflow encountered an error")
        
        hotkey_listener.set_callback(on_hotkey_activated)
        
        # Start hotkey listener
        hotkey_listener.start()
        
        # Initialize and start tray service
        tray_service = TrayService(config)
        logger.info("Starting system tray service...")
        tray_service.run()
        
    except KeyboardInterrupt:
        logger = logging.getLogger(__name__)
        logger.info("Application interrupted by user")
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
