"""
PDF text extraction module.
Supports multiple PDF libraries for robust text extraction.
"""
import logging
from typing import List, Optional
from io import BytesIO
import re

logger = logging.getLogger(__name__)


class PDFParser:
    """Extracts text from PDF documents."""

    def __init__(self):
        """Initialize PDF parser with available libraries."""
        self.pdfplumber_available = False
        self.pypdf_available = False

        try:
            import pdfplumber
            self.pdfplumber_available = True
            self.pdfplumber = pdfplumber
        except ImportError:
            logger.warning("pdfplumber not available, will try PyPDF2")

        try:
            from PyPDF2 import PdfReader
            self.pypdf_available = True
            self.PdfReader = PdfReader
        except ImportError:
            logger.warning("PyPDF2 not available")

    def extract_text(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF bytes.

        Args:
            pdf_bytes: PDF file as bytes

        Returns:
            Extracted text from the PDF

        Raises:
            ValueError: If extraction fails with all available methods
        """
        errors = []

        # Try pdfplumber first (best for modern PDFs)
        if self.pdfplumber_available:
            try:
                return self._extract_with_pdfplumber(pdf_bytes)
            except Exception as e:
                errors.append(f"pdfplumber: {str(e)}")
                logger.debug(f"pdfplumber extraction failed: {e}")

        # Fallback to PyPDF2
        if self.pypdf_available:
            try:
                return self._extract_with_pypdf(pdf_bytes)
            except Exception as e:
                errors.append(f"PyPDF2: {str(e)}")
                logger.debug(f"PyPDF2 extraction failed: {e}")

        # If all methods failed
        raise ValueError(
            f"PDF text extraction failed with all available methods. Errors: {'; '.join(errors)}"
        )

    def _extract_with_pdfplumber(self, pdf_bytes: bytes) -> str:
        """Extract text using pdfplumber."""
        pdf_file = BytesIO(pdf_bytes)
        text = []

        with self.pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)

        return "\n".join(text)

    def _extract_with_pypdf(self, pdf_bytes: bytes) -> str:
        """Extract text using PyPDF2."""
        pdf_file = BytesIO(pdf_bytes)
        reader = self.PdfReader(pdf_file)
        text = []

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text)

        return "\n".join(text)

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted text by removing excessive whitespace and special characters.

        Args:
            text: Raw text from PDF

        Returns:
            Cleaned text
        """
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)

        # Remove control characters except newlines
        text = ''.join(char for char in text if ord(
            char) >= 32 or char == '\n')

        # Remove multiple newlines
        text = re.sub(r'\n+', '\n', text)

        return text.strip()


# Global parser instance
pdf_parser = PDFParser()
