"""
Shared fixtures for the AI Desktop Assistant test suite.
"""
import pytest


@pytest.fixture
def sample_text():
    """A multi-paragraph sample text for testing chunking."""
    return (
        "Machine learning is a subset of artificial intelligence. "
        "It focuses on building systems that learn from data.\n\n"
        "Deep learning is a further subset of machine learning. "
        "It uses neural networks with many layers to model complex patterns.\n\n"
        "Natural language processing (NLP) deals with the interaction "
        "between computers and human language. It enables machines to "
        "read, understand, and derive meaning from human text.\n\n"
        "Computer vision is the field that enables machines to interpret "
        "and make decisions based on visual data from the real world.\n\n"
        "Reinforcement learning is an area of machine learning where an "
        "agent learns to make decisions by performing actions in an "
        "environment and receiving rewards or penalties."
    )


@pytest.fixture
def short_text():
    """A short text that fits within a single chunk."""
    return "Hello, world! This is a short text."


@pytest.fixture
def single_sentence():
    """A single sentence for edge-case testing."""
    return "This is one sentence."


@pytest.fixture
def sample_documents():
    """A list of document dicts mimicking PDF page extraction."""
    return [
        {
            "text": (
                "# Introduction\n\n"
                "This document covers the basics of Python programming. "
                "Python is a versatile language used in web development, "
                "data science, and automation.\n\n"
                "## Getting Started\n\n"
                "To install Python, visit python.org and download the latest version."
            ),
            "page": 1,
            "source": "python_guide.pdf",
        },
        {
            "text": (
                "## Variables and Data Types\n\n"
                "Python supports several data types including integers, floats, "
                "strings, and booleans. Variables are dynamically typed."
            ),
            "page": 2,
            "source": "python_guide.pdf",
        },
    ]
