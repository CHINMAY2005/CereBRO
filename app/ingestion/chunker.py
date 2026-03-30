"""
Multi-document ingestion with deduplication tracking and smart chunking.
Supports PDF (PyMuPDF + pypdf fallback), TXT, MD, DOCX, CSV.
Uses recursive text splitting to respect sentence/paragraph boundaries.
"""
import os
import json
from pathlib import Path
from typing import List, Dict

from app.logger import get_logger

log = get_logger("ingestion")

_INGESTED_REGISTRY = "chroma_db/.ingested_files.json"


# ── Registry helpers ──────────────────────────────────────────────────────────
def _load_registry() -> set:
    if os.path.exists(_INGESTED_REGISTRY):
        with open(_INGESTED_REGISTRY, "r") as f:
            return set(json.load(f))
    return set()


def _save_registry(registry: set) -> None:
    os.makedirs(os.path.dirname(_INGESTED_REGISTRY), exist_ok=True)
    with open(_INGESTED_REGISTRY, "w") as f:
        json.dump(sorted(registry), f, indent=2)


# ── Single PDF loader ─────────────────────────────────────────────────────────
def load_pdf(file_path: str, source_name: str = None) -> List[Dict]:
    """
    Load and extract text from each page of a PDF.
    Tries PyMuPDF first (handles more formats), falls back to pypdf.

    Returns empty list if PDF is image-only / scanned (no embedded text).
    """
    if source_name is None:
        source_name = os.path.basename(file_path)

    documents = _load_with_pymupdf(file_path, source_name)
    if not documents:
        # Fallback to pypdf
        documents = _load_with_pypdf(file_path, source_name)

    log.info("Loaded %d text pages from '%s'", len(documents), source_name)
    return documents


def _load_with_pymupdf(file_path: str, source_name: str) -> List[Dict]:
    """Primary extractor using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF
        documents = []
        doc = fitz.open(file_path)
        for page_num in range(len(doc)):
            page = doc[page_num]
            text = page.get_text("text").strip()
            if text:
                documents.append({
                    "text":   text,
                    "page":   page_num + 1,
                    "source": source_name,
                })
        doc.close()
        return documents
    except Exception as e:
        log.warning("PyMuPDF extraction failed: %s", e)
        return []


def _load_with_pypdf(file_path: str, source_name: str) -> List[Dict]:
    """Fallback extractor using pypdf."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(file_path)
        documents = []
        for page_number, page in enumerate(reader.pages):
            text = page.extract_text()
            if text and text.strip():
                documents.append({
                    "text":   text,
                    "page":   page_number + 1,
                    "source": source_name,
                })
        return documents
    except Exception as e:
        log.warning("pypdf extraction failed: %s", e)
        return []


def is_scanned_pdf(file_path: str) -> bool:
    """Quick check: sample up to 10 pages to detect image-only PDFs."""
    try:
        import fitz
        doc = fitz.open(file_path)
        pages_to_check = min(10, len(doc))
        text_pages = 0
        for i in range(pages_to_check):
            if doc[i].get_text("text").strip():
                text_pages += 1
        doc.close()
        return text_pages == 0
    except Exception:
        return False


# ── Multi-format loaders ─────────────────────────────────────────────────────

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".docx", ".csv"}


def load_text_file(file_path: str, source_name: str = None) -> List[Dict]:
    """Load a plain .txt or .md file as a single-page document."""
    if source_name is None:
        source_name = os.path.basename(file_path)
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read().strip()
        if not text:
            return []
        return [{"text": text, "page": 1, "source": source_name}]
    except Exception as e:
        log.warning("Failed to read text file '%s': %s", file_path, e)
        return []


