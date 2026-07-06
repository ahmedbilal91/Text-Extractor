"""
Region selector module for QuickOCR.
Provides UI for selecting screen regions for OCR.
"""

import logging
import tkinter as tk
from typing import Optional, Tuple


class RegionSelector:
    """Screen region selector for OCR capture area."""
    
    def __init__(self):
        """Initialize region selector."""
        self.logger = logging.getLogger(__name__)
        self.root = None
        self.canvas = None
        self.start_x = None
        self.start_y = None
        self.current_rect = None
        self.selection_result = None
    
    def select_region(self) -> Optional[Tuple[int, int, int, int]]:
        """
        Open UI for user to select a screen region.
        
        Returns:
            Tuple of (x, y, width, height) for selected region, or None if cancelled
        """
        self.logger.info("Opening region selector")
        
        # Create fullscreen window
        self.root = tk.Tk()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-alpha', 0.3)  # Semi-transparent
        self.root.configure(bg='black')
        self.root.attributes('-topmost', True)
        
        # Get screen dimensions
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Create canvas for drawing
        self.canvas = tk.Canvas(
            self.root,
            width=screen_width,
            height=screen_height,
            bg='black',
            highlightthickness=0
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Bind mouse events
        self.canvas.bind('<ButtonPress-1>', self._on_mouse_down)
        self.canvas.bind('<B1-Motion>', self._on_mouse_drag)
        self.canvas.bind('<ButtonRelease-1>', self._on_mouse_up)
        self.canvas.bind('<Escape>', self._on_cancel)
        
        # Add instruction text
        self.canvas.create_text(
            screen_width // 2,
            30,
            text="Drag to select region | Press ESC to cancel",
            fill='white',
            font=('Arial', 14)
        )
        
        self.logger.info(f"Region selector opened (screen: {screen_width}x{screen_height})")
        
        # Run the window (blocks until selection or cancel)
        self.root.mainloop()
        
        # Clean up
        if self.root:
            self.root.destroy()
        
        self.logger.info(f"Region selector closed. Result: {self.selection_result}")
        return self.selection_result
    
    def _on_mouse_down(self, event):
        """Handle mouse button press - start selection."""
        self.start_x = event.x
        self.start_y = event.y
        self.logger.debug(f"Selection started at ({self.start_x}, {self.start_y})")
    
    def _on_mouse_drag(self, event):
        """Handle mouse drag - update selection rectangle."""
        if self.start_x is None or self.start_y is None:
            return
        
        # Delete previous rectangle
        if self.current_rect:
            self.canvas.delete(self.current_rect)
        
        # Calculate current rectangle dimensions
        current_x = event.x
        current_y = event.y
        
        # Draw new rectangle
        self.current_rect = self.canvas.create_rectangle(
            self.start_x,
            self.start_y,
            current_x,
            current_y,
            outline='red',
            width=2,
            fill='',
            tags='selection'
        )
        
        # Display dimensions
        width = abs(current_x - self.start_x)
        height = abs(current_y - self.start_y)
        
        # Update or create dimension text
        self.canvas.delete('dimensions')
        self.canvas.create_text(
            current_x + 10,
            current_y + 10,
            text=f"{width} x {height}",
            fill='yellow',
            font=('Arial', 12),
            tags='dimensions',
            anchor='nw'
        )
    
    def _on_mouse_up(self, event):
        """Handle mouse button release - finalize selection."""
        if self.start_x is None or self.start_y is None:
            return
        
        end_x = event.x
        end_y = event.y
        
        # Calculate selection coordinates
        x = min(self.start_x, end_x)
        y = min(self.start_y, end_y)
        width = abs(end_x - self.start_x)
        height = abs(end_y - self.start_y)
        
        # Minimum selection size check
        if width < 10 or height < 10:
            self.logger.info("Selection too small, ignoring")
            self.selection_result = None
        else:
            self.selection_result = (x, y, width, height)
            self.logger.info(f"Selection finalized: x={x}, y={y}, width={width}, height={height}")
        
        # Close the window
        self.root.quit()
    
    def _on_cancel(self, event):
        """Handle ESC key - cancel selection."""
        self.logger.info("Selection cancelled by user")
        self.selection_result = None
        self.root.quit()
