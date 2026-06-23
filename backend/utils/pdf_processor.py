import logging
import os
from typing import List, Dict, Tuple
import fitz  # PyMuPDF
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config import Settings
import pytesseract
from PIL import Image
import io

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Extracts text from PDFs. Handles both regular and scanned PDFs."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def process_pdf(self, file_path: str) -> List[Dict[str, any]]:
        """Extract text from PDF and split into chunks with page/source info."""
        try:
            logger.info(f"Processing PDF: {file_path}")
            
            # PyMuPDF is fast for digital PDFs
            chunks = self._extract_text_pymupdf(file_path)
            
            # Fallback to OCR if we got nothing (scanned PDFs have no text layer)
            # HACK: checking if all chunks are empty is a bit fragile but works for now
            if not chunks or all(not chunk.get('content', '').strip() for chunk in chunks):
                logger.warning(f"No text found, trying OCR on: {file_path}")
                chunks = self._extract_text_with_ocr(file_path)
            
            logger.info(f"Successfully extracted {len(chunks)} chunks from {file_path}")
            return chunks
        
        except Exception as e:
            logger.error(f"Error processing PDF {file_path}: {str(e)}")
            return []
    
    def _extract_text_pymupdf(self, file_path: str) -> List[Dict[str, any]]:
        """Extract text from digital PDFs (fast, reliable)."""
        chunks = []
        document_name = os.path.basename(file_path)
        
        try:
            pdf_document = fitz.open(file_path)
            
            # Go through each page
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                text = page.get_text()
                
                if text.strip():
                    # Split page into chunks (with overlap for context)
                    page_chunks = self.text_splitter.split_text(text)
                    
                    for chunk_idx, chunk_text in enumerate(page_chunks):
                        chunks.append({
                            'content': chunk_text,
                            'metadata': {
                                'document_name': document_name,
                                'page_number': page_num + 1,  # 1-indexed for users
                                'chunk_index': chunk_idx,
                                'source_text': chunk_text[:200]  # Preview
                            }
                        })
            
            pdf_document.close()
        except Exception as e:
            logger.error(f"PyMuPDF extraction failed: {str(e)}")
        
        return chunks
    
    def _extract_text_with_ocr(self, file_path: str) -> List[Dict[str, any]]:
        """Extract text from scanned PDFs using OCR (slower but works for images)."""
        chunks = []
        document_name = os.path.basename(file_path)
        
        try:
            pdf_document = fitz.open(file_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Render page to image (2x zoom = better OCR accuracy)
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img_data = pix.tobytes("ppm")
                img = Image.open(io.BytesIO(img_data))
                
                # Run Tesseract OCR
                text = pytesseract.image_to_string(img)
                
                if text.strip():
                    # Split into chunks
                    page_chunks = self.text_splitter.split_text(text)
                    
                    for chunk_idx, chunk_text in enumerate(page_chunks):
                        chunks.append({
                            'content': chunk_text,
                            'metadata': {
                                'document_name': document_name,
                                'page_number': page_num + 1,
                                'chunk_index': chunk_idx,
                                'source_text': chunk_text[:200]
                            }
                        })
            
            pdf_document.close()
        except Exception as e:
            logger.error(f"Error extracting text with OCR: {str(e)}")
        
        return chunks
    
    def extract_page_text(self, file_path: str, page_num: int) -> str:
        """Extract text from a specific page"""
        try:
            pdf_document = fitz.open(file_path)
            if page_num < 1 or page_num > len(pdf_document):
                return ""
            
            page = pdf_document[page_num - 1]
            text = page.get_text()
            pdf_document.close()
            return text
        except Exception as e:
            logger.error(f"Error extracting page text: {str(e)}")
            return ""
