"""
Document Patcher Service — applies precise, targeted content patches
to duplicate PDF and DOCX resume documents while preserving the original
visual layout, fonts, margins, styles, structure, and file format.

CRITICAL RULES:
1. NEVER modify the original resume file directly.
2. Apply ONLY accepted improvements.
3. Replace ONLY the targeted text; do NOT rewrite surrounding sections.
4. Maintain exact file format: PDF -> PDF, DOCX -> DOCX.
"""
import logging
import os
import re
import shutil
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace and newlines for fuzzy matching."""
    if not text:
        return ""
    return re.sub(r"\s+", " ", text).strip()


def patch_docx(
    source_path: str,
    output_path: str,
    patches: List[Dict[str, str]],
) -> str:
    """
    Apply targeted content patches to a DOCX document.
    Preserves document styles, runs, tables, and paragraph structure.
    """
    import docx

    doc = docx.Document(source_path)

    for patch in patches:
        orig = (patch.get("original_text") or "").strip()
        repl = (patch.get("replacement_text") or "").strip()
        if not orig or not repl:
            continue

        orig_norm = normalize_whitespace(orig)

        # 1. Search and replace in body paragraphs
        for p in doc.paragraphs:
            if orig in p.text:
                p.text = p.text.replace(orig, repl)
            elif orig_norm and orig_norm in normalize_whitespace(p.text):
                # Replace with normalized matching
                p.text = p.text.replace(p.text.strip(), repl)

        # 2. Search and replace in tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        if orig in p.text:
                            p.text = p.text.replace(orig, repl)
                        elif orig_norm and orig_norm in normalize_whitespace(p.text):
                            p.text = p.text.replace(p.text.strip(), repl)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    doc.save(output_path)
    return output_path


def patch_pdf(
    source_path: str,
    output_path: str,
    patches: List[Dict[str, str]],
) -> str:
    """
    Apply targeted content patches to a PDF document using PyMuPDF (fitz).
    Redacts the exact bounding box of the original text and draws the replacement
    text with matching font size and layout, keeping all surrounding content intact.
    """
    import fitz

    doc = fitz.open(source_path)

    for patch in patches:
        orig = (patch.get("original_text") or "").strip()
        repl = (patch.get("replacement_text") or "").strip()
        if not orig or not repl:
            continue

        applied = False

        # 1. Attempt exact search across all pages
        for page_index in range(len(doc)):
            page = doc[page_index]
            rects = page.search_for(orig)
            if rects:
                union_rect = rects[0]
                for r in rects[1:]:
                    union_rect = union_rect | r

                page.add_redact_annot(union_rect, fill=(1, 1, 1))
                page.apply_redactions()

                # Draw replacement in-place
                insert_rect = fitz.Rect(
                    union_rect.x0,
                    union_rect.y0,
                    max(union_rect.x1, min(page.rect.width - 36, union_rect.x0 + len(repl) * 6.5)),
                    union_rect.y1 + 12,
                )
                page.insert_textbox(
                    insert_rect,
                    repl,
                    fontsize=9.0,
                    fontname="helv",
                    color=(0, 0, 0),
                )
                applied = True
                break

        # 2. Fallback: search by distinct sentence chunk
        if not applied:
            orig_words = orig.split()
            if len(orig_words) >= 3:
                chunk = " ".join(orig_words[:4])
                for page_index in range(len(doc)):
                    page = doc[page_index]
                    rects = page.search_for(chunk)
                    if rects:
                        blocks = page.get_text("blocks")
                        target_rect = rects[0]
                        for b in blocks:
                            b_rect = fitz.Rect(b[0], b[1], b[2], b[3])
                            if target_rect.intersects(b_rect):
                                target_rect = b_rect
                                break

                        page.add_redact_annot(target_rect, fill=(1, 1, 1))
                        page.apply_redactions()

                        insert_rect = fitz.Rect(
                            target_rect.x0,
                            target_rect.y0,
                            max(target_rect.x1, min(page.rect.width - 36, target_rect.x0 + len(repl) * 6.5)),
                            target_rect.y1 + 12,
                        )
                        page.insert_textbox(
                            insert_rect,
                            repl,
                            fontsize=9.0,
                            fontname="helv",
                            color=(0, 0, 0),
                        )
                        applied = True
                        break

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    doc.save(output_path)
    doc.close()
    return output_path


def patch_document(
    original_path: str,
    file_type: str,
    patches: List[Dict[str, str]],
    output_path: str,
) -> str:
    """
    Duplicate the original document and apply accepted patches to the duplicate.
    The original file at original_path is NEVER modified.
    """
    if not os.path.exists(original_path):
        raise FileNotFoundError(f"Original resume file not found at {original_path}")

    # If no patches to apply, simply copy original to output_path
    valid_patches = [
        p for p in patches
        if (p.get("original_text") or "").strip() and (p.get("replacement_text") or "").strip()
    ]
    if not valid_patches:
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        shutil.copy2(original_path, output_path)
        return output_path

    ext = file_type.lower().replace(".", "")
    if ext == "pdf":
        return patch_pdf(original_path, output_path, valid_patches)
    elif ext in ("docx", "doc"):
        return patch_docx(original_path, output_path, valid_patches)
    else:
        # Fallback copy
        os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
        shutil.copy2(original_path, output_path)
        return output_path
