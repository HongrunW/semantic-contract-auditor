import os
import logging
from pypdf import PdfReader

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("PDFParser")

def extract_text_from_pdf(file_path: str) -> str:
    """Extracts and concatenates text from all pages of a PDF file.
    
    Args:
        file_path: Absolute path to the PDF document.
        
    Returns:
        str: Extracted full text.
        
    Raises:
        FileNotFoundError: If the file is not found at the given path.
        ValueError: If the PDF is empty or corrupt.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found at path: {file_path}")
        
    logger.info(f"Attempting to parse PDF: {file_path}")
    
    try:
        reader = PdfReader(file_path)
        num_pages = len(reader.pages)
        logger.info(f"Successfully opened PDF. Total pages: {num_pages}")
        
        if num_pages == 0:
            raise ValueError(f"The PDF file at '{file_path}' contains no pages.")
            
        text_pages = []
        for i, page in enumerate(reader.pages):
            extracted = page.extract_text()
            if extracted:
                text_pages.append(extracted)
                logger.debug(f"Extracted text from page {i + 1}/{num_pages}")
            else:
                logger.warning(f"No text extracted from page {i + 1}/{num_pages} (page might be blank or image-only)")
                
        full_text = "\n--- PAGE BREAK ---\n".join(text_pages)
        
        if not full_text.strip():
            raise ValueError(f"No readable text could be extracted from '{file_path}'. The PDF may be image-only or scanned.")
            
        logger.info(f"Successfully extracted {len(full_text)} characters of text from: {file_path}")
        return full_text
        
    except Exception as e:
        logger.error(f"Failed to parse PDF '{file_path}': {e}")
        raise
