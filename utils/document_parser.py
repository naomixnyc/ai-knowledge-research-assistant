"""
Document Parser Utilities
Handles extraction of raw text from PDF, DOCX, and TXT files with robust encoding fallback.
"""

import io
import PyPDF2
import docx

def parse_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file using PyPDF2."""
    try:
        pdf_file = io.BytesIO(file_bytes)
        reader = PyPDF2.PdfReader(pdf_file)
        text_parts = []
        for i, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
        return "\n\n".join(text_parts).strip()
    except Exception as e:
        raise ValueError(f"Error parsing PDF file: {str(e)}")

def parse_docx(file_bytes: bytes) -> str:
    """Extract text from a Microsoft Word (.docx) file."""
    try:
        docx_file = io.BytesIO(file_bytes)
        doc = docx.Document(docx_file)
        text_parts = []
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
                
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                # Deduplicate identical cells in a row (merged cells)
                row_cells = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text and (not row_cells or row_cells[-1] != cell_text):
                        row_cells.append(cell_text)
                if row_cells:
                    text_parts.append(" | ".join(row_cells))
                    
        return "\n\n".join(text_parts).strip()
    except Exception as e:
        raise ValueError(f"Error parsing DOCX file: {str(e)}")

def parse_txt(file_bytes: bytes) -> str:
    """Decode plain text using common encodings."""
    encodings = ["utf-8", "latin-1", "utf-16", "cp1252"]
    for encoding in encodings:
        try:
            return file_bytes.decode(encoding).strip()
        except UnicodeDecodeError:
            continue
    raise ValueError("Could not decode text file. Please ensure it uses a supported encoding (UTF-8, UTF-16, Latin-1, or CP-1252).")

def parse_document(file_name: str, file_bytes: bytes) -> str:
    """
    Route a file to the appropriate parser based on its extension.
    
    Args:
        file_name: The name of the file (including extension)
        file_bytes: The raw byte content of the file
        
    Returns:
        The extracted raw text string.
    """
    if not file_name:
        raise ValueError("Filename is empty.")
        
    ext = file_name.split(".")[-1].lower()
    
    if ext == "pdf":
        return parse_pdf(file_bytes)
    elif ext == "docx":
        return parse_docx(file_bytes)
    elif ext in ("txt", "md"):
        return parse_txt(file_bytes)
    else:
        raise ValueError(f"Unsupported file format: .{ext}. Supported formats are PDF, DOCX, and TXT.")
