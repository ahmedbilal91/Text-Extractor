# QuickOCR

A Python Windows desktop utility for quick text extraction from screen regions using OCR.

## Features

- Global hotkey support for triggering OCR capture
- Screen region selection with transparent overlay
- Text extraction using Tesseract OCR
- Automatic clipboard copying
- Desktop notifications
- System tray integration
- Configurable settings
- Comprehensive logging

## Requirements

- Python 3.12
- Windows OS
- Tesseract OCR (for text extraction)

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install Tesseract OCR (required for text extraction):
   - Download from: https://github.com/UB-Mannheim/tesseract/wiki
   - Add Tesseract to your system PATH

## Usage

Run the application:
```bash
python main.py
```

The application will start in the background with a system tray icon.

### OCR Workflow

1. Press `CTRL+SHIFT+T` to activate OCR
2. A transparent overlay appears on your screen
3. Click and drag to select the region containing text
4. Release mouse to capture the region
5. Text is extracted using OCR
6. Text is automatically copied to clipboard
7. Success notification appears

### Tray Menu

Right-click the system tray icon to:
- View current configuration
- Exit the application

## Configuration

Configuration is stored in `~/.quickocr/config.json`. Default settings:
- Hotkey: `ctrl+shift+t`
- OCR Language: `eng` (English)
- Auto-copy to clipboard: `True`
- Show notifications: `True`
- Auto-start: `False`
- Log level: `INFO`

### Configuration Options

Edit `~/.quickocr/config.json` to customize:
- `hotkey`: Global hotkey combination (e.g., "ctrl+shift+t")
- `ocr_language`: OCR language code (e.g., "eng", "spa", "fra")
- `auto_copy_to_clipboard`: Automatically copy extracted text to clipboard
- `show_notifications`: Show desktop notifications
- `auto_start`: Start QuickOCR automatically with Windows
- `log_level`: Logging verbosity (DEBUG, INFO, WARNING, ERROR, CRITICAL)

### Auto-Startup

QuickOCR can be configured to start automatically when Windows starts:

**Method 1: Using Tray Menu**
1. Right-click the QuickOCR system tray icon
2. Select "Enable Auto-Startup"
3. QuickOCR will now start automatically with Windows

**Method 2: Using Configuration File**
1. Edit `~/.quickocr/config.json`
2. Set `"auto_start": true`
3. Restart QuickOCR

**Method 3: Manual Registry Entry**
The application can also be added to Windows startup registry manually.

## Project Structure

```
text extractor/
├── main.py                  # Application entry point and workflow orchestration
├── config.py                # Configuration management
├── hotkey_listener.py       # Global hotkey monitoring (pynput)
├── region_selector.py       # Screen region selection UI (Tkinter)
├── capture_engine.py        # Screen capture functionality (mss)
├── ocr_engine.py            # OCR text extraction (pytesseract)
├── clipboard_manager.py     # Clipboard operations (pyperclip)
├── notification_service.py  # Desktop notifications
├── tray_service.py          # System tray service (pystray)
├── assets/                  # Application assets
├── tests/                   # Unit tests
└── requirements.txt         # Python dependencies
```

## Architecture

The application follows a modular architecture with clear separation of concerns:

1. **Main Application** (`main.py`): Orchestrates the complete OCR workflow
2. **Configuration** (`config.py`): Manages application settings
3. **Hotkey Listener** (`hotkey_listener.py`): Monitors global keyboard shortcuts
4. **Region Selector** (`region_selector.py`): Provides UI for screen region selection
5. **Capture Engine** (`capture_engine.py`): Captures screen regions using mss
6. **OCR Engine** (`ocr_engine.py`): Extracts text using Tesseract OCR
7. **Clipboard Manager** (`clipboard_manager.py`): Handles clipboard operations
8. **Notification Service** (`notification_service.py`): Shows desktop notifications
9. **Tray Service** (`tray_service.py`): Manages system tray icon and menu

## Development Status

**Project Complete** - All phases implemented:

- ✅ Phase 1: Project foundation (structure, config, logging, tray)
- ✅ Phase 2: Global hotkey detection (pynput)
- ✅ Phase 3: Region selection overlay (Tkinter)
- ✅ Phase 4: Screen capture engine (mss)
- ✅ Phase 5: OCR integration (pytesseract)
- ✅ Phase 6: Clipboard management (pyperclip)
- ✅ Phase 7: Complete workflow integration with notifications

## Troubleshooting

### Tesseract not found
If you see "Tesseract OCR not available" in the logs:
1. Download Tesseract from https://github.com/UB-Mannheim/tesseract/wiki
2. Install Tesseract
3. Add Tesseract to your system PATH
4. Restart the application

### Hotkey not working
- Ensure no other application is using the same hotkey
- Check the hotkey configuration in `~/.quickocr/config.json`
- Try restarting the application

### Region selector not appearing
- Ensure Tkinter is properly installed (included with Python)
- Check logs for errors in `~/.quickocr/logs/quickocr.log`

## Logs

Application logs are stored in `~/.quickocr/logs/quickocr.log`. Use these logs for debugging issues.

## Deployment

For easy deployment to end users, you can package QuickOCR as a standalone Windows executable:

### Creating an Executable with PyInstaller

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```

2. Create the executable:
   ```bash
   pyinstaller --onefile --windowed --name QuickOCR --icon=assets/icon.ico main.py
   ```

3. The executable will be created in the `dist/` folder

### Deployment Options

**Option 1: Standalone Executable**
- Single .exe file that users can run
- No Python installation required
- Includes all dependencies

**Option 2: Installer Package**
- Create an MSI installer using tools like Inno Setup
- Provides professional installation experience
- Can add shortcuts and registry entries automatically

**Option 3: Portable Version**
- Package the application files in a ZIP archive
- Users extract and run `main.py`
- Requires Python and dependencies to be installed

### Recommended Deployment for End Users

For the best user experience:
1. Create a standalone executable using PyInstaller
2. Include Tesseract OCR in the package or provide installation instructions
3. Create a simple installer that:
   - Installs the executable
   - Installs Tesseract OCR
   - Adds desktop shortcut
   - Offers to enable auto-startup during installation
   - Creates uninstaller

### User Installation Instructions

For end users, provide these simple steps:

1. Download QuickOCR installer
2. Run installer
3. Follow installation wizard
4. QuickOCR will start automatically
5. Press `CTRL+SHIFT+T` to extract text from any screen region
