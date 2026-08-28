"""
Document service — extracts plain text from PDF and DOCX files.
Uses PyMuPDF for PDF and python-docx for DOCX.
"""
import logging
from pathlib import Path

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract plain text from a PDF file using PyMuPDF.
    Returns empty string if file has no extractable text (scanned PDF).
    """
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(file_path)
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text("text"))
        doc.close()
        return "\n".join(pages_text).strip()
    except ImportError:
        raise AppException(
            status_code=500,
            message="PDF extraction library (PyMuPDF) is not installed.",
        )
    except Exception as e:
        logger.error(f"PDF extraction failed for {file_path}: {e}")
        raise AppException(
            status_code=500,
            message="Failed to extract text from PDF. The file may be corrupted or scanned.",
        )


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract plain text from a DOCX file using python-docx.
    Includes text from paragraphs and tables.
    """
    try:
        from docx import Document

        doc = Document(file_path)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]

        # Also extract table content
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())

        return "\n".join(paragraphs).strip()
    except ImportError:
        raise AppException(
            status_code=500,
            message="DOCX extraction library (python-docx) is not installed.",
        )
    except Exception as e:
        logger.error(f"DOCX extraction failed for {file_path}: {e}")
        raise AppException(
            status_code=500,
            message="Failed to extract text from DOCX. The file may be corrupted.",
        )


def extract_text(file_path: str, file_type: str) -> str:
    """
    Extract text from a file based on its type.
    file_type: 'pdf' or 'docx'
    """
    from app.utils.text_utils import clean_text

    file_type = file_type.lower()
    if file_type == "pdf":
        raw_text = extract_text_from_pdf(file_path)
    elif file_type in ("docx", "doc"):
        raw_text = extract_text_from_docx(file_path)
    else:
        raise AppException(status_code=415, message=f"Unsupported file type: {file_type}")

    cleaned = clean_text(raw_text)
    if not cleaned:
        raise AppException(
            status_code=422,
            message="No text could be extracted from the document. "
                    "If this is a scanned PDF, please upload a text-based PDF or DOCX instead.",
        )

    return cleaned
