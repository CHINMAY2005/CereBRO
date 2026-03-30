"""
Generate a professional PowerPoint presentation for the CereBro project.
Run:  python generate_ppt.py
Output: CereBro_Presentation.pptx"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ── Colour palette ────────────────────────────────────────────────────────────
BG_DARK      = RGBColor(0x0F, 0x17, 0x2A)   # deep navy
BG_CARD      = RGBColor(0x16, 0x21, 0x3E)   # card / content area
ACCENT       = RGBColor(0x38, 0xBD, 0xF8)   # sky blue accent
ACCENT2      = RGBColor(0xA7, 0x8B, 0xFA)   # purple accent
ACCENT3      = RGBColor(0x34, 0xD3, 0x99)   # green accent
WHITE        = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GRAY   = RGBColor(0xCB, 0xD5, 0xE1)
MUTED        = RGBColor(0x94, 0xA3, 0xB8)
ORANGE       = RGBColor(0xFB, 0x92, 0x3C)
YELLOW       = RGBColor(0xFA, 0xCC, 0x15)


def _set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_text_box(slide, left, top, width, height, text, font_size=18,
                  color=WHITE, bold=False, alignment=PP_ALIGN.LEFT,
                  font_name="Calibri"):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return tf


def _add_bullet_slide(slide, title, bullets, title_color=ACCENT,
                      bullet_color=LIGHT_GRAY, sub_bullets=None):
    """Add a title + bullet-point content slide."""
    _set_slide_bg(slide, BG_DARK)

    # Decorative accent line
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.85), Inches(0.08), Inches(0.55)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()

    # Title
    _add_text_box(slide, Inches(0.8), Inches(0.7), Inches(8.5), Inches(0.8),
                  title, font_size=30, color=title_color, bold=True)

    # Bullets
    txBox = slide.shapes.add_textbox(Inches(0.9), Inches(1.7), Inches(8.2), Inches(5.0))
    tf = txBox.text_frame
    tf.word_wrap = True

    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = bullet
        p.font.size = Pt(17)
        p.font.color.rgb = bullet_color
        p.font.name = "Calibri"
        p.space_after = Pt(10)
        p.level = 0

        # Add sub-bullets if provided
        if sub_bullets and i in sub_bullets:
            for sb in sub_bullets[i]:
                sp = tf.add_paragraph()
                sp.text = sb
                sp.font.size = Pt(14)
                sp.font.color.rgb = MUTED
                sp.font.name = "Calibri"
                sp.space_after = Pt(4)
                sp.level = 1


def _add_two_column_slide(slide, title, left_title, left_items,
                          right_title, right_items):
    """Two-column layout slide."""
    _set_slide_bg(slide, BG_DARK)

    # Accent line
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.85), Inches(0.08), Inches(0.55)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT2
    shape.line.fill.background()

    # Title
    _add_text_box(slide, Inches(0.8), Inches(0.7), Inches(8.5), Inches(0.8),
                  title, font_size=30, color=ACCENT2, bold=True)

    # Left column header
    _add_text_box(slide, Inches(0.8), Inches(1.65), Inches(4.0), Inches(0.45),
                  left_title, font_size=18, color=ACCENT3, bold=True)

    # Left column content
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(2.15), Inches(4.0), Inches(4.5))
    tf = txBox.text_frame
    tf.word_wrap = True
    for i, item in enumerate(left_items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(15)
        p.font.color.rgb = LIGHT_GRAY
        p.font.name = "Calibri"
        p.space_after = Pt(8)

    # Right column header
    _add_text_box(slide, Inches(5.2), Inches(1.65), Inches(4.2), Inches(0.45),
                  right_title, font_size=18, color=ORANGE, bold=True)

    # Right column content
    txBox2 = slide.shapes.add_textbox(Inches(5.2), Inches(2.15), Inches(4.2), Inches(4.5))
    tf2 = txBox2.text_frame
    tf2.word_wrap = True
    for i, item in enumerate(right_items):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.text = item
        p.font.size = Pt(15)
        p.font.color.rgb = LIGHT_GRAY
        p.font.name = "Calibri"
        p.space_after = Pt(8)


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]  # blank

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 1 — Title Slide
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide, BG_DARK)

    # Decorative gradient strip at top
    strip = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.06)
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = ACCENT
    strip.line.fill.background()

    # Logo emoji + title
    _add_text_box(slide, Inches(1.5), Inches(1.8), Inches(10), Inches(1.2),
                  "🧠 CereBro", font_size=54, color=WHITE, bold=True,
                  alignment=PP_ALIGN.CENTER)

    _add_text_box(slide, Inches(1.5), Inches(2.9), Inches(10), Inches(0.8),
                  "AI-Powered Personalized Learning Companion", font_size=32, color=ACCENT,
                  bold=False, alignment=PP_ALIGN.CENTER)

    _add_text_box(slide, Inches(1.5), Inches(3.9), Inches(10), Inches(0.6),
                  "Privacy-First • Dual LLM • Advanced RAG • Desktop Automation",
                  font_size=18, color=MUTED, alignment=PP_ALIGN.CENTER)

    # Bottom strip
    strip2 = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.2), prs.slide_width, Inches(0.06)
    )
    strip2.fill.solid()
    strip2.fill.fore_color.rgb = ACCENT2
    strip2.line.fill.background()

    _add_text_box(slide, Inches(1.5), Inches(5.3), Inches(10), Inches(0.5),
                  "A Gen-AI Capstone Project", font_size=16, color=MUTED,
                  alignment=PP_ALIGN.CENTER)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 2 — Problem Statement & Motivation
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "Problem Statement & Motivation",
        [
            "• Existing LLMs (ChatGPT, Ollama) are 'brains in a jar' — they can think but can't act",
            "• They cannot answer questions about YOUR documents without hallucinating",
            "• Users must choose between cloud speed or local privacy — not both",
            "• No integrated solution combines document Q&A, desktop control, and voice in one tool",
            "• Non-technical users have no polished interface — only terminals and APIs",
        ],
        title_color=ACCENT
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 3 — What is CereBro?
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "What is CereBro?",
        [
            "• A privacy-first, AI-powered desktop assistant that runs locally on your machine",
            "• Combines cloud & local LLMs with automatic failover for uninterrupted service",
            "• Uses an advanced RAG pipeline to answer questions grounded in your real documents",
            "• Automates desktop tasks: volume, brightness, app launching, YouTube, web search",
            "• Provides a modern web UI (Next.js) and a native desktop GUI (CustomTkinter)",
            "• Supports voice input/output for hands-free interaction",
        ],
        title_color=ACCENT3
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 4 — Core Principles & Design Philosophy
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "Core Principles & Design Philosophy",
        [
            "1. Privacy-First Architecture",
            "2. Resilience & Graceful Degradation",
            "3. Retrieval-Augmented Generation (RAG) over Pure Generation",
            "4. Modular, Extensible Design",
            "5. Engineering Rigor with Measurable Quality",
        ],
        sub_bullets={
            0: ["→ All documents, embeddings, and conversations stay on your machine. Zero telemetry."],
            1: ["→ Auto-switches between Groq (cloud) and Ollama (local) based on connectivity."],
            2: ["→ Grounds every response in real retrieved chunks — no hallucination. Cites sources."],
            3: ["→ Pluggable tools, swappable LLM backends, independent frontend/backend layers."],
            4: ["→ 61 automated tests, RAG evaluation pipeline with Precision@K, Recall@K, MRR metrics."],
        },
        title_color=YELLOW
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 5 — System Architecture
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide, BG_DARK)

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.85), Inches(0.08), Inches(0.55)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT
    shape.line.fill.background()

    _add_text_box(slide, Inches(0.8), Inches(0.7), Inches(8.5), Inches(0.8),
                  "System Architecture", font_size=30, color=ACCENT, bold=True)

    # Architecture boxes
    layers = [
        ("Frontend Layer", "• Next.js Web UI (localhost:3000)\n• Desktop GUI (CustomTkinter)\n• WebSocket + Direct Call", ACCENT, 0.8, 1.8),
        ("Backend API", "• FastAPI + Uvicorn\n• WebSocket streaming\n• RESTful endpoints\n• Session management", ACCENT3, 4.3, 1.8),
        ("LLM Layer (Dual)", "• Groq Cloud (llama-3.1-8b)\n• Ollama Local (phi3:mini)\n• Auto-failover logic", ACCENT2, 7.8, 1.8),
        ("RAG Pipeline", "• Conversation-Aware Query Rewriter\n• Hybrid Search (Vector + BM25)\n• Reciprocal Rank Fusion (RRF)\n• FlashRank Neural Reranker", ORANGE, 0.8, 4.2),
        ("Ingestion Pipeline", "• PDF, TXT, MD, DOCX, CSV loaders\n• Recursive semantic chunking\n• Metadata enrichment\n• ChromaDB + BM25 index", YELLOW, 4.3, 4.2),
        ("Tools Layer", "• Calculator (safe eval)\n• Web Search (DuckDuckGo)\n• System Control\n• YouTube Player", ACCENT3, 7.8, 4.2),
    ]

    for title, content, accent, left, top in layers:
        # Card background
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top),
            Inches(3.2), Inches(2.1)
        )
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = accent
        card.line.width = Pt(1.5)

        # Card title
        _add_text_box(slide, Inches(left + 0.15), Inches(top + 0.1),
                      Inches(2.9), Inches(0.35),
                      title, font_size=14, color=accent, bold=True)

        # Card content
        _add_text_box(slide, Inches(left + 0.15), Inches(top + 0.5),
                      Inches(2.9), Inches(1.5),
                      content, font_size=11, color=LIGHT_GRAY)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 6 — Technology Stack
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_two_column_slide(slide,
        "Technology Stack",
        "Frontend & Backend",
        [
            "• Web UI — Next.js 16, TypeScript, Tailwind CSS v4",
            "• Animations — Framer Motion",
            "• Desktop GUI — CustomTkinter",
            "• Voice — pyttsx3 (TTS), SpeechRecognition (STT)",
            "• Backend API — FastAPI + Uvicorn",
            "• Real-time — WebSocket streaming",
            "• Containerization — Docker + Docker Compose",
        ],
        "AI / ML & Data",
        [
            "• Cloud LLM — Groq API (llama-3.1-8b-instant)",
            "• Local LLM — Ollama (phi3:mini, llama3)",
            "• Embeddings — nomic-embed-text (via Ollama)",
            "• Vector Store — ChromaDB (HNSW, cosine)",
            "• Keyword Search — rank-bm25 (BM25Okapi)",
            "• Reranker — FlashRank (ms-marco-TinyBERT)",
            "• Testing — pytest (61 tests)",
            "• Eval — Custom pipeline (Precision, Recall, MRR)",
        ],
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 7 — RAG Pipeline Deep Dive
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "RAG Pipeline — Deep Dive",
        [
            "Step 1: Document Ingestion",
            "Step 2: Conversation-Aware Query Rewriting",
            "Step 3: Hybrid Retrieval (Vector + BM25)",
            "Step 4: Reciprocal Rank Fusion (RRF)",
            "Step 5: Neural Reranking with FlashRank",
            "Step 6: Grounded Response Generation",
        ],
        sub_bullets={
            0: ["→ Multi-format loaders (PDF/TXT/DOCX/CSV/MD) → Recursive semantic chunker (500 chars, 100 overlap)",
                "→ Section header extraction + metadata enrichment → ChromaDB + BM25 index"],
            1: ["→ Detects ambiguous follow-ups (pronouns, short queries) using regex heuristics",
                "→ LLM rewrites 'What about chapter 3?' into 'What does chapter 3 of SOP_IIT_Madras.pdf discuss?'"],
            2: ["→ Vector search: ChromaDB cosine similarity (nomic-embed-text embeddings)",
                "→ Keyword search: BM25Okapi for exact term matching"],
            3: ["→ RRF score = Σ 1/(k + rank) across both retrieval systems",
                "→ Combines both rankings into a single fused result list"],
            4: ["→ ms-marco-TinyBERT-L-2-v2 reranker scores each chunk against the query",
                "→ Returns top-3 most relevant chunks with confidence scores"],
            5: ["→ LLM generates response using ONLY the retrieved context — no hallucination",
                "→ Debug panel shows rerank scores, latency, query diff for transparency"],
        },
        title_color=ORANGE
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 8 — Dual LLM Backend
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_two_column_slide(slide,
        "Dual LLM Backend — Cloud + Local",
        "☁️  Groq (Cloud — Primary)",
        [
            "• Model: llama-3.1-8b-instant",
            "• Ultra-fast inference (~100ms latency)",
            "• Used when internet is available",
            "• Free API tier from console.groq.com",
            "• Handles query rewriting + chat generation",
            "• Best for: speed-critical interactions",
        ],
        "🏠  Ollama (Local — Fallback)",
        [
            "• Models: phi3:mini, llama3, dolphin-llama3",
            "• Fully offline — no internet required",
            "• Automatic failover when cloud is down",
            "• Embedding: nomic-embed-text (local)",
            "• Zero data leaves the machine",
            "• Best for: privacy-sensitive use cases",
        ],
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 9 — Key Features
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "Key Features",
        [
            "• Advanced RAG with Hybrid Search + Neural Reranking",
            "• Dual LLM Backends (Groq Cloud + Ollama Local) with automatic failover",
            "• Multi-format Document Ingestion (PDF, TXT, DOCX, CSV, Markdown)",
            "• Desktop Automation — battery, volume, brightness, app launching, YouTube",
            "• Real-time Web Search via DuckDuckGo integration",
            "• Voice Control — speech-to-text input + text-to-speech output",
            "• Dual Interface — polished Next.js Web UI + native Desktop GUI",
            "• Persistent Conversation Memory with session management",
            "• RAG Debug Panel — rerank scores, latency badges, query rewrite diffs",
            "• Comprehensive Test Suite — 61 pytest tests covering all modules",
        ],
        title_color=ACCENT3
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 10 — RAG Evaluation Results
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide, BG_DARK)

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.85), Inches(0.08), Inches(0.55)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT3
    shape.line.fill.background()

    _add_text_box(slide, Inches(0.8), Inches(0.7), Inches(8.5), Inches(0.8),
                  "RAG Evaluation Results", font_size=30, color=ACCENT3, bold=True)

    _add_text_box(slide, Inches(0.8), Inches(1.5), Inches(10), Inches(0.5),
                  "Measured with a curated ground-truth dataset using our custom evaluation pipeline",
                  font_size=16, color=MUTED)

    # Metric cards
    metrics = [
        ("Hit Rate", "92%", ACCENT3),
        ("Precision@K", "0.7500", ACCENT),
        ("Recall@K", "0.8333", ACCENT2),
        ("MRR", "0.9167", ORANGE),
        ("Keyword Hit Rate", "85%", YELLOW),
        ("Avg Latency", "123.4ms", ACCENT3),
    ]

    for i, (label, value, color) in enumerate(metrics):
        col = i % 3
        row = i // 3
        left = Inches(1.0 + col * 3.8)
        top = Inches(2.5 + row * 2.2)

        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, left, top, Inches(3.3), Inches(1.8)
        )
        card.fill.solid()
        card.fill.fore_color.rgb = BG_CARD
        card.line.color.rgb = color
        card.line.width = Pt(2)

        _add_text_box(slide, left + Inches(0.2), top + Inches(0.25),
                      Inches(2.9), Inches(0.4),
                      label, font_size=16, color=MUTED, bold=False)

        _add_text_box(slide, left + Inches(0.2), top + Inches(0.7),
                      Inches(2.9), Inches(0.7),
                      value, font_size=36, color=color, bold=True,
                      alignment=PP_ALIGN.CENTER)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 11 — Why CereBro? (USP / Differentiators)
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide, BG_DARK)

    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.85), Inches(0.08), Inches(0.55)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = ACCENT2
    shape.line.fill.background()

    _add_text_box(slide, Inches(0.8), Inches(0.7), Inches(11), Inches(0.8),
                  "Why CereBro?  —  What Sets It Apart", font_size=30,
                  color=ACCENT2, bold=True)

    _add_text_box(slide, Inches(0.8), Inches(1.5), Inches(11), Inches(0.5),
                  '"Ollama is an engine. CereBro is the tutor."',
                  font_size=18, color=YELLOW, bold=True)

    # Comparison table header
    headers = ["Capability", "Raw LLM / Ollama", "CereBro"]
    col_widths = [Inches(3.8), Inches(3.2), Inches(3.8)]
    col_starts = [Inches(0.9), Inches(4.7), Inches(7.9)]

    for j, header in enumerate(headers):
        _add_text_box(slide, col_starts[j], Inches(2.2), col_widths[j], Inches(0.4),
                      header, font_size=14, color=ACCENT, bold=True)

    rows = [
        ("Answer questions about your docs", "❌ Halluccinates", "✅ RAG + Hybrid Search + Reranking"),
        ("Works offline AND online", "❌ Pick one", "✅ Auto cloud↔local failover"),
        ("Control your desktop", "❌ Text only", "✅ Volume, apps, YouTube, web"),
        ("Voice interaction", "❌ None", "✅ Speech-to-text + TTS"),
        ("Polished UI", "❌ Terminal only", "✅ Next.js Web + Desktop GUI"),
        ("Remember conversations", "❌ Stateless", "✅ Persistent sessions"),
        ("Prove accuracy (evaluation)", "❌ No metrics", "✅ Precision, Recall, MRR"),
    ]

    for i, (cap, raw, nexus) in enumerate(rows):
        y = Inches(2.7 + i * 0.55)
        _add_text_box(slide, col_starts[0], y, col_widths[0], Inches(0.45),
                      cap, font_size=13, color=LIGHT_GRAY)
        _add_text_box(slide, col_starts[1], y, col_widths[1], Inches(0.45),
                      raw, font_size=13, color=RGBColor(0xF8, 0x71, 0x71))
        _add_text_box(slide, col_starts[2], y, col_widths[2], Inches(0.45),
                      nexus, font_size=13, color=ACCENT3)

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 12 — Advantages / Pros
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "Advantages",
        [
            "• Privacy-first — all data stays local, zero telemetry, offline capable",
            "• Always available — automatic cloud-to-local failover ensures uptime",
            "• Grounded responses — RAG eliminates hallucination with source citations",
            "• Multi-format support — PDF, DOCX, TXT, CSV, Markdown ingestion",
            "• Measurable quality — RAG evaluation pipeline with quantitative metrics (92% hit rate)",
            "• Desktop automation — goes beyond chat to control your actual system",
            "• Transparent debugging — RAG Debug Panel shows exactly how answers were generated",
            "• Production-ready — Docker support, logging, persistent sessions, 61 tests",
            "• Extensible tools — easy to add new capabilities via the tool registry pattern",
            "• Response caching — LRU cache with TTL avoids redundant retrieval for repeated queries",
        ],
        title_color=ACCENT3
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 13 — Yet to Overcome (Limitations → Future Scope)
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _add_bullet_slide(slide,
        "Yet to Overcome — Future Roadmap",
        [
            "1. OCR for Scanned PDFs",
            "2. Multi-Modal Understanding",
            "3. Multi-Language Voice Support",
            "4. Larger Context Windows",
            "5. Agent-based Task Chaining",
            "6. Cloud Sync for Cross-Device Access",
            "7. Fine-Tuned Domain Models",
            "8. Plugin Marketplace",
        ],
        sub_bullets={
            0: ["→ Currently only digital (text-based) PDFs are supported. Integrating Tesseract OCR or",
                "   vision models would enable scanned document processing."],
            1: ["→ Extending RAG to understand images, charts, and tables within documents",
                "   using vision-language models (e.g., LLaVA, GPT-4V)."],
            2: ["→ Current voice supports English only. Adding multilingual STT/TTS",
                "   would broaden accessibility globally."],
            3: ["→ Local models (phi3:mini) have limited context. As larger context models become efficient,",
                "   the assistant can reason across entire documents instead of chunks."],
            4: ["→ Enabling multi-step workflows like 'Summarize this PDF, email the summary,",
                "   and schedule a follow-up' using an agentic orchestration layer."],
            5: ["→ Adding optional encrypted cloud sync to access conversations and documents",
                "   across multiple devices while preserving privacy."],
            6: ["→ Fine-tuning small LLMs on domain-specific data (medical, legal, academic)",
                "   for higher accuracy in specialized use cases."],
            7: ["→ A community-driven tool/plugin system where users can share and install",
                "   new capabilities (e.g., email integration, calendar, Slack bot)."],
        },
        title_color=ORANGE
    )

    # ═════════════════════════════════════════════════════════════════════════
    # SLIDE 14 — Thank You / Conclusion
    # ═════════════════════════════════════════════════════════════════════════
    slide = prs.slides.add_slide(blank_layout)
    _set_slide_bg(slide, BG_DARK)

    strip = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), prs.slide_width, Inches(0.06)
    )
    strip.fill.solid()
    strip.fill.fore_color.rgb = ACCENT2
    strip.line.fill.background()

    _add_text_box(slide, Inches(1.5), Inches(2.0), Inches(10), Inches(1.2),
                  "Thank You!", font_size=52, color=WHITE, bold=True,
                  alignment=PP_ALIGN.CENTER)

    _add_text_box(slide, Inches(1.5), Inches(3.3), Inches(10), Inches(0.7),
                  "CereBro — Your Personalized Learning Companion",
                  font_size=24, color=ACCENT, alignment=PP_ALIGN.CENTER)

    _add_text_box(slide, Inches(1.5), Inches(4.5), Inches(10), Inches(1.2),
                  "Privacy-First  •  Dual LLM  •  Hybrid RAG  •  Desktop Automation  •  Voice Control",
                  font_size=16, color=MUTED, alignment=PP_ALIGN.CENTER)

    strip2 = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0), Inches(7.2), prs.slide_width, Inches(0.06)
    )
    strip2.fill.solid()
    strip2.fill.fore_color.rgb = ACCENT
    strip2.line.fill.background()

    # ── Save ──────────────────────────────────────────────────────────────────
    out_path = "CereBro_Presentation.pptx"
    prs.save(out_path)
    print(f"\n✅ Presentation saved → {out_path}")
    print(f"   {len(prs.slides)} slides generated.\n")


if __name__ == "__main__":
    build_presentation()