def load_docx(file_path: str, source_name: str = None) -> List[Dict]:
    """Load a .docx file. Requires python-docx."""
    if source_name is None:
        source_name = os.path.basename(file_path)
    try:
        from docx import Document as DocxDocument
        doc = DocxDocument(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        if not paragraphs:
            return []
        text = "\n\n".join(paragraphs)
        return [{"text": text, "page": 1, "source": source_name}]
    except ImportError:
        log.error("python-docx not installed. Run: pip install python-docx")
        return []
    except Exception as e:
        log.warning("Failed to read DOCX '%s': %s", file_path, e)
        return []


def load_csv_file(file_path: str, source_name: str = None) -> List[Dict]:
    """Load a .csv file — each row becomes a line of text."""
    if source_name is None:
        source_name = os.path.basename(file_path)
    try:
        import csv
        rows = []
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            reader = csv.reader(f)
            for row in reader:
                rows.append(" | ".join(cell.strip() for cell in row if cell.strip()))
        text = "\n".join(rows)
        if not text.strip():
            return []
        return [{"text": text, "page": 1, "source": source_name}]
    except Exception as e:
        log.warning("Failed to read CSV '%s': %s", file_path, e)
        return []


def load_document(file_path: str, source_name: str = None) -> List[Dict]:
    """Dispatch to the correct loader based on file extension."""
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return load_pdf(file_path, source_name)
    elif ext in (".txt", ".md"):
        return load_text_file(file_path, source_name)
    elif ext == ".docx":
        return load_docx(file_path, source_name)
    elif ext == ".csv":
        return load_csv_file(file_path, source_name)
    else:
        log.warning("Unsupported file type: %s", ext)
        return []


# ── Folder loader ─────────────────────────────────────────────────────────────
def load_folder(folder_path: str, recursive: bool = True) -> List[Dict]:
    folder = Path(folder_path)
    registry = _load_registry()
    all_docs = []

    for ext in SUPPORTED_EXTENSIONS:
        pattern = f"**/*{ext}" if recursive else f"*{ext}"
        for file_path in folder.glob(pattern):
            key = file_path.name
            if key in registry:
                log.info("Skipping already-ingested: %s", file_path.name)
                continue
            docs = load_document(str(file_path.resolve()), source_name=file_path.name)
            all_docs.extend(docs)
            registry.add(key)

    _save_registry(registry)
    return all_docs


# ── Smart Recursive Chunker ──────────────────────────────────────────────────

import re as _re

# Default separators ordered from most to least granular split point.
_DEFAULT_SEPARATORS = ["\n\n", "\n", ". ", " ", ""]


def _recursive_split(
    text: str,
    separators: List[str],
    chunk_size: int,
    overlap: int,
) -> List[str]:
    """
    Recursively split *text* into chunks of at most *chunk_size* characters.

    Strategy: try the first (coarsest) separator.  If a resulting piece is
    still too large, recurse with the next (finer) separator.  The final
    fallback ("") splits character-by-character.
    """
    if not text or chunk_size <= 0:
        return []

    # Base case: text already fits
    if len(text) <= chunk_size:
        return [text] if text.strip() else []

    sep = separators[0] if separators else ""
    remaining_seps = separators[1:] if len(separators) > 1 else [""]

    # Split by the current separator
    if sep == "":
        # Character-level: hard split with overlap
        chunks: List[str] = []
        start = 0
        while start < len(text):
            end = min(start + chunk_size, len(text))
            chunks.append(text[start:end])
            start += chunk_size - overlap
        return chunks

    pieces = text.split(sep)

    # Re-merge small pieces into chunks that fit within chunk_size
    merged_chunks: List[str] = []
    current = ""

    for piece in pieces:
        candidate = (current + sep + piece) if current else piece
        if len(candidate) <= chunk_size:
            current = candidate
        else:
            # Flush what we have
            if current.strip():
                merged_chunks.append(current)
            # If this single piece is too big, recurse with finer separator
            if len(piece) > chunk_size:
                sub_chunks = _recursive_split(piece, remaining_seps, chunk_size, overlap)
                merged_chunks.extend(sub_chunks)
                current = ""
            else:
                current = piece

    if current.strip():
        merged_chunks.append(current)

    # Add overlap: prepend the tail of the previous chunk to the current one
    if overlap > 0 and len(merged_chunks) > 1:
        overlapped: List[str] = [merged_chunks[0]]
        for i in range(1, len(merged_chunks)):
            prev = merged_chunks[i - 1]
            tail = prev[-overlap:] if len(prev) >= overlap else prev
            combined = tail + sep + merged_chunks[i]
            # If overlap makes chunk too big, skip it
            if len(combined) <= chunk_size + overlap:
                overlapped.append(combined)
            else:
                overlapped.append(merged_chunks[i])
        return overlapped

    return merged_chunks


def chunk_text(
    text: str,
    chunk_size: int = 500,
    overlap: int = 100,
    separators: List[str] | None = None,
) -> List[str]:
    """
    Smart recursive text splitter.

    Tries to split on paragraph breaks (``\\n\\n``), then newlines, sentences,
    words, and finally characters — so chunks never break mid-sentence unless
    the sentence itself exceeds *chunk_size*.
    """
    seps = separators if separators is not None else _DEFAULT_SEPARATORS
    return _recursive_split(text, seps, chunk_size, overlap)


def _extract_section_header(text: str) -> str:
    """
    Try to extract the leading section header from a chunk.

    Looks for markdown-style headers (``# …``, ``## …``) or ALL-CAPS lines
    that appear at the very beginning of the text.
    """
    first_line = text.strip().split("\n")[0].strip()

    # Markdown header
    if first_line.startswith("#"):
        return first_line.lstrip("#").strip()

    # ALL-CAPS header (at least 3 alpha chars, ≤120 chars)
    if (
        len(first_line) <= 120
        and first_line == first_line.upper()
        and sum(c.isalpha() for c in first_line) >= 3
    ):
        return first_line.title()

    return ""


def chunk_documents(documents: List[Dict]) -> List[Dict]:
    """
    Chunk every document page and enrich each chunk with metadata.

    Each output dict has keys: text, page, source, section_header.
    """
    all_chunks = []
    for doc in documents:
        for chunk in chunk_text(doc["text"]):
            header = _extract_section_header(chunk)
            all_chunks.append({
                "text":           chunk,
                "page":           doc["page"],
                "source":         doc["source"],
                "section_header": header,
            })
    return all_chunks


# ── Convenience: ingest a single file ────────────────────────────────────────
def ingest(path: str, original_filename: str = None) -> int:
    """
    Ingest a single file (PDF, TXT, MD, DOCX, CSV) or folder.
    Returns chunk count, or -1 if the PDF is image-only (scanned, needs OCR).
    """
    from app.rag import vector_store

    if os.path.isdir(path):
        docs = load_folder(path)
    else:
        registry = _load_registry()
        key = original_filename if original_filename else os.path.basename(path)
        if key in registry:
            log.info("Already ingested: %s — skipping.", key)
            return 0

        ext = Path(path).suffix.lower()

        # Quick scan detection only for PDFs
        if ext == ".pdf" and is_scanned_pdf(path):
            log.warning("'%s' appears to be a scanned/image-only PDF — no text extractable.", key)
            return -1   # sentinel: signals scanned PDF to caller

        # Check supported extensions
        if ext not in SUPPORTED_EXTENSIONS:
            log.warning("Unsupported file type '%s' for: %s", ext, key)
            return 0

        docs = load_document(path, source_name=key)
        registry.add(key)
        _save_registry(registry)

    if not docs:
        return 0

    chunks = chunk_documents(docs)
    vector_store.add(chunks)
    log.info("Ingested %d chunks from '%s'", len(chunks), original_filename or path)
    return len(chunks)
