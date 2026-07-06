"""
OCR engine module for QuickOCR.
Handles text extraction from images using Tesseract OCR.
"""

import logging
import re
from typing import Optional, Tuple, Dict, Any
import pytesseract
from PIL import Image


class OCREngine:
    """OCR engine for text extraction from images."""
    
    def __init__(self, language: str = "eng", tesseract_path: Optional[str] = None):
        """
        Initialize OCR engine.
        
        Args:
            language: OCR language code (e.g., "eng" for English)
            tesseract_path: Optional path to tesseract executable
        """
        self.language = language
        self.logger = logging.getLogger(__name__)
        
        # Configure Tesseract path if provided
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
            self.logger.info(f"Tesseract path configured: {tesseract_path}")
        
        # Verify Tesseract is available
        try:
            pytesseract.get_tesseract_version()
            self.logger.info(f"Tesseract OCR initialized with language: {language}")
        except Exception as e:
            self.logger.warning(f"Tesseract not found or not configured: {e}")
            self.logger.warning("OCR functionality may not work without Tesseract")
    
    def extract_text(self, image: Image.Image) -> str:
        """
        Extract text from an image.
        
        Args:
            image: PIL Image object to process
            
        Returns:
            Extracted text as cleaned string
        """
        try:
            self.logger.info(f"Extracting text with language: {self.language}")
            
            # Validate image
            if image is None:
                self.logger.error("Received None image")
                return ""
            
            # Preprocess image for better OCR
            processed_image = self._preprocess_image(image)
            
            # Extract text using Tesseract
            text = pytesseract.image_to_string(
                processed_image,
                lang=self.language,
                config='--psm 6'  # Assume a single uniform block of text
            )
            
            # Clean the extracted text
            cleaned_text = self._clean_text(text)
            
            self.logger.info(f"Text extracted successfully. Length: {len(cleaned_text)} characters")
            return cleaned_text
            
        except pytesseract.TesseractNotFoundError:
            self.logger.error("Tesseract OCR not found. Please install Tesseract and configure the path.")
            return ""
        except Exception as e:
            self.logger.error(f"Error extracting text: {e}", exc_info=True)
            return ""
    
    def extract_text_with_confidence(self, image: Image.Image) -> Tuple[str, Dict[str, Any]]:
        """
        Extract text from an image with confidence scores.
        
        Args:
            image: PIL Image object to process
            
        Returns:
            Tuple of (extracted_text, confidence_data)
        """
        try:
            self.logger.info(f"Extracting text with confidence for language: {self.language}")
            
            # Validate image
            if image is None:
                self.logger.error("Received None image")
                return "", {}
            
            # Preprocess image
            processed_image = self._preprocess_image(image)
            
            # Extract text with confidence data
            data = pytesseract.image_to_data(
                processed_image,
                lang=self.language,
                config='--psm 6',
                output_type=pytesseract.Output.DICT
            )
            
            # Extract text from data
            text_lines = []
            confidences = []
            
            for i in range(len(data['text'])):
                if data['text'][i].strip():
                    text_lines.append(data['text'][i])
                    conf = data['conf'][i]
                    confidences.append(conf if conf != -1 else 0)
            
            text = '\n'.join(text_lines)
            cleaned_text = self._clean_text(text)
            
            # Calculate average confidence
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            confidence_data = {
                'average_confidence': avg_confidence,
                'confidences': confidences,
                'word_count': len(text_lines),
                'raw_data': data
            }
            
            self.logger.info(f"Text extracted with confidence: {avg_confidence:.2f}%")
            return cleaned_text, confidence_data
            
        except pytesseract.TesseractNotFoundError:
            self.logger.error("Tesseract OCR not found. Please install Tesseract and configure the path.")
            return "", {}
        except Exception as e:
            self.logger.error(f"Error extracting text with confidence: {e}", exc_info=True)
            return "", {}
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR results.
        
        Args:
            image: PIL Image object to preprocess
            
        Returns:
            Preprocessed PIL Image
        """
        try:
            # Convert to grayscale if not already
            if image.mode != 'L':
                image = image.convert('L')
            
            # Resize if too small (Tesseract works better with larger images)
            if image.width < 100 or image.height < 100:
                scale = max(100 / image.width, 100 / image.height)
                new_width = int(image.width * scale)
                new_height = int(image.height * scale)
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            return image
            
        except Exception as e:
            self.logger.warning(f"Error preprocessing image: {e}")
            return image
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text by removing extra whitespace and special characters.
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text string
        """
        if not text:
            return ""
        
        # Remove leading/trailing whitespace
        text = text.strip()
        
        # Replace multiple whitespace characters with single space
        text = re.sub(r'\s+', ' ', text)
        
        # Remove common OCR artifacts
        text = re.sub(r'\|', 'I', text)  # Vertical bars often misread as I
        text = re.sub(r'[^\x00-\x7F]+', '', text)  # Remove non-ASCII characters
        
        return text.strip()
    
    def set_language(self, language: str) -> None:
        """
        Change the OCR language.
        
        Args:
            language: New language code
        """
        self.language = language
        self.logger.info(f"OCR language changed to: {language}")
    
    def is_available(self) -> bool:
        """
        Check if Tesseract OCR is available.
        
        Returns:
            True if Tesseract is available, False otherwise
        """
        try:
            pytesseract.get_tesseract_version()
            return True
        except Exception:
            return False
