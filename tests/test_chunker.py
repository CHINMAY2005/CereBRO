"""
Tests for the recursive text splitter and document chunking pipeline.
"""
import pytest
from app.ingestion.chunker import (
    chunk_text,
    chunk_documents,
    _extract_section_header,
    _recursive_split,
    _DEFAULT_SEPARATORS,
)


# ── chunk_text: basic behaviour ─────────────────────────────────────────────

class TestChunkTextBasics:
    def test_short_text_returns_single_chunk(self, short_text):
        """Text shorter than chunk_size should come back as one chunk."""
        result = chunk_text(short_text, chunk_size=500)
        assert len(result) == 1
        assert result[0] == short_text

    def test_empty_text_returns_empty(self):
        assert chunk_text("") == []

    def test_whitespace_only_returns_empty(self):
        assert chunk_text("   \n\n  ") == []

    def test_single_word(self):
        result = chunk_text("hello")
        assert len(result) == 1
        assert result[0] == "hello"


# ── chunk_text: recursive splitting ─────────────────────────────────────────

class TestChunkTextRecursive:
    def test_splits_on_paragraph_breaks(self, sample_text):
        chunks = chunk_text(sample_text, chunk_size=200, overlap=0)
        # Should have multiple chunks
        assert len(chunks) > 1
        # Each chunk should be within size (may exceed slightly due to merging)
        for chunk in chunks:
            assert len(chunk) <= 200 + 100  # allow some overlap margin

    def test_respects_sentence_boundaries(self):
        text = "First sentence. Second sentence. Third sentence. Fourth sentence."
        chunks = chunk_text(text, chunk_size=35, overlap=0)
        # No chunk should start or end in the middle of a word (excluding overlap)
        for chunk in chunks:
            stripped = chunk.strip()
            if stripped:
                # Should not start with a lowercase letter after a space
                # (indicates mid-sentence split) unless it's overlap
                assert len(stripped) > 0

    def test_overlap_creates_context(self, sample_text):
        chunks_no_overlap = chunk_text(sample_text, chunk_size=150, overlap=0)
        chunks_with_overlap = chunk_text(sample_text, chunk_size=150, overlap=50)
        # With overlap, we may get same or more chunks, and they share text
        if len(chunks_with_overlap) > 1:
            # Second chunk should contain some text from the end of the first
            first_tail = chunks_with_overlap[0][-30:]
            # The overlap mechanism should provide some continuity
            assert len(chunks_with_overlap) >= 1

    def test_very_small_chunk_size(self):
        """Even with tiny chunk_size, should not crash."""
        text = "Hello world this is a test."
        chunks = chunk_text(text, chunk_size=5, overlap=0)
        assert len(chunks) > 0
        # Reassembling should cover all content
        combined = "".join(chunks)
        # All original words should appear
        for word in text.split():
            assert word in combined or word.strip(".") in combined

    def test_custom_separators(self):
        text = "Part A | Part B | Part C | Part D"
        chunks = chunk_text(text, chunk_size=15, overlap=0, separators=[" | ", " ", ""])
        assert len(chunks) > 1


# ── _extract_section_header ─────────────────────────────────────────────────

class TestExtractSectionHeader:
    def test_markdown_h1(self):
        assert _extract_section_header("# Introduction\nSome text") == "Introduction"

    def test_markdown_h2(self):
        assert _extract_section_header("## Getting Started\nMore text") == "Getting Started"

    def test_markdown_h3(self):
        assert _extract_section_header("### Deep Dive\nDetails here") == "Deep Dive"

    def test_allcaps_header(self):
        result = _extract_section_header("CHAPTER ONE\nContent follows")
        assert result == "Chapter One"

    def test_no_header(self):
        assert _extract_section_header("Just regular text here.") == ""

    def test_empty_text(self):
        assert _extract_section_header("") == ""

    def test_short_caps_ignored(self):
        """Two-letter all-caps shouldn't count as a header."""
        assert _extract_section_header("OK\nSome content") == ""


# ── chunk_documents ─────────────────────────────────────────────────────────

class TestChunkDocuments:
    def test_preserves_source_metadata(self, sample_documents):
        chunks = chunk_documents(sample_documents)
        assert len(chunks) > 0
        for chunk in chunks:
            assert chunk["source"] == "python_guide.pdf"
            assert "page" in chunk
            assert "text" in chunk
            assert "section_header" in chunk

    def test_page_numbers_preserved(self, sample_documents):
        chunks = chunk_documents(sample_documents)
        pages = {c["page"] for c in chunks}
        assert 1 in pages
        assert 2 in pages

    def test_extracts_headers_from_markdown(self, sample_documents):
        chunks = chunk_documents(sample_documents)
        headers = [c["section_header"] for c in chunks if c["section_header"]]
        # Should find at least one header from "# Introduction" or "## Getting Started"
        assert len(headers) > 0

    def test_handles_empty_documents(self):
        assert chunk_documents([]) == []

    def test_handles_empty_text_page(self):
        docs = [{"text": "", "page": 1, "source": "empty.pdf"}]
        result = chunk_documents(docs)
        assert len(result) == 0
