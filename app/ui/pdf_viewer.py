import os
import fitz  # PyMuPDF
import customtkinter as ctk
from PIL import Image
from app.logger import get_logger
from app.ui.theme import C, FONT

log = get_logger("pdf_viewer")

class PDFViewerWindow(ctk.CTkToplevel):
    def __init__(self, parent, doc_name: str, start_page: int = 1):
        super().__init__(parent)
        self.doc_name = doc_name
        self.title(f"Document Viewer - {doc_name}")
        self.geometry("800x900")
        self.configure(fg_color=C["bg"])
        
        # Keep window on top for easy reference
        self.attributes('-topmost', 'true')
        
        self.pdf_path = os.path.join(os.getcwd(), "documents", doc_name)
        self.doc = None
        self.current_page = start_page - 1  # 0-indexed internally
        self.total_pages = 0
        
        self._build_ui()
        self._load_document()

    def _build_ui(self):
        # ── Toolbar ─────────────────────────────────────────────────────────
        toolbar = ctk.CTkFrame(self, fg_color=C["surface"], height=50, corner_radius=0)
        toolbar.pack(side="top", fill="x")
        toolbar.pack_propagate(False)

        ctk.CTkLabel(toolbar, text=self.doc_name, font=(FONT, 12, "bold"), text_color=C["text"]).pack(side="left", padx=15)

        # Pagination controls
        self.btn_prev = ctk.CTkButton(
            toolbar, text="◀", width=30, height=30,
            fg_color="transparent", hover_color=C["hover"], text_color=C["text"],
            command=self._prev_page
        )
        self.btn_prev.pack(side="left", padx=(20, 5))

        self.lbl_page = ctk.CTkLabel(toolbar, text="Page - / -", font=(FONT, 12), width=80)
        self.lbl_page.pack(side="left")

        self.btn_next = ctk.CTkButton(
            toolbar, text="▶", width=30, height=30,
            fg_color="transparent", hover_color=C["hover"], text_color=C["text"],
            command=self._next_page
        )
        self.btn_next.pack(side="left", padx=5)

        # ── PDF Canvas Render Area ──────────────────────────────────────────
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color=C["bg"], corner_radius=0)
        self.scroll_frame.pack(side="top", fill="both", expand=True, padx=20, pady=20)

        self.pdf_label = ctk.CTkLabel(self.scroll_frame, text="Loading...")
        self.pdf_label.pack(expand=True)

    def _load_document(self):
        if not os.path.exists(self.pdf_path):
            self.pdf_label.configure(text=f"Error: Document not found at {self.pdf_path}")
            return

        try:
            self.doc = fitz.open(self.pdf_path)
            self.total_pages = len(self.doc)
            
            # Ensure start_page is within bounds
            if self.current_page < 0: self.current_page = 0
            if self.current_page >= self.total_pages: self.current_page = self.total_pages - 1
            
            self._render_page()
        except Exception as e:
            log.error(f"Failed to load PDF: {e}")
            self.pdf_label.configure(text=f"Failed to load PDF: {e}")

    def _render_page(self):
        if not self.doc: return
        
        try:
            page = self.doc.load_page(self.current_page)
            # Zoom logic for higher res render
            zoom = 2.0
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert PyMuPDF Pixmap to PIL Image
            mode = "RGBA" if pix.alpha else "RGB"
            img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
            
            # Create CTkImage for high-dpi rendering
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=(pix.width // 2, pix.height // 2))
            
            self.pdf_label.configure(image=ctk_img, text="")
            self.lbl_page.configure(text=f"Page {self.current_page + 1} / {self.total_pages}")
            
            # Reset scroll to top
            self.scroll_frame._parent_canvas.yview_moveto(0)
            
        except Exception as e:
            log.error(f"Render error: {e}")
            self.pdf_label.configure(text=f"Render error: {e}")

    def _prev_page(self):
        if self.current_page > 0:
            self.current_page -= 1
            self._render_page()

    def _next_page(self):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self._render_page()

    def goto_page(self, page_num: int):
        """Public method to jump to a specific page number (1-indexed)."""
        if self.doc:
            target = page_num - 1
            if 0 <= target < self.total_pages:
                self.current_page = target
                self._render_page()
