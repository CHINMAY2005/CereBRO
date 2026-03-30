# """
# AI Desktop Assistant — ChatGPT-inspired GUI
# Clean, minimal, dark theme. Built with CustomTkinter.
# """
# from __future__ import annotations

# import threading
# import datetime
# import queue
# import os
# from tkinter import filedialog

# import customtkinter as ctk

# from app.logger import get_logger
# from app.memory.conversation import ConversationMemory

# log = get_logger("gui")

# # ── Global theme ─────────────────────────────────────────────────────────────
# ctk.set_appearance_mode("light")
# ctk.set_default_color_theme("blue")

# # ── Light / Dark tuple aesthetic palette ──────────────────────────────────────
# C = {
#     "sidebar":       ("#FAFAF8", "#1A1A1A"),
#     "bg":            ("#FAFAF8", "#1A1A1A"),
#     "surface":       ("#FDFDFC", "#2A2A2A"),
#     "hover":         ("#E5E7EB", "#3B3B3B"),
#     "border":        ("#E5E5E5", "#404040"),
#     "user_bubble":   ("#7C3AED", "#6D28D9"),
#     "bot_bubble":    ("#FDFDFC", "#2A2A2A"),
#     "text":          ("#1A1A1A", "#F5F5F5"),
#     "text_dim":      ("#808080", "#B3B3B3"),
#     "accent":        ("#7C3AED", "#A78BFA"),
#     "accent_hover":  ("#6D28D9", "#8B5CF6"),
#     "send_btn":      ("#7C3AED", "#A78BFA"),
#     "user_prefix":   ("#7C3AED", "#A78BFA"),
#     "bot_prefix":    ("#808080", "#B3B3B3"),
#     "badge_bg":      ("#7C3AED", "#A78BFA"),
# }
# FONT = "Geist"


# # ╔══════════════════════════════════════════════════════════════════╗
# # ║  CHAT MESSAGE ROW                                                ║
# # ╚══════════════════════════════════════════════════════════════════╝
# class MessageRow(ctk.CTkFrame):
#     """One message row — avatar + bubble. Supports Code Blocks and actions."""

#     def __init__(self, parent, role: str, text: str = "", on_regenerate=None):
#         super().__init__(parent, fg_color="transparent", corner_radius=0)
#         self.raw_text = text
#         self.role = role
#         self.on_regenerate = on_regenerate

#         is_user = role == "user"
#         avatar_char = "S" if is_user else "AI"
        
#         row = ctk.CTkFrame(self, fg_color="transparent")
#         row.pack(fill="x", padx=30, pady=8)

#         # Avatar circle
#         avatar = ctk.CTkLabel(
#             row, text=avatar_char, width=34, height=34,
#             font=(FONT, 14, "bold"),
#             text_color="white" if is_user else C["text"],
#             fg_color=C["accent"] if is_user else C["surface"],
#             corner_radius=17,
#         )
        
#         # Message content frame
#         bubble_color = C["user_bubble"] if is_user else C["bot_bubble"]
#         content = ctk.CTkFrame(row, fg_color=bubble_color, corner_radius=15)

#         if is_user:
#             # User alignment: Content on right, Avatar on far right
#             avatar.pack(side="right", anchor="n", padx=(12, 0), pady=2)
#             content.pack(side="right", fill="x", expand=True, padx=(80, 0))
#             text_color = "#FFFFFF"
#             sender = "You"
#             header_pack_side = "right" 
#         else:
#             # Assistant alignment: Avatar on left, Content on left
#             avatar.pack(side="left", anchor="n", padx=(0, 12), pady=2)
#             content.pack(side="left", fill="x", expand=True, padx=(0, 80))
#             text_color = C["text"]
#             sender = "Assistant"
#             header_pack_side = "left"

#         # Sender name header
#         header = ctk.CTkFrame(content, fg_color="transparent")
#         header.pack(fill="x", padx=14, pady=(10, 2))
        
#         ctk.CTkLabel(
#             header,
#             text=sender,
#             font=(FONT, 12, "bold"),
#             text_color=text_color,
#             anchor="e" if is_user else "w",
#         ).pack(side=header_pack_side)

#         # Copy & Regenerate actions in header
#         import tkinter as tk
#         def copy_msg():
#             self.clipboard_clear()
#             self.clipboard_append(self.raw_text)
            
#         ctk.CTkButton(
#             header, text="📋", width=20, height=20,
#             fg_color="transparent", hover_color=C["hover"] if is_user else C["surface"],
#             text_color=text_color, font=(FONT, 12), command=copy_msg
#         ).pack(side=header_pack_side, padx=(10, 2) if not is_user else (2, 10))
        
#         if not is_user and self.on_regenerate:
#             ctk.CTkButton(
#                 header, text="🔄", width=20, height=20,
#                 fg_color="transparent", hover_color=C["surface"],
#                 text_color=text_color, font=(FONT, 12), command=self.on_regenerate
#             ).pack(side="left")

#         self.content_body = ctk.CTkFrame(content, fg_color="transparent")
#         self.content_body.pack(fill="x", expand=True, padx=14, pady=(0, 12))

#         self._model_label = ""
#         self._label = ctk.CTkLabel(
#             self.content_body,
#             text=text if text else "▌",
#             font=(FONT, 14),
#             text_color=text_color,
#             wraplength=640,
#             anchor="w",
#             justify="left",
#         )
#         self._label.pack(anchor="w", pady=(2, 0))

#     def set_text(self, text: str) -> None:
#         self.raw_text = text
#         self._label.configure(text=text if text else "▌")

#     def finalize(self, text: str, citations: list = None, attached_document: str = None) -> None:
#         """Called when streaming is done — process markdown code blocks."""
#         self.raw_text = text
#         self.render_markdown(text)

#         if citations or self._model_label:
#             # Use module-level C and FONT (NOT from app.config — they don't exist there)
#             cite_frame = ctk.CTkFrame(self.content_body, fg_color="transparent")
#             cite_frame.pack(anchor="w", pady=(8, 0))

#             if self._model_label:
#                 badge = ctk.CTkFrame(cite_frame, fg_color=C["accent"], corner_radius=4)
#                 badge.pack(side="left", padx=(0, 6))
#                 ctk.CTkLabel(badge, text=self._model_label,
#                              font=(FONT, 9, "bold"), text_color="white").pack(padx=6, pady=2)

#             if attached_document and citations:
#                 # ChatGPT-style document source indicator
#                 badge_lbl = ctk.CTkLabel(
#                     cite_frame, text="Based on uploaded document",
#                     font=(FONT, 10, "bold"), text_color=C["text_dim"],
#                     fg_color=C["surface"], corner_radius=4
#                 )
#                 badge_lbl.pack(side="left", ipadx=6, ipady=2, padx=(0, 6))

#                 for i, c in enumerate(citations):
#                     page_str = c.get("page", "?")
#                     badge_text = f"[{i+1}] p.{page_str}"
#                     try: page_num = int(page_str)
#                     except: page_num = 1
                    
#                     btn = ctk.CTkButton(
#                         cite_frame, text=badge_text,
#                         font=(FONT, 10, "bold"), width=40, height=22,
#                         text_color=C["text"], hover_color=C["hover"], fg_color=C["surface"],
#                         border_color=C["border"], border_width=1,
#                         command=lambda p=page_num, d=attached_document: self.master.master.master.master._open_pdf_viewer(d, p)
#                     )
#                     btn.pack(side="left", padx=(3, 0))
#             elif citations:
#                 # Generic fallback if no specific doc is attached to memory
#                 ctk.CTkLabel(cite_frame, text="Sources:",
#                              font=(FONT, 10, "bold"), text_color=C["text_dim"]).pack(side="left")
                
#                 for i, c in enumerate(citations):
#                     src = c.get("source", "Unknown")
#                     page = c.get("page", "?")
#                     badge_text = f"[{i+1}] {src} (p.{page})"
#                     badge = ctk.CTkFrame(cite_frame, fg_color=C["surface"], corner_radius=4)
#                     badge.pack(side="left", padx=(6, 0))
#                     ctk.CTkLabel(badge, text=badge_text,
#                                  font=(FONT, 9), text_color=C["text_dim"]).pack(padx=6, pady=2)

#     def render_markdown(self, text: str):
#         """Reconstruct UI for the message to format code blocks styling nicely."""
#         # Simple Markdown parsing for ``` blocks
#         import re
#         self._label.destroy()
        
#         parts = re.split(r"(```[\s\S]*?```)", text)
#         for part in parts:
#             if not part: continue
            
#             if part.startswith("```") and part.endswith("```"):
#                 # Code Block
#                 code_content = part[3:-3].strip()
#                 lang = ""
#                 if "\n" in code_content:
#                     first_line, rest = code_content.split("\n", 1)
#                     if not " " in first_line:
#                         lang = first_line.strip()
#                         code_content = rest
                
#                 code_bg = "#1e1e1e"
#                 frame = ctk.CTkFrame(self.content_body, fg_color=code_bg, corner_radius=6)
#                 frame.pack(fill="x", pady=6, padx=(0, 20))
                
#                 # Header
#                 hdr = ctk.CTkFrame(frame, fg_color="#2d2d2d", height=28, corner_radius=6)
#                 hdr.pack(fill="x")
#                 hdr.pack_propagate(False)
#                 if lang:
#                     ctk.CTkLabel(hdr, text=lang, font=(FONT, 10), text_color="#a0a0a0").pack(side="left", padx=10)
                
#                 def copy_code(c=code_content):
#                     self.clipboard_clear()
#                     self.clipboard_append(c)
                
#                 ctk.CTkButton(
#                     hdr, text="Copy code", width=60, height=20,
#                     fg_color="transparent", hover_color="#3e3e3e",
#                     font=(FONT, 10), text_color="#d4d4d4", command=copy_code
#                 ).pack(side="right", padx=6)
                
#                 # Textbox for code
#                 lines = code_content.count('\n') + 1
#                 tb = ctk.CTkTextbox(
#                     frame, font=("Consolas", 12), fg_color="transparent",
#                     text_color="#d4d4d4", height=lines*18 + 10, wrap="none"
#                 )
#                 tb.insert("1.0", code_content)
#                 tb.configure(state="disabled")
#                 tb.pack(fill="x", padx=10, pady=10)
#             else:
#                 # Normal Text
#                 text_color = "#FFFFFF" if getattr(self, "role", "") == "user" else C["text"]
#                 ctk.CTkLabel(
#                     self.content_body,
#                     text=part.strip(),
#                     font=(FONT, 14),
#                     text_color=text_color,
#                     wraplength=640,
#                     anchor="w",
#                     justify="left",
#                 ).pack(anchor="w", pady=(0, 4))



# # ╔══════════════════════════════════════════════════════════════════╗
# # ║  SIDEBAR                                                         ║
# # ╚══════════════════════════════════════════════════════════════════╝
# class Sidebar(ctk.CTkFrame):
#     def __init__(self, parent, on_new_chat, on_ingest, on_load_session, on_delete_session=None):
#         super().__init__(parent, width=256, fg_color=C["sidebar"], corner_radius=0)
#         self.pack_propagate(False)
#         self._on_new             = on_new_chat
#         self._on_ingest          = on_ingest
#         self._on_load_session    = on_load_session
#         self._on_delete_session  = on_delete_session
#         self._docs: list[str] = []
#         self._build()

#     def _build(self):
#         # Top container
#         top_frame = ctk.CTkFrame(self, fg_color="transparent")
#         top_frame.pack(side="top", fill="x", pady=20)

#         # New Chat
#         ctk.CTkButton(
#             top_frame, text="＋  New Chat", anchor="w",
#             command=self._on_new, fg_color="transparent", hover_color=C["hover"],
#             text_color=C["text"], font=(FONT, 14, "bold"), corner_radius=8, height=40
#         ).pack(fill="x", padx=16, pady=4)

#         ctk.CTkLabel(top_frame, text="RECENT", font=(FONT, 10, "bold"), text_color=C["text_dim"], anchor="w").pack(fill="x", padx=20, pady=(20, 5))

#         # Buttons with icons and text
#         def create_btn(text, cmd):
#             ctk.CTkButton(
#                 top_frame, text=text, anchor="w", command=cmd, 
#                 fg_color="transparent", hover_color=C["hover"],
#                 text_color=C["text_dim"], font=(FONT, 14), corner_radius=8, height=36
#             ).pack(fill="x", padx=16, pady=2)

#         create_btn("🔍  Search History", self._show_history)
#         create_btn("📄  Documents", self._show_docs)

#         # Bottom container
#         bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
#         bottom_frame.pack(side="bottom", fill="x", pady=20)

#         def create_bot_btn(text, cmd):
#             ctk.CTkButton(
#                 bottom_frame, text=text, anchor="w", command=cmd, 
#                 fg_color="transparent", hover_color=C["hover"],
#                 text_color=C["text_dim"], font=(FONT, 14), corner_radius=8, height=36
#             ).pack(fill="x", padx=16, pady=2)

#         create_bot_btn("🌓  Toggle Theme", self._toggle_theme)
#         create_bot_btn("⚙️  Settings", self._open_settings)

#         ctk.CTkFrame(bottom_frame, height=1, fg_color=C["border"]).pack(fill="x", padx=16, pady=10)

#         user_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
#         user_frame.pack(fill="x", padx=16)

#         # Dynamic user badge S
#         username = "Satwik"
#         letter = username[0].upper()
#         btn = ctk.CTkButton(
#             user_frame, text=letter, width=36, height=36, 
#             fg_color=C["accent"], hover_color=C["accent_hover"], 
#             text_color="#FFFFFF", font=(FONT, 16, "bold"), corner_radius=18,
#             command=lambda: None
#         )
#         btn.pack(side="left")
#         ctk.CTkLabel(user_frame, text=username, font=(FONT, 14, "bold"), text_color=C["text"]).pack(side="left", padx=12)

#     # Required for compatibility with AssistantApp refresh calls
#     def refresh_sessions(self):
#         if hasattr(self, "_history_win") and self._history_win and self._history_win.winfo_exists():
#             self._populate_history()

#     def _show_history(self):
#         if hasattr(self, "_history_win") and self._history_win and self._history_win.winfo_exists():
#             self._history_win.focus()
#             return
#         self._history_win = ctk.CTkToplevel(self)
#         self._history_win.title("Chat History")
#         self._history_win.geometry("320x500")
#         self._history_win.configure(fg_color=C["bg"])
#         self._history_win.attributes('-topmost', 'true')
        
#         lbl = ctk.CTkLabel(self._history_win, text="Recent Chats", font=(FONT, 16, "bold"), text_color=C["text"])
#         lbl.pack(padx=20, pady=(20, 10), anchor="w")

#         self._history_scroll = ctk.CTkScrollableFrame(self._history_win, fg_color=C["bg"], corner_radius=0)
#         self._history_scroll.pack(fill="both", expand=True, padx=10, pady=10)
#         self._populate_history()

#     def _populate_history(self):
#         for w in self._history_scroll.winfo_children():
#             w.destroy()
#         from app.memory.storage import list_sessions
#         sessions = list_sessions()
#         if not sessions:
#             ctk.CTkLabel(self._history_scroll, text="No past chats", text_color=C["text_dim"]).pack(pady=20)
#             return
        
#         for s in sessions:
#             sid = s["id"]
#             title = s["title"]
#             is_active = False
#             try:
#                 top = self.winfo_toplevel()
#                 if hasattr(top, "_memory") and top._memory._session_id == sid:
#                     is_active = True
#             except: pass
            
#             row_bg = C["hover"] if is_active else C["surface"]
#             row = ctk.CTkFrame(self._history_scroll, fg_color=row_bg, corner_radius=8)
#             row.pack(fill="x", pady=4, padx=4)
            
#             btn = ctk.CTkButton(
#                 row, text=("☑ " if is_active else "") + (title if len(title) < 22 else title[:19] + "…"),
#                 command=lambda id=sid: [self._on_load_session(id), self._history_win.destroy()],
#                 fg_color="transparent", text_color=C["text"], anchor="w", font=(FONT, 12)
#             )
#             btn.pack(side="left", fill="x", expand=True)
#             ctk.CTkButton(
#                 row, text="✕", width=28, fg_color="transparent", text_color="#EF4444", hover_color="#FEE2E2",
#                 command=lambda id=sid: self._delete_session(id)
#             ).pack(side="right", padx=2)

#     def _delete_session(self, session_id: str):
#         if self._on_delete_session:
#             self._on_delete_session(session_id)

#     def _show_docs(self):
#         if hasattr(self, "_docs_win") and self._docs_win and self._docs_win.winfo_exists():
#             self._docs_win.focus()
#             return
#         self._docs_win = ctk.CTkToplevel(self)
#         self._docs_win.title("Documents")
#         self._docs_win.geometry("320x450")
#         self._docs_win.configure(fg_color=C["bg"])
#         self._docs_win.attributes('-topmost', 'true')
        
#         top = ctk.CTkFrame(self._docs_win, fg_color="transparent")
#         top.pack(fill="x", padx=20, pady=20)
#         ctk.CTkLabel(top, text="Documents", font=(FONT, 16, "bold"), text_color=C["text"]).pack(side="left")
#         ctk.CTkButton(
#             top, text="Upload PDF", command=self._on_ingest, 
#             fg_color=C["surface"], hover_color=C["hover"], text_color=C["text"], 
#             border_width=1, border_color=C["border"], width=100
#         ).pack(side="right")
        
#         self._doc_scroll = ctk.CTkScrollableFrame(self._docs_win, fg_color=C["bg"], corner_radius=0)
#         self._doc_scroll.pack(fill="both", expand=True, padx=10, pady=10)
#         self._populate_docs()

#     def _populate_docs(self):
#         for w in getattr(self, "_doc_scroll", ctk.CTkFrame(self)).winfo_children():
#             w.destroy()
#         if not self._docs:
#             ctk.CTkLabel(self._doc_scroll, text="No documents yet", text_color=C["text_dim"]).pack(pady=20)
#             return
            
#         for name in self._docs:
#             r = ctk.CTkFrame(self._doc_scroll, fg_color=C["surface"], corner_radius=8)
#             r.pack(fill="x", pady=4, padx=4)
#             ctk.CTkLabel(r, text="📄 " + (name if len(name) < 20 else name[:17]+"…"), text_color=C["text"], anchor="w").pack(side="left", fill="x", expand=True, padx=(8,0))
#             ctk.CTkButton(r, text="✖", width=28, fg_color="transparent", text_color="#EF4444", hover_color="#FEE2E2", command=lambda n=name, fr=r: self._delete_document(n, fr)).pack(side="right", padx=2)
#             ctk.CTkButton(r, text="👁", width=28, fg_color="transparent", text_color=C["text_dim"], hover_color=C["hover"], command=lambda n=name: self._open_document(n)).pack(side="right")

#     def add_document(self, path: str):
#         import os
#         name = os.path.basename(path)
#         if name not in self._docs:
#             self._docs.append(name)
#         if hasattr(self, "_docs_win") and self._docs_win and self._docs_win.winfo_exists():
#             self._populate_docs()

#     def _delete_document(self, name: str, frame):
#         import requests, os
#         api_port = os.environ.get("API_PORT", "8000")
#         try:
#             resp = requests.delete(f"http://localhost:{api_port}/documents/{name}", timeout=3)
#             if resp.status_code == 200:
#                 self._docs.remove(name)
#                 self._populate_docs()
#         except Exception as e:
#             print("Failed to delete document:", e)

#     def _open_document(self, name: str):
#         import os
#         path = os.path.join(os.getcwd(), "documents", name)
#         if os.path.exists(path):
#             os.startfile(path)

#     def _open_settings(self):
#         SettingsWindow(self)

#     def _toggle_theme(self):
#         current_mode = ctk.get_appearance_mode()
#         if current_mode.lower() == "light":
#             ctk.set_appearance_mode("dark")
#         else:
#             ctk.set_appearance_mode("light")



# # ╔══════════════════════════════════════════════════════════════════╗
# # ║  STATUS BAR                                                      ║
# # ╚══════════════════════════════════════════════════════════════════╝
# class StatusBar(ctk.CTkFrame):
#     _STATES = {
#         "idle":      ("Ready",          C["text_dim"]),
#         "listening": ("🎤 Listening…",  "#FF6B6B"),
#         "thinking":  ("⚡ Thinking…",   C["accent"]),
#         "speaking":  ("🔊 Speaking…",   "#A8FF78"),
#         "ingesting": ("📄 Ingesting…",  "#FFD700"),
#     }

#     def __init__(self, parent):
#         super().__init__(parent, fg_color=C["sidebar"], height=30, corner_radius=0)
#         self._lbl = ctk.CTkLabel(self, text="Ready", font=(FONT, 10),
#                                  text_color=C["text_dim"])
#         self._lbl.pack(side="left", padx=16)
#         self._time = ctk.CTkLabel(self, text="", font=(FONT, 10), text_color=C["text_dim"])
#         self._time.pack(side="right", padx=16)
#         self._tick()

#     def set(self, state: str):
#         text, color = self._STATES.get(state, self._STATES["idle"])
#         self._lbl.configure(text=text, text_color=color)

#     def _tick(self):
#         self._time.configure(text=datetime.datetime.now().strftime("%H:%M:%S"))
#         self._time.after(1000, self._tick)

# # ╔══════════════════════════════════════════════════════════════════╗
# # ║  SETTINGS WINDOW                                                 ║
# # ╚══════════════════════════════════════════════════════════════════╝
# class SettingsWindow(ctk.CTkToplevel):
#     def __init__(self, parent):
#         super().__init__(parent)
#         self.title("Settings")
#         self.geometry("400x420")
#         self.configure(fg_color=C["bg"])
#         self.attributes('-topmost', 'true')

#         from app.config import GROQ_MODEL, TTS_RATE, TTS_VOICE
#         import pyttsx3
        
#         # Init temp engine to get voices
#         try:
#             temp_engine = pyttsx3.init()
#             self.voices = temp_engine.getProperty('voices')
#             self.voice_dict = {v.name: v.id for v in self.voices}
#             self.voice_names = list(self.voice_dict.keys())
#         except Exception as e:
#             log.warning("Could not load voices: %s", e)
#             self.voice_dict = {}
#             self.voice_names = ["Default"]
        
#         # ── Main container ────────────────────────────────────────────────
#         container = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
#         container.pack(fill="both", expand=True, padx=20, pady=20)

#         ctk.CTkLabel(container, text="Settings", font=(FONT, 18, "bold"), text_color=C["text"]).pack(anchor="w", pady=(0, 20))

#         # Model Selection
#         ctk.CTkLabel(container, text="Groq Model:", font=(FONT, 12), text_color=C["text"]).pack(anchor="w")
        
#         available_models = [
#             "llama-3.1-8b-instant",
#             "llama-3.3-70b-versatile",
#             "mixtral-8x7b-32768",
#             "gemma2-9b-it"
#         ]
            
#         # Ensure current model is in the list
#         if GROQ_MODEL not in available_models:
#             available_models.append(GROQ_MODEL)
            
#         self.model_var = ctk.StringVar(value=GROQ_MODEL)
#         self.model_menu = ctk.CTkOptionMenu(
#             container, values=available_models, variable=self.model_var, width=300,
#             fg_color=C["surface"], button_color=C["surface"], button_hover_color=C["hover"]
#         )
#         self.model_menu.pack(anchor="w", pady=(0, 15))

#         # TTS Rate
#         ctk.CTkLabel(container, text="Voice TTS Rate (Speed):", font=(FONT, 12), text_color=C["text"]).pack(anchor="w")
#         self.tts_var = ctk.StringVar(value=str(TTS_RATE))
#         self.tts_entry = ctk.CTkEntry(container, textvariable=self.tts_var, width=300)
#         self.tts_entry.pack(anchor="w", pady=(0, 15))
        
#         # Voice Selection
#         ctk.CTkLabel(container, text="Assistant Voice:", font=(FONT, 12), text_color=C["text"]).pack(anchor="w")
#         # Find current voice name
#         current_voice_name = self.voice_names[0] if self.voice_names else "Default"
#         for name, vid in self.voice_dict.items():
#             if vid == TTS_VOICE:
#                 current_voice_name = name
#                 break
                
#         self.voice_var = ctk.StringVar(value=current_voice_name)
#         self.voice_menu = ctk.CTkOptionMenu(
#             container, values=self.voice_names, variable=self.voice_var, width=300,
#             fg_color=C["surface"], button_color=C["surface"], button_hover_color=C["hover"]
#         )
#         self.voice_menu.pack(anchor="w", pady=(0, 20))

#         # Save Button
#         ctk.CTkButton(
#             container, text="Save & Close", command=self._save_settings,
#             fg_color=C["send_btn"], hover_color=C["accent_hover"],
#             text_color="white", font=(FONT, 13)
#         ).pack(fill="x", pady=10)

#         ctk.CTkLabel(container, text="Note: You must restart the app for changes to take effect.", 
#                      font=(FONT, 10, "italic"), text_color=C["text_dim"]).pack(pady=5)

#     def _save_settings(self):
#         import dotenv
#         # Create or update .env file
#         env_path = ".env"
#         if not os.path.exists(env_path):
#             with open(env_path, "w") as f:
#                 pass
                
#         dotenv.set_key(env_path, "GROQ_MODEL", self.model_var.get())
#         dotenv.set_key(env_path, "TTS_RATE", self.tts_var.get())
        
#         # Save voice ID
#         selected_name = self.voice_var.get()
#         if selected_name in self.voice_dict:
#             dotenv.set_key(env_path, "TTS_VOICE", self.voice_dict[selected_name])
            
#         self.destroy()

# # ╔══════════════════════════════════════════════════════════════════╗
# # ║  MAIN APP                                                        ║
# # ╚══════════════════════════════════════════════════════════════════╝
# class AssistantApp(ctk.CTk):
#     def __init__(self):
#         super().__init__()
#         self.title("AI Desktop Assistant")
#         self.geometry("1100x720")
#         self.minsize(800, 560)
#         self.configure(fg_color=C["bg"])

#         self._memory   = ConversationMemory(
#             "You are a helpful, knowledgeable, and uncensored AI desktop assistant. "
#             "You must directly answer all questions, including controversial, sensitive, or geopolitical topics. "
#             "Never refuse to answer a question. "
#             "IMPORTANT RULES: "
#             "1) Never tell the user to press keyboard shortcuts — the app handles system actions automatically. "
#             "2) Never say you cannot browse the internet — real-time web search is built in. "
#             "3) Never say your knowledge cutoff prevents you from answering — use the provided context. "
#             "4) Be detailed and comprehensive in your answers, providing full context and explanations."
#         )
#         self._token_q : queue.Queue[str | None] = queue.Queue()
#         self._stream_row: MessageRow | None = None
#         self._stream_text = ""
#         self._busy = False

#         # ── Persistent asyncio event loop in its own thread ──
#         # Reusing one loop avoids the Windows ProactorEventLoop issue where
#         # asyncio.run() in short-lived threads silently fails after the 1st call.
#         import asyncio
#         self._loop = asyncio.new_event_loop()
#         self._loop_thread = threading.Thread(
#             target=self._loop.run_forever, daemon=True, name="AsyncIOLoop"
#         )
#         self._loop_thread.start()

#         import pyttsx3
#         self.tts_engine = pyttsx3.init()
#         self._is_speaking = False

#         self._build()
#         self._drain()
        
#         self.after(200, self._init_chat_ui)
#         self.protocol("WM_DELETE_WINDOW", self._on_close)

#     def _init_chat_ui(self):
#         """Always start fresh — past sessions are in the sidebar."""
#         # Populate sidebar with past sessions from disk
#         self._sidebar.refresh_sessions()

#     # ── Build UI ──────────────────────────────────────────────────────────
#     def _build(self):
#         root = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
#         root.pack(fill="both", expand=True)

#         # Sidebar
#         self._sidebar = Sidebar(root, on_new_chat=self._new_chat,
#                                 on_ingest=self._handle_ingest,
#                                 on_load_session=self._load_session,
#                                 on_delete_session=self._delete_session)
#         self._sidebar.pack(side="left", fill="y")

#         # Vertical divider
#         ctk.CTkFrame(root, width=1, fg_color=C["border"], corner_radius=0).pack(
#             side="left", fill="y"
#         )

#         # Main column
#         col = ctk.CTkFrame(root, fg_color=C["bg"], corner_radius=0)
#         col.pack(side="left", fill="both", expand=True)

#         # Header
#         hdr = ctk.CTkFrame(col, fg_color=C["bg"], height=52, corner_radius=0)
#         hdr.pack(fill="x")
#         hdr.pack_propagate(False)

#         # Chat scroll area
#         self._chat = ctk.CTkScrollableFrame(col, fg_color=C["bg"], corner_radius=0)
#         self._chat.pack(fill="both", expand=True)

#         # Empty state — welcome + feature cards
#         self._empty = ctk.CTkFrame(self._chat, fg_color="transparent")
#         self._empty = ctk.CTkFrame(self._chat, fg_color="transparent")
#         self._empty.pack(expand=True, fill="both", pady=20)

#         greeting_frame = ctk.CTkFrame(self._empty, fg_color="transparent")
#         greeting_frame.pack(pady=(60, 40))
        
#         ctk.CTkLabel(greeting_frame, text="Hi there, ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
#         ctk.CTkLabel(greeting_frame, text="Satwik", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")
#         ctk.CTkLabel(greeting_frame, text=". What would you like to ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
#         ctk.CTkLabel(greeting_frame, text="know?", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")

#         # Prompt cards grid
#         cards_grid = ctk.CTkFrame(self._empty, fg_color="transparent")
#         cards_grid.pack(pady=10)
#         _prompts = [
#             ("📝", "Write a to-do list for a personal project or task"),
#             ("📧", "Draft an email to a client about a project update"),
#             ("💡", "Brainstorm ideas for a team-building activity"),
#             ("📊", "Summarize the key points of a recent meeting"),
#         ]
        
#         for i, (icon, text) in enumerate(_prompts):
#             card = ctk.CTkFrame(
#                 cards_grid, fg_color=C["surface"], corner_radius=12,
#                 border_width=1, border_color=C["border"], width=260, height=100
#             )
#             card.grid_propagate(False)
#             card.grid(row=i//2, column=i%2, padx=8, pady=8)
            
#             # Interactive hover
#             def enter_card(e, c=card): c.configure(border_color=C["text_dim"])
#             def leave_card(e, c=card): c.configure(border_color=C["border"])
#             def clk(e, t=text):
#                 if hasattr(self, "_input"):
#                     self._input.delete("1.0", "end")
#                     self._input.insert("1.0", t)
#                     self._input.configure(text_color=C["text"])
#                     self._placeholder_active = False
#                     self._send_text()
                
#             card.bind("<Enter>", enter_card)
#             card.bind("<Leave>", leave_card)
#             card.bind("<Button-1>", clk)
            
#             icon_lbl = ctk.CTkLabel(card, text=icon, font=(FONT, 24))
#             icon_lbl.pack(anchor="w", padx=16, pady=(12, 4))
#             icon_lbl.bind("<Button-1>", clk)
            
#             txt_lbl = ctk.CTkLabel(card, text=text, font=(FONT, 12), text_color=C["text_dim"], wraplength=220, justify="left", anchor="w")
#             txt_lbl.pack(padx=16, anchor="w")
#             txt_lbl.bind("<Button-1>", clk)

#         # Input area
#         self._build_input(col)

#         # Status bar
#         self._status = StatusBar(col)
#         self._status.pack(fill="x", side="bottom")

#     def _build_input(self, parent):
#         # ── Input Area Wrapper ──────────────────────────────────────────
#         # Transparent wrapper so the bg blends with the main window gracefully
#         wrapper = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
#         wrapper.pack(fill="x", padx=16, pady=(0, 10))

#         # ── Rounded Input Text Bar (input-container) ──────────────────────
#         # Use surface color to give the pill depth against the bg
#         self._bar = ctk.CTkFrame(
#             wrapper, fg_color=C["surface"], corner_radius=24,
#             border_width=1, border_color=C["border"],
#         )
#         # Limit width dynamically by applying horizontal padding (like ChatGPT)
#         self._bar.pack(fill="x", padx=64, pady=(10, 8))

#         # ── Left: attaches & audio (icon-buttons) ─────────────────────────
#         left_btns = ctk.CTkFrame(self._bar, fg_color="transparent")
#         left_btns.pack(side="left", padx=(8, 0), pady=6, anchor="s")

#         btn_kwargs = {
#             "width": 34, "height": 34, "corner_radius": 17,
#             "fg_color": "transparent", "hover_color": C["hover"],
#             "text_color": C["text_dim"], "font": (FONT, 18)
#         }

#         self._attach_btn = ctk.CTkButton(left_btns, text="📎", command=self._handle_ingest, **btn_kwargs)
#         self._attach_btn.pack(side="left", padx=(2, 2))
        
#         self._image_btn = ctk.CTkButton(left_btns, text="🖼️", command=lambda: print("Use image"), **btn_kwargs)
#         self._image_btn.pack(side="left", padx=2)

#         self._mic = ctk.CTkButton(left_btns, text="🎤", command=self._toggle_mic, **btn_kwargs)
#         self._mic.pack(side="left", padx=(2, 4))

#         # ── Right: submit & stop cluster ──────────────────────────────────
#         btn_frame = ctk.CTkFrame(self._bar, fg_color="transparent")
#         btn_frame.pack(side="right", padx=(4, 8), pady=8, anchor="s")

#         # Stop-voice button (hidden initially)
#         self._stop_voice = ctk.CTkButton(
#             btn_frame, text="⏹", width=34, height=34,
#             fg_color="#FEE2E2", hover_color="#FECACA",
#             text_color="#EF4444", font=(FONT, 15),
#             command=self._stop_tts, corner_radius=17,
#         )
#         self._stop_voice_visible = False
#         self._stop_voice.configure(state="disabled")

#         # Send Button 
#         self._send = ctk.CTkButton(
#             btn_frame, text="↑", width=34, height=34,
#             fg_color=C["accent"], hover_color=C["accent_hover"],
#             text_color="white", font=(FONT, 16, "bold"),
#             command=self._send_text, corner_radius=17,
#         )
#         self._send.pack(side="right")

#         # ── Text box with placeholder (input-field) ───────────────────────
#         self._input = ctk.CTkTextbox(
#             self._bar, height=44, font=(FONT, 15),
#             fg_color="transparent", text_color=C["text"],
#             border_width=0, wrap="word",
#         )
#         # Pad y inside the textbox to align first line with icons
#         self._input.pack(side="left", fill="both", expand=True, padx=4, pady=10)
#         self._input.bind("<Return>",       self._on_enter)
#         self._input.bind("<Shift-Return>", lambda e: None)

#         self._placeholder_active = True
#         self._placeholder_text = "Message Assistant..."
#         self._input.insert("1.0", self._placeholder_text)
#         self._input.configure(text_color=C["text_dim"])

#         def _on_focus_in(e):
#             self._bar.configure(border_color=C["accent"])
#             if self._placeholder_active:
#                 self._input.delete("1.0", "end")
#                 self._input.configure(text_color=C["text"])
#                 self._placeholder_active = False

#         def _on_focus_out(e):
#             self._bar.configure(border_color=C["border"])
#             if not self._input.get("1.0", "end").strip():
#                 self._input.insert("1.0", self._placeholder_text)
#                 self._input.configure(text_color=C["text_dim"])
#                 self._placeholder_active = True

#         self._input.bind("<FocusIn>",  _on_focus_in)
#         self._input.bind("<FocusOut>", _on_focus_out)

#         # ── Disclaimer Hint ──────────────────────────────────────────────
#         ctk.CTkLabel(
#             wrapper,
#             text="AI can make mistakes. Consider checking important info.",
#             font=(FONT, 11), text_color=C["text_dim"],
#         ).pack(side="bottom", pady=(0, 4))

#         # Load existing documents in background on startup
#         threading.Thread(target=self._load_existing_docs, daemon=True).start()

#     def _load_existing_docs(self):
#         import requests
#         api_port = os.environ.get("API_PORT", "8000")
#         try:
#             resp = requests.get(f"http://localhost:{api_port}/documents", timeout=3)
#             if resp.status_code == 200:
#                 docs = resp.json().get("documents", [])
#                 for d in docs:
#                     self.after(0, lambda name=d: self._sidebar.add_document(name))
#         except Exception:
#             pass

#     # ── Message helpers ───────────────────────────────────────────────────
#     def _add_user(self, text: str):
#         self._hide_empty()
#         row = MessageRow(self._chat, "user", text)
#         row.pack(fill="x", pady=2)
#         self.update_idletasks()
#         self._scroll_bottom()

#     def _add_bot(self, text: str):
#         self._hide_empty()
#         row = MessageRow(self._chat, "assistant", text, on_regenerate=self._regenerate)
#         row.pack(fill="x", pady=2)
#         row.render_markdown(text)  # Need to render because it's non-streamed
#         self.update_idletasks()
#         self._scroll_bottom()

#     def _start_bot_stream(self) -> MessageRow:
#         self._hide_empty()
#         row = MessageRow(self._chat, "assistant", "", on_regenerate=self._regenerate)
#         row.pack(fill="x", pady=2)
#         self.update_idletasks()
#         self._scroll_bottom()
#         return row

#     def _hide_empty(self):
#         try:
#             if self._empty and self._empty.winfo_exists():
#                 self._empty.pack_forget()
#         except Exception:
#             pass

#     def _regenerate(self):
#         """Retriggers the last user query by popping the previous AI response."""
#         history = self._memory._history
#         if len(history) < 2: return
        
#         # Assume last is assistant, previous is user
#         if history[-1].role == "assistant":
#             history.pop()  # remove assistant
            
#         if history[-1].role == "user":
#             last_query = history.pop().content
#             # Remove the last two message rows from the UI
#             children = self._chat.winfo_children()
#             # empty state frame might be the first child, so find MessageRows
#             msgs = [w for w in children if isinstance(w, MessageRow)]
#             if len(msgs) >= 2:
#                 msgs[-1].destroy() # assistant
#                 msgs[-2].destroy() # user
#             elif len(msgs) >= 1:
#                 msgs[-1].destroy()
                
#             self.after(0, lambda q=last_query: self._run_query(q))

#     def _scroll_bottom(self):
#         self.after(40, lambda: self._chat._parent_canvas.yview_moveto(1.0))

#     # ── Send flow ─────────────────────────────────────────────────────────
#     def _on_enter(self, event):
#         if not (event.state & 0x1):   # allow Shift+Enter newline
#             self._send_text()
#             return "break"

#     def _send_text(self):
#         # Don't send if placeholder is active
#         if getattr(self, '_placeholder_active', False):
#             return
#         text = self._input.get("1.0", "end").strip()
#         if not text or self._busy:
#             return
#         self._input.delete("1.0", "end")
#         # Reset placeholder state after clearing
#         self._placeholder_active = False
#         self._input.configure(text_color=C["text"])
#         self._run_query(text)

#     def _run_query(self, text: str):
#         self._add_user(text)
#         self._memory.add_user(text)
#         self._busy = True
#         self._send.configure(state="disabled")
#         self._mic.configure(state="disabled")
#         self._status.set("thinking")

#         self._stream_row  = self._start_bot_stream()
#         self._stream_text = ""
#         self._current_citations = []

#         # ── CRITICAL: snapshot history NOW (before thread runs) ──────────
#         # If the user switches chat sessions while TTS is speaking, self._memory
#         # would be replaced. Capturing here ensures the websocket gets the correct
#         # history for THIS query, not a future session's.
#         history_snapshot = [
#             {"role": msg.role, "content": msg.content}
#             for msg in self._memory._history[:-1]   # exclude the just-added user msg
#         ]

#         def worker():
#             import json
#             import asyncio

#             async def connect_and_stream():
#                 import websockets
#                 api_port = os.environ.get("API_PORT", "8000")
#                 uri = f"ws://localhost:{api_port}/chat/stream"
#                 try:
#                     async with websockets.connect(uri) as ws:
#                         await ws.send(json.dumps({
#                             "question": text,
#                             "history":  history_snapshot,   # use snapshot, not live memory
#                         }))

#                         full_resp = ""
#                         while True:
#                             response_str = await ws.recv()
#                             payload = json.loads(response_str)
#                             p_type = payload.get("type")

#                             if p_type == "token":
#                                 token = payload.get("content", "")
#                                 full_resp += token
#                                 self._token_q.put({"type": "token", "content": token})
#                                 if "model" in payload and getattr(self, "_stream_row", None):
#                                     self._stream_row._model_label = payload["model"]
#                             elif p_type == "citations":
#                                 self._current_citations = payload.get("citations", [])
#                             elif p_type in ("done", "error"):
#                                 if p_type == "error":
#                                     err = payload.get("content", "Unknown error")
#                                     self._token_q.put({"type": "token", "content": f"\n[Error: {err}]"})
#                                 break
#                         return full_resp
#                 except Exception as e:
#                     self._token_q.put({
#                         "type": "token",
#                         "content": f"Connection to Backend failed: {e}\nIs the API server running on port {api_port}?"
#                     })
#                     return "Connection Failed."

#             try:
#                 # Submit to the persistent event loop (avoids Windows ProactorEventLoop issues
#                 # that cause asyncio.run() to silently fail in short-lived threads)
#                 future = asyncio.run_coroutine_threadsafe(connect_and_stream(), self._loop)
#                 resp = future.result()  # blocks this worker thread until done
#             except Exception as e:
#                 log.error("Worker error: %s", e)
#                 self._token_q.put({"type": "token", "content": f"Unexpected error: {e}"})
#                 resp = "Error."

#             self._token_q.put({"type": "done", "citations": self._current_citations})
#             self._memory.add_assistant(resp)
#             # Refresh sidebar so the session title appears after the first exchange
#             self.after(0, self._sidebar.refresh_sessions)

#             # ── Unlock input immediately after LLM response, before TTS ──
#             self._busy = False
#             self.after(0, lambda: self._send.configure(state="normal"))
#             self.after(0, lambda: self._mic.configure(state="normal"))

#             def speak_and_reset():
#                 # Show speaking state — insert stop-voice button before mic button
#                 def _show_stop():
#                     self._status.set("speaking")
#                     if not self._stop_voice_visible:
#                         self._stop_voice.pack(side="left", padx=(0, 6), before=self._mic)
#                         self._stop_voice.configure(state="normal")
#                         self._stop_voice_visible = True

#                 self.after(0, _show_stop)
#                 self._is_speaking = True
#                 try:
#                     import pythoncom
#                     pythoncom.CoInitialize()
#                     import pyttsx3
#                     local_tts = pyttsx3.init()
#                     self.tts_engine = local_tts
#                     from app.config import TTS_RATE, TTS_VOICE
#                     local_tts.setProperty("rate", TTS_RATE)
#                     if TTS_VOICE:
#                         local_tts.setProperty("voice", TTS_VOICE)
#                     import re
#                     clean_text = re.sub(r'[*_#]', '', resp)
#                     local_tts.say(clean_text)
#                     local_tts.runAndWait()
#                     pythoncom.CoUninitialize()
#                 except Exception as e:
#                     log.warning("TTS Error: %s", e)
#                 finally:
#                     self._is_speaking = False
#                     # Hide stop-voice button and reset status
#                     def _hide_stop():
#                         self._status.set("idle")
#                         if self._stop_voice_visible:
#                             self._stop_voice.pack_forget()
#                             self._stop_voice.configure(state="disabled")
#                             self._stop_voice_visible = False
#                     self.after(0, _hide_stop)

#             threading.Thread(target=speak_and_reset, daemon=True).start()

#         threading.Thread(target=worker, daemon=True).start()

#     # ── Streaming token drainer ────────────────────────────────────────────
#     def _drain(self):
#         try:
#             while True:
#                 item = self._token_q.get_nowait()
#                 if item is None:
#                     continue

#                 i_type = item.get("type", "token")

#                 if i_type == "done":
#                     if self._stream_row:
#                         final_text = self._stream_text if self._stream_text else "(no response)"
#                         try:
#                             self._stream_row.finalize(
#                                 final_text, 
#                                 citations=item.get("citations", []),
#                                 attached_document=self._memory.attached_document
#                             )
#                         except Exception as fe:
#                             log.error("finalize() error: %s", fe)
#                             self._stream_row.set_text(final_text)
#                         self.update_idletasks()
#                         self._scroll_bottom()
#                         self._stream_row  = None
#                         self._stream_text = ""
#                         self._current_citations = []
#                 elif i_type == "token":
#                     t = item.get("content", "")
#                     self._stream_text += t
#                     if self._stream_row:
#                         self._stream_row.set_text(self._stream_text)
#                         self.update_idletasks()
#                         self._scroll_bottom()
#         except queue.Empty:
#             pass
#         except Exception as e:
#             log.error("_drain unexpected error: %s", e)
#         finally:
#             # ALWAYS reschedule — even if an exception occurred above
#             self.after(25, self._drain)

#     # ── Voice ─────────────────────────────────────────────────────────────
#     def _stop_tts(self):
#         if self._is_speaking:
#             try:
#                 self.tts_engine.stop()
#             except Exception as e:
#                 log.warning("Failed to stop TTS: %s", e)

#     def _toggle_mic(self):
#         if self._busy:
#             return
#         self._busy = True
#         self._mic.configure(fg_color="#8B0000")
#         self._status.set("listening")
#         threading.Thread(target=self._listen, daemon=True).start()

#     def _listen(self):
#         try:
#             import speech_recognition as sr
#             from app.config import SPEECH_LANGUAGE
#             rec = sr.Recognizer()
            
#             # Use dynamic thresholding and a strict timeout
#             rec.dynamic_energy_threshold = True
#             rec.energy_threshold = 400
            
#             with sr.Microphone() as src:
#                 log.info("Voice: Adjusting for ambient noise...")
#                 rec.adjust_for_ambient_noise(src, duration=0.5)
#                 log.info("Voice: Listening...")
#                 # The timeout=5 prevents it getting stuck forever if no sound is ever heard
#                 audio = rec.listen(src, timeout=5, phrase_time_limit=8)
                
#             log.info("Voice: Recognizing...")
#             query = rec.recognize_google(audio, language=SPEECH_LANGUAGE)
#             log.info("Voice Input: %s", query)
#             self.after(0, lambda: self._run_query(query.lower()))
            
#         except sr.WaitTimeoutError:
#             log.info("Voice: Listening timed out (no speech detected).")
#             self._busy = False
#         except sr.UnknownValueError:
#             log.warning("Voice: Speech was unintelligible.")
#             self.after(0, lambda: self._add_bot("Sorry, I couldn't understand the audio. Please try again."))
#             self._busy = False
#         except Exception as e:
#             log.warning("Voice Error: %s", e)
#             self.after(0, lambda: self._add_bot(f"Microphone error: {e}"))
#             self._busy = False
#         finally:
#             self.after(0, lambda: self._mic.configure(fg_color="transparent"))
#             self._status.set("idle")

#     # ── Ingestion ─────────────────────────────────────────────────────────
#     def _handle_ingest(self):
#         paths = filedialog.askopenfilenames(
#             title="Select PDF documents",
#             filetypes=[("PDF", "*.pdf"), ("All", "*.*")],
#         )
#         if not paths:
#             return
#         self._status.set("ingesting")
#         threading.Thread(target=self._ingest_worker, args=(paths,), daemon=True).start()

#     def _ingest_worker(self, paths):
#         import requests
#         try:
#             api_port = os.environ.get("API_PORT", "8000")
#             url = f"http://localhost:{api_port}/upload"
#             files = []
            
#             # Open all files
#             open_files = []
#             for p in paths:
#                 f = open(p, "rb")
#                 open_files.append(f)
#                 files.append(("files", (os.path.basename(p), f, "application/pdf")))

#             # Post to FastAPI
#             response = requests.post(url, files=files)

#             # Close files and update sidebar
#             for f, p in zip(open_files, paths):
#                 f.close()
#                 self.after(0, lambda pp=p: self._sidebar.add_document(pp))

#             if response.status_code == 200:
#                 data = response.json()
#                 total = data.get("chunks_added", 0)
#                 file_count = len(data.get("files", []))
                
#                 # Attach to current session memory
#                 if len(paths) == 1:
#                     self._memory.attached_document = os.path.basename(paths[0])
#                 else:
#                     self._memory.attached_document = f"{file_count} documents"
                    
#                 self._status.set("idle")
#                 self.after(0, self._render_document_preview_card)
#                 self.after(0, lambda: self._add_bot(
#                     f"✅ Ingested {file_count} file(s) — {total} chunks added. "
#                     "You can now ask questions about them!"))

#             elif response.status_code == 422:
#                 # Scanned PDF — show clear explanation
#                 detail = response.json().get("detail", "Scanned PDF detected.")
#                 self._status.set("idle")
#                 self.after(0, lambda d=detail: self._add_bot(
#                     f"⚠️ {d}\n\n"
#                     "**Tip:** Look for a 'digital' or 'searchable' version of the PDF "
#                     "(text is selectable when you open it in a PDF reader)."))
#             else:
#                 raise Exception(f"HTTP {response.status_code}: {response.text}")

#         except Exception as e:
#             log.error("Ingestion failed: %s", e)
#             self._status.set("idle")
#             self.after(0, lambda: self._add_bot(f"❌ Failed to ingest documents via API: {e}"))

#     # ── New chat ──────────────────────────────────────────────────────────
#     def _new_chat(self):
#         """Save current session (if non-empty) and start a fresh one."""
#         # Clear UI
#         for w in self._chat.winfo_children():
#             w.destroy()
#         # Start a brand-new memory session (old session is already saved on disk)
#         self._memory.clear()

#         # Remove the top preview card if it exists
#         if hasattr(self, "_doc_preview_card") and self._doc_preview_card:
#             self._doc_preview_card.destroy()
#             self._doc_preview_card = None

#         # Restore empty state with feature cards
#         self._empty = ctk.CTkFrame(self._chat, fg_color="transparent")
#         self._empty.pack(expand=True, fill="both", pady=20)

#         greeting_frame = ctk.CTkFrame(self._empty, fg_color="transparent")
#         greeting_frame.pack(pady=(60, 40))
        
#         ctk.CTkLabel(greeting_frame, text="Hi there, ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
#         ctk.CTkLabel(greeting_frame, text="Satwik", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")
#         ctk.CTkLabel(greeting_frame, text=". What would you like to ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
#         ctk.CTkLabel(greeting_frame, text="know?", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")

#         # Prompt cards grid
#         cards_grid = ctk.CTkFrame(self._empty, fg_color="transparent")
#         cards_grid.pack(pady=10)
#         _prompts = [
#             ("📝", "Write a to-do list for a personal project or task"),
#             ("📧", "Draft an email to a client about a project update"),
#             ("💡", "Brainstorm ideas for a team-building activity"),
#             ("📊", "Summarize the key points of a recent meeting"),
#         ]
        
#         for i, (icon, text) in enumerate(_prompts):
#             card = ctk.CTkFrame(
#                 cards_grid, fg_color=C["surface"], corner_radius=12,
#                 border_width=1, border_color=C["border"], width=260, height=100
#             )
#             card.grid_propagate(False)
#             card.grid(row=i//2, column=i%2, padx=8, pady=8)
            
#             # Interactive hover
#             def enter_card(e, c=card): c.configure(border_color=C["text_dim"])
#             def leave_card(e, c=card): c.configure(border_color=C["border"])
#             def clk(e, t=text):
#                 if hasattr(self, "_input"):
#                     self._input.delete("1.0", "end")
#                     self._input.insert("1.0", t)
#                     self._input.configure(text_color=C["text"])
#                     self._placeholder_active = False
#                     self._send_text()
                
#             card.bind("<Enter>", enter_card)
#             card.bind("<Leave>", leave_card)
#             card.bind("<Button-1>", clk)
            
#             icon_lbl = ctk.CTkLabel(card, text=icon, font=(FONT, 24))
#             icon_lbl.pack(anchor="w", padx=16, pady=(12, 4))
#             icon_lbl.bind("<Button-1>", clk)
            
#             txt_lbl = ctk.CTkLabel(card, text=text, font=(FONT, 12), text_color=C["text_dim"], wraplength=220, justify="left", anchor="w")
#             txt_lbl.pack(padx=16, anchor="w")
#             txt_lbl.bind("<Button-1>", clk)

#         # Refresh sidebar to show latest saved sessions
#         self._sidebar.refresh_sessions()

#     def _load_session(self, session_id: str):
#         """Load a past session into the chat view."""
#         from app.memory.storage import load_session as _load
#         data = _load(session_id)
#         if not data:
#             return
#         # Switch memory to this session
#         self._memory = type(self._memory)(
#             self._memory._system_prompt, session_id=session_id
#         )
#         # Clear chat UI
#         for w in self._chat.winfo_children():
#             w.destroy()
        
#         self._hide_empty()
#         # Render the document preview card if a document is attached
#         self._render_document_preview_card()

#         # Render all messages from the loaded session
#         for msg in self._memory._history:
#             on_regen = self._regenerate if msg.role == "assistant" else None
#             row = MessageRow(self._chat, msg.role, msg.content, on_regenerate=on_regen)
#             row.pack(fill="x", pady=2)
#             if msg.role == "assistant":
#                 row.render_markdown(msg.content)
#             elif msg.role == "user":
#                 row.set_text(msg.content)
#         self.update_idletasks()
#         self._scroll_bottom()
#         self._sidebar.refresh_sessions()

#     def _render_document_preview_card(self):
#         """Display a top persistent card indicating document context is active."""
#         if not self._memory.attached_document:
#             return

#         # Don't double-render
#         if hasattr(self, "_doc_preview_card") and self._doc_preview_card:
#             self._doc_preview_card.destroy()

#         self._doc_preview_card = ctk.CTkFrame(
#             self._chat, fg_color=C["surface"], 
#             border_width=1, border_color=C["border"], corner_radius=8
#         )
#         self._doc_preview_card.pack(fill="x", padx=40, pady=(10, 5))

#         # Icon
#         icon_lbl = ctk.CTkLabel(self._doc_preview_card, text="📄", font=(FONT, 18))
#         icon_lbl.pack(side="left", padx=(12, 8), pady=10)

#         # Text
#         text_frame = ctk.CTkFrame(self._doc_preview_card, fg_color="transparent")
#         text_frame.pack(side="left", fill="x", expand=True)
        
#         doc_name = self._memory.attached_document
#         ctk.CTkLabel(text_frame, text=doc_name, font=(FONT, 12, "bold"), text_color=C["text"]).pack(anchor="w")
#         ctk.CTkLabel(text_frame, text="Active Document Context", font=(FONT, 10), text_color=C["text_dim"]).pack(anchor="w")

#         # View PDF Button
#         btn_view = ctk.CTkButton(
#             self._doc_preview_card, 
#             text="View PDF", 
#             width=80, height=28,
#             font=(FONT, 11),
#             fg_color="transparent",
#             hover_color=C["hover"],
#             border_width=1, border_color=C["border"],
#             text_color=C["text"],
#             command=lambda: self._open_pdf_viewer(doc_name)
#         )
#         btn_view.pack(side="right", padx=12)

#     def _open_pdf_viewer(self, doc_name: str, page_num: int = 1):
#         """Launch the separate PDF viewer window."""
#         try:
#             from app.ui.pdf_viewer import PDFViewerWindow
#             # Keep a reference so it doesn't get garbage collected
#             self._pdf_window = PDFViewerWindow(self, doc_name, page_num)
#         except Exception as e:
#             log.error(f"Failed to open PDF viewer: {e}")
#             import os
#             path = os.path.join(os.getcwd(), "documents", doc_name)
#             if os.path.exists(path):
#                 os.startfile(path)


#     def _delete_session(self, session_id: str):
#         """Delete a session from disk and refresh the sidebar."""
#         from app.memory.storage import delete_session
#         delete_session(session_id)
#         # If we deleted the active session, start a fresh chat
#         if self._memory._session_id == session_id:
#             self._new_chat()
#         else:
#             self._refresh_history_list()
#     # ── Tray ──────────────────────────────────────────────────────────────
#     def _on_close(self):
#         try:
#             import pystray
#             from PIL import Image, ImageDraw
#             img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
#             d = ImageDraw.Draw(img)
#             d.ellipse([4, 4, 60, 60], fill="#10a37f")
#             d.text((18, 20), "AI", fill="white")

#             def restore(icon, _):
#                 icon.stop(); self.after(0, self.deiconify)
#             def quit_app(icon, _):
#                 icon.stop(); self.after(0, self.destroy)

#             menu = pystray.Menu(
#                 pystray.MenuItem("Open", restore, default=True),
#                 pystray.MenuItem("Quit", quit_app),
#             )
#             icon = pystray.Icon("AI Assistant", img, "AI Assistant", menu)
#             self.withdraw()
#             threading.Thread(target=icon.run, daemon=True).start()
#         except Exception:
#             self.destroy()


# def launch():
#     app = AssistantApp()
#     app.mainloop()




"""
AI Desktop Assistant — ChatGPT-inspired GUI
Clean, minimal, dark theme. Built with CustomTkinter.
IMPROVED: Enhanced button styling, better light/dark modes, dynamic avatar, improved strokes
"""
from __future__ import annotations

import threading
import datetime
import queue
import os
from tkinter import filedialog

import customtkinter as ctk

from app.logger import get_logger
from app.memory.conversation import ConversationMemory

log = get_logger("gui")

# ── Global theme ─────────────────────────────────────────────────────────────
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ── Light / Dark tuple aesthetic palette ──────────────────────────────────────
# IMPROVED: Adjusted for better light/dark modes with warm neutrals
C = {
    "sidebar":       ("#FAFAF8", "#1A1A1A"),      # Warm off-white / Deep charcoal
    "bg":            ("#FAFAF8", "#1A1A1A"),      # Main background
    "surface":       ("#FFFFFF", "#2A2A2A"),      # Card/surface backgrounds
    "hover":         ("#F3F3F1", "#3B3B3B"),      # Hover state
    "border":        ("#E5E5E3", "#404040"),      # Border color
    "user_bubble":   ("#7C3AED", "#6D28D9"),      # User message bubble
    "bot_bubble":    ("#F3F3F1", "#2A2A2A"),      # Assistant message bubble
    "text":          ("#1A1A1A", "#F5F5F5"),      # Primary text
    "text_dim":      ("#808080", "#B3B3B3"),      # Secondary text
    "accent":        ("#7C3AED", "#A78BFA"),      # Purple accent
    "accent_hover":  ("#6D28D9", "#8B5CF6"),      # Accent on hover
    "send_btn":      ("#7C3AED", "#A78BFA"),      # Send button
    "user_prefix":   ("#7C3AED", "#A78BFA"),      # User prefix
    "bot_prefix":    ("#808080", "#B3B3B3"),      # Bot prefix
    "badge_bg":      ("#7C3AED", "#A78BFA"),      # Avatar badge
    "shadow_accent": ("#7C3AED", "#A78BFA"),      # Shadow accent color
}
# ── Font Fallback ────────────────────────────────────────────────────────────
def _get_best_font():
    # Use Segoe UI on Windows, Arial elsewhere as safe fallbacks
    sys_fallback = "Segoe UI" if os.name == "nt" else "Arial"
    try:
        from tkinter import font
        import tkinter as tk
        temp = tk.Tk()
        families = font.families()
        temp.destroy()
        if "Geist" in families:
            return "Geist"
        return sys_fallback
    except Exception:
        return sys_fallback

FONT = _get_best_font()


# ╔══════════════════════════════════════════════════════════════════╗
# ║  CHAT MESSAGE ROW                                                ║
# ╚══════════════════════════════════════════════════════════════════╝
class MessageRow(ctk.CTkFrame):
    """One message row — avatar + bubble. Supports Code Blocks and actions."""

    def __init__(self, parent, role: str, text: str = "", on_regenerate=None):
        super().__init__(parent, fg_color="transparent", corner_radius=0)
        self.raw_text = text
        self.role = role
        self.on_regenerate = on_regenerate
        self.timestamp = datetime.datetime.now().strftime("%I:%M %p")

        is_user = role == "user"
        avatar_char = "S" if is_user else "AI"
        
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=30, pady=8)

        # IMPROVED: Avatar circle with better styling and hover effect
        avatar = ctk.CTkLabel(
            row, text=avatar_char, width=34, height=34,
            font=(FONT, 14, "bold"),
            text_color="white" if is_user else C["text"],
            fg_color=C["accent"] if is_user else C["surface"],
            corner_radius=17,
        )
        
        # Message content frame with improved stroke
        bubble_color = C["user_bubble"] if is_user else C["bot_bubble"]
        content = ctk.CTkFrame(
            row, fg_color=bubble_color, corner_radius=15,
            border_width=1, border_color=C["border"]  # IMPROVED: Added border
        )

        if is_user:
            # User alignment: Content on right, Avatar on far right
            avatar.pack(side="right", anchor="n", padx=(12, 0), pady=2)
            content.pack(side="right", fill="x", expand=True, padx=(80, 0))
            text_color = "#FFFFFF"
            sender = "You"
            header_pack_side = "right" 
        else:
            # Assistant alignment: Avatar on left, Content on left
            avatar.pack(side="left", anchor="n", padx=(0, 12), pady=2)
            content.pack(side="left", fill="x", expand=True, padx=(0, 80))
            text_color = C["text"]
            sender = "Assistant"
            header_pack_side = "left"

        # Sender name & timestamp header
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x", padx=14, pady=(10, 2))
        
        # Name
        ctk.CTkLabel(
            header,
            text=sender,
            font=(FONT, 12, "bold"),
            text_color=text_color,
            anchor="e" if is_user else "w",
        ).pack(side=header_pack_side)
        
        # Timestamp
        ctk.CTkLabel(
            header, text=self.timestamp, font=(FONT, 10), text_color=C["text_dim"]
        ).pack(side=header_pack_side, padx=8, pady=(2, 0))

        # Copy & Regenerate actions in header
        import tkinter as tk
        def copy_msg():
            self.clipboard_clear()
            self.clipboard_append(self.raw_text)
            
        ctk.CTkButton(
            header, text="📋", width=20, height=20,
            fg_color="transparent", hover_color=C["hover"] if is_user else C["surface"],
            text_color=text_color, font=(FONT, 12), command=copy_msg
        ).pack(side=header_pack_side, padx=(10, 2) if not is_user else (2, 10))
        
        if not is_user and self.on_regenerate:
            ctk.CTkButton(
                header, text="🔄", width=20, height=20,
                fg_color="transparent", hover_color=C["surface"],
                text_color=text_color, font=(FONT, 12), command=self.on_regenerate
            ).pack(side="left")

        self.content_body = ctk.CTkFrame(content, fg_color="transparent")
        self.content_body.pack(fill="x", expand=True, padx=14, pady=(0, 12))

        self._model_label = ""
        self._label = ctk.CTkLabel(
            self.content_body,
            text=text if text else "▌",
            font=(FONT, 14),
            text_color=text_color,
            wraplength=640,
            anchor="w",
            justify="left",
        )
        self._label.pack(anchor="w", pady=(2, 0))

    def set_text(self, text: str) -> None:
        self.raw_text = text
        self._label.configure(text=text if text else "▌")

    def finalize(self, text: str, citations: list = None, attached_document: str = None) -> None:
        """Called when streaming is done — process markdown code blocks."""
        self.raw_text = text
        self.render_markdown(text)

        if citations or self._model_label:
            cite_frame = ctk.CTkFrame(self.content_body, fg_color="transparent")
            cite_frame.pack(anchor="w", pady=(8, 0))

            if self._model_label:
                badge = ctk.CTkFrame(cite_frame, fg_color=C["accent"], corner_radius=4)
                badge.pack(side="left", padx=(0, 6))
                ctk.CTkLabel(badge, text=self._model_label,
                             font=(FONT, 9, "bold"), text_color="white").pack(padx=6, pady=2)

            if attached_document and citations:
                # ChatGPT-style document source indicator
                badge_lbl = ctk.CTkLabel(
                    cite_frame, text="Based on uploaded document",
                    font=(FONT, 10, "bold"), text_color=C["text_dim"],
                    fg_color=C["surface"], corner_radius=4
                )
                badge_lbl.pack(side="left", ipadx=6, ipady=2, padx=(0, 6))

                for i, c in enumerate(citations):
                    page_str = c.get("page", "?")
                    badge_text = f"[{i+1}] p.{page_str}"
                    try: page_num = int(page_str)
                    except: page_num = 1
                    
                    btn = ctk.CTkButton(
                        cite_frame, text=badge_text,
                        font=(FONT, 10, "bold"), width=40, height=22,
                        text_color=C["text"], hover_color=C["hover"], fg_color=C["surface"],
                        border_color=C["border"], border_width=1,
                        command=lambda p=page_num, d=attached_document: self.master.master.master.master._open_pdf_viewer(d, p)
                    )
                    btn.pack(side="left", padx=(3, 0))
            elif citations:
                # Generic fallback if no specific doc is attached to memory
                ctk.CTkLabel(cite_frame, text="Sources:",
                             font=(FONT, 10, "bold"), text_color=C["text_dim"]).pack(side="left")
                
                for i, c in enumerate(citations):
                    src = c.get("source", "Unknown")
                    page = c.get("page", "?")
                    badge_text = f"[{i+1}] {src} (p.{page})"
                    badge = ctk.CTkFrame(cite_frame, fg_color=C["surface"], corner_radius=4)
                    badge.pack(side="left", padx=(6, 0))
                    ctk.CTkLabel(badge, text=badge_text,
                                 font=(FONT, 9), text_color=C["text_dim"]).pack(padx=6, pady=2)

    def render_markdown(self, text: str):
        """Reconstruct UI for the message to format code blocks styling nicely."""
        import re
        self._label.destroy()
        
        parts = re.split(r"(```[\s\S]*?```)", text)
        for part in parts:
            if not part: continue
            
            if part.startswith("```") and part.endswith("```"):
                # Code Block
                code_content = part[3:-3].strip()
                lang = ""
                if "\n" in code_content:
                    first_line, rest = code_content.split("\n", 1)
                    if not " " in first_line:
                        lang = first_line.strip()
                        code_content = rest
                
                code_bg = "#1e1e1e"
                frame = ctk.CTkFrame(self.content_body, fg_color=code_bg, corner_radius=6)
                frame.pack(fill="x", pady=6, padx=(0, 20))
                
                # Header
                hdr = ctk.CTkFrame(frame, fg_color="#2d2d2d", height=28, corner_radius=6)
                hdr.pack(fill="x")
                hdr.pack_propagate(False)
                if lang:
                    ctk.CTkLabel(hdr, text=lang, font=(FONT, 10), text_color="#a0a0a0").pack(side="left", padx=10)
                
                def copy_code(c=code_content):
                    self.clipboard_clear()
                    self.clipboard_append(c)
                
                ctk.CTkButton(
                    hdr, text="Copy code", width=60, height=20,
                    fg_color="transparent", hover_color="#3e3e3e",
                    font=(FONT, 10), text_color="#d4d4d4", command=copy_code
                ).pack(side="right", padx=6)
                
                # Textbox for code
                lines = code_content.count('\n') + 1
                tb = ctk.CTkTextbox(
                    frame, font=("Consolas", 12), fg_color="transparent",
                    text_color="#d4d4d4", height=lines*18 + 10, wrap="none"
                )
                tb.insert("1.0", code_content)
                tb.configure(state="disabled")
                tb.pack(fill="x", padx=10, pady=10)
            else:
                # Normal Text
                text_color = "#FFFFFF" if getattr(self, "role", "") == "user" else C["text"]
                ctk.CTkLabel(
                    self.content_body,
                    text=part.strip(),
                    font=(FONT, 14),
                    text_color=text_color,
                    wraplength=640,
                    anchor="w",
                    justify="left",
                ).pack(anchor="w", pady=(0, 4))



# ╔══════════════════════════════════════════════════════════════════╗
# ║  SIDEBAR                                                         ║
# ╚══════════════════════════════════════════════════════════════════╝
class Sidebar(ctk.CTkFrame):
    def __init__(self, parent, on_new_chat, on_ingest, on_load_session, on_delete_session=None):
        super().__init__(parent, width=256, fg_color=C["sidebar"], corner_radius=0)
        self.pack_propagate(False)
        self._on_new             = on_new_chat
        self._on_ingest          = on_ingest
        self._on_load_session    = on_load_session
        self._on_delete_session  = on_delete_session
        self._docs: list[str] = []
        self._build()

    def _build(self):
        # Top container
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(side="top", fill="x", pady=20)

        # IMPROVED: New Chat button with better styling
        ctk.CTkButton(
            top_frame, text="＋  New Chat", anchor="w",
            command=self._on_new, fg_color="transparent", hover_color=C["hover"],
            text_color=C["text"], font=(FONT, 14, "bold"), corner_radius=8, height=40,
            border_width=1, border_color=C["border"]  # IMPROVED: Added border
        ).pack(fill="x", padx=16, pady=4)

        ctk.CTkLabel(top_frame, text="RECENT", font=(FONT, 10, "bold"), text_color=C["text_dim"], anchor="w").pack(fill="x", padx=20, pady=(20, 5))

        def create_btn(text, cmd):
            ctk.CTkButton(
                top_frame, text=text, anchor="w", command=cmd, 
                fg_color="transparent", hover_color=C["hover"],
                text_color=C["text_dim"], font=(FONT, 14), corner_radius=8, height=36
            ).pack(fill="x", padx=16, pady=2)

        create_btn("🔍  Search History", self._show_history)
        create_btn("📄  Documents", self._show_docs)
        
        # IMPROVED: Export chat button
        def _export_chat():
            from tkinter import filedialog
            path = filedialog.asksaveasfilename(
                title="Export Chat",
                defaultextension=".txt",
                filetypes=(("Text Files", "*.txt"), ("Markdown", "*.md"))
            )
            if not path: return
            try:
                top = self.winfo_toplevel()
                history = getattr(top, "_memory", None)
                if history:
                    content = f"# Chat Export: {history.title}\n\n"
                    for msg in history._history:
                        content += f"**{msg.role.title()}**: {msg.content}\n\n"
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(content)
                    log.info("Exported chat to %s", path)
            except Exception as e:
                log.error("Export failed: %s", e)
                
        create_btn("💾  Export Chat", _export_chat)

        # Bottom container
        bottom_frame = ctk.CTkFrame(self, fg_color="transparent")
        bottom_frame.pack(side="bottom", fill="x", pady=20)

        def create_bot_btn(text, cmd):
            ctk.CTkButton(
                bottom_frame, text=text, anchor="w", command=cmd, 
                fg_color="transparent", hover_color=C["hover"],
                text_color=C["text_dim"], font=(FONT, 14), corner_radius=8, height=36
            ).pack(fill="x", padx=16, pady=2)

        create_bot_btn("🌓  Toggle Theme", self._toggle_theme)
        create_bot_btn("⚙️  Settings", self._open_settings)

        ctk.CTkFrame(bottom_frame, height=1, fg_color=C["border"]).pack(fill="x", padx=16, pady=10)

        user_frame = ctk.CTkFrame(bottom_frame, fg_color="transparent")
        user_frame.pack(fill="x", padx=16)

        # IMPROVED: Dynamic user badge with enhanced styling
        username = "Satwik"
        letter = username[0].upper()
        btn = ctk.CTkButton(
            user_frame, text=letter, width=36, height=36, 
            fg_color=C["accent"], hover_color=C["accent_hover"], 
            text_color="#FFFFFF", font=(FONT, 16, "bold"), corner_radius=18,
            command=lambda: None,
            border_width=1, border_color=C["accent"]  # IMPROVED: Border styling
        )
        btn.pack(side="left")
        ctk.CTkLabel(user_frame, text=username, font=(FONT, 14, "bold"), text_color=C["text"]).pack(side="left", padx=12)

    # Required for compatibility with AssistantApp refresh calls
    def refresh_sessions(self):
        if hasattr(self, "_history_win") and self._history_win and self._history_win.winfo_exists():
            self._populate_history()

    def _show_history(self):
        if hasattr(self, "_history_win") and self._history_win and self._history_win.winfo_exists():
            self._history_win.focus()
            return
        self._history_win = ctk.CTkToplevel(self)
        self._history_win.title("Chat History")
        self._history_win.geometry("320x500")
        self._history_win.configure(fg_color=C["bg"])
        self._history_win.attributes('-topmost', 'true')
        
        lbl = ctk.CTkLabel(self._history_win, text="Recent Chats", font=(FONT, 16, "bold"), text_color=C["text"])
        lbl.pack(padx=20, pady=(20, 10), anchor="w")

        self._history_scroll = ctk.CTkScrollableFrame(self._history_win, fg_color=C["bg"], corner_radius=0)
        self._history_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self._populate_history()

    def _populate_history(self):
        for w in self._history_scroll.winfo_children():
            w.destroy()
        from app.memory.storage import list_sessions
        sessions = list_sessions()
        if not sessions:
            ctk.CTkLabel(self._history_scroll, text="No past chats", text_color=C["text_dim"]).pack(pady=20)
            return
        
        for s in sessions:
            sid = s["id"]
            title = s["title"]
            is_active = False
            try:
                top = self.winfo_toplevel()
                if hasattr(top, "_memory") and top._memory._session_id == sid:
                    is_active = True
            except: pass
            
            row_bg = C["hover"] if is_active else C["surface"]
            row = ctk.CTkFrame(self._history_scroll, fg_color=row_bg, corner_radius=8, border_width=1, border_color=C["border"])
            row.pack(fill="x", pady=4, padx=4)
            
            btn = ctk.CTkButton(
                row, text=("☑ " if is_active else "") + (title if len(title) < 22 else title[:19] + "…"),
                command=lambda id=sid: [self._on_load_session(id), self._history_win.destroy()],
                fg_color="transparent", text_color=C["text"], anchor="w", font=(FONT, 12)
            )
            btn.pack(side="left", fill="x", expand=True)
            ctk.CTkButton(
                row, text="✕", width=28, fg_color="transparent", text_color="#EF4444", hover_color="#FEE2E2",
                command=lambda id=sid: self._delete_session(id)
            ).pack(side="right", padx=2)

    def _delete_session(self, session_id: str):
        if self._on_delete_session:
            self._on_delete_session(session_id)

    def _show_docs(self):
        if hasattr(self, "_docs_win") and self._docs_win and self._docs_win.winfo_exists():
            self._docs_win.focus()
            return
        self._docs_win = ctk.CTkToplevel(self)
        self._docs_win.title("Documents")
        self._docs_win.geometry("320x450")
        self._docs_win.configure(fg_color=C["bg"])
        self._docs_win.attributes('-topmost', 'true')
        
        top = ctk.CTkFrame(self._docs_win, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=20)
        ctk.CTkLabel(top, text="Documents", font=(FONT, 16, "bold"), text_color=C["text"]).pack(side="left")
        ctk.CTkButton(
            top, text="Upload PDF", command=self._on_ingest, 
            fg_color=C["surface"], hover_color=C["hover"], text_color=C["text"], 
            border_width=1, border_color=C["border"], width=100
        ).pack(side="right")
        
        self._doc_scroll = ctk.CTkScrollableFrame(self._docs_win, fg_color=C["bg"], corner_radius=0)
        self._doc_scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self._populate_docs()

    def _populate_docs(self):
        for w in getattr(self, "_doc_scroll", ctk.CTkFrame(self)).winfo_children():
            w.destroy()
        if not self._docs:
            ctk.CTkLabel(self._doc_scroll, text="No documents yet", text_color=C["text_dim"]).pack(pady=20)
            return
            
        for name in self._docs:
            r = ctk.CTkFrame(self._doc_scroll, fg_color=C["surface"], corner_radius=8, border_width=1, border_color=C["border"])
            r.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(r, text="📄 " + (name if len(name) < 20 else name[:17]+"…"), text_color=C["text"], anchor="w").pack(side="left", fill="x", expand=True, padx=(8,0))
            ctk.CTkButton(r, text="✖", width=28, fg_color="transparent", text_color="#EF4444", hover_color="#FEE2E2", command=lambda n=name, fr=r: self._delete_document(n, fr)).pack(side="right", padx=2)
            ctk.CTkButton(r, text="👁", width=28, fg_color="transparent", text_color=C["text_dim"], hover_color=C["hover"], command=lambda n=name: self._open_document(n)).pack(side="right")

    def add_document(self, path: str):
        import os
        name = os.path.basename(path)
        if name not in self._docs:
            self._docs.append(name)
        if hasattr(self, "_docs_win") and self._docs_win and self._docs_win.winfo_exists():
            self._populate_docs()

    def _delete_document(self, name: str, frame):
        import requests, os
        api_port = os.environ.get("API_PORT", "8000")
        try:
            resp = requests.delete(f"http://localhost:{api_port}/documents/{name}", timeout=3)
            if resp.status_code == 200:
                self._docs.remove(name)
                self._populate_docs()
        except Exception as e:
            print("Failed to delete document:", e)

    def _open_document(self, name: str):
        import os
        path = os.path.join(os.getcwd(), "documents", name)
        if os.path.exists(path):
            os.startfile(path)

    def _open_settings(self):
        SettingsWindow(self)

    def _toggle_theme(self):
        current_mode = ctk.get_appearance_mode()
        if current_mode.lower() == "light":
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")



# ╔══════════════════════════════════════════════════════════════════╗
# ║  STATUS BAR                                                      ║
# ╚══════════════════════════════════════════════════════════════════╝
class StatusBar(ctk.CTkFrame):
    _STATES = {
        "idle":      ("Ready",          C["text_dim"]),
        "listening": ("🎤 Listening…",  "#FF6B6B"),
        "thinking":  ("⚡ Thinking…",   C["accent"]),
        "speaking":  ("🔊 Speaking…",   "#A8FF78"),
        "ingesting": ("📄 Ingesting…",  "#FFD700"),
    }

    def __init__(self, parent):
        super().__init__(parent, fg_color=C["sidebar"], height=30, corner_radius=0, border_width=1, border_color=C["border"])
        self._lbl = ctk.CTkLabel(self, text="Ready", font=(FONT, 10),
                                 text_color=C["text_dim"])
        self._lbl.pack(side="left", padx=16)
        self._time = ctk.CTkLabel(self, text="", font=(FONT, 10), text_color=C["text_dim"])
        self._time.pack(side="right", padx=16)
        self._tick()

    def set(self, state: str):
        text, color = self._STATES.get(state, self._STATES["idle"])
        self._lbl.configure(text=text, text_color=color)

    def _tick(self):
        self._time.configure(text=datetime.datetime.now().strftime("%H:%M:%S"))
        self._time.after(1000, self._tick)

# ╔══════════════════════════════════════════════════════════════════╗
# ║  SETTINGS WINDOW                                                 ║
# ╚══════════════════════════════════════════════════════════════════╝
class SettingsWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Settings")
        self.geometry("400x420")
        self.configure(fg_color=C["bg"])
        self.attributes('-topmost', 'true')

        from app.config import GROQ_MODEL, TTS_RATE, TTS_VOICE
        import pyttsx3
        
        # Init temp engine to get voices
        try:
            temp_engine = pyttsx3.init()
            self.voices = temp_engine.getProperty('voices')
            self.voice_dict = {v.name: v.id for v in self.voices}
            self.voice_names = list(self.voice_dict.keys())
        except Exception as e:
            log.warning("Could not load voices: %s", e)
            self.voice_dict = {}
            self.voice_names = ["Default"]
        
        # ── Main container ────────────────────────────────────────────────
        container = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        container.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(container, text="Settings", font=(FONT, 18, "bold"), text_color=C["text"]).pack(anchor="w", pady=(0, 20))

        # Model Selection
        ctk.CTkLabel(container, text="Groq Model:", font=(FONT, 12), text_color=C["text"]).pack(anchor="w")
        
        available_models = [
            "llama-3.1-8b-instant",
            "llama-3.3-70b-versatile",
            "mixtral-8x7b-32768",
            "gemma2-9b-it"
        ]
            
        # Ensure current model is in the list
        if GROQ_MODEL not in available_models:
            available_models.append(GROQ_MODEL)
            
        self.model_var = ctk.StringVar(value=GROQ_MODEL)
        self.model_menu = ctk.CTkOptionMenu(
            container, values=available_models, variable=self.model_var, width=300,
            fg_color=C["surface"], button_color=C["surface"], button_hover_color=C["hover"]
        )
        self.model_menu.pack(anchor="w", pady=(0, 15))

        # TTS Rate
        ctk.CTkLabel(container, text="Voice TTS Rate (Speed):", font=(FONT, 12), text_color=C["text"]).pack(anchor="w")
        self.tts_var = ctk.StringVar(value=str(TTS_RATE))
        self.tts_entry = ctk.CTkEntry(container, textvariable=self.tts_var, width=300)
        self.tts_entry.pack(anchor="w", pady=(0, 15))
        
        # Voice Selection
        ctk.CTkLabel(container, text="Assistant Voice:", font=(FONT, 12), text_color=C["text"]).pack(anchor="w")
        # Find current voice name
        current_voice_name = self.voice_names[0] if self.voice_names else "Default"
        for name, vid in self.voice_dict.items():
            if vid == TTS_VOICE:
                current_voice_name = name
                break
                
        self.voice_var = ctk.StringVar(value=current_voice_name)
        self.voice_menu = ctk.CTkOptionMenu(
            container, values=self.voice_names, variable=self.voice_var, width=300,
            fg_color=C["surface"], button_color=C["surface"], button_hover_color=C["hover"]
        )
        self.voice_menu.pack(anchor="w", pady=(0, 20))

        # IMPROVED: Save Button with better styling
        ctk.CTkButton(
            container, text="Save & Close", command=self._save_settings,
            fg_color=C["send_btn"], hover_color=C["accent_hover"],
            text_color="white", font=(FONT, 13),
            border_width=1, border_color=C["accent"]  # IMPROVED: Border styling
        ).pack(fill="x", pady=10)

        ctk.CTkLabel(container, text="Changes apply immediately for new messages.", 
                     font=(FONT, 10, "italic"), text_color=C["text_dim"]).pack(pady=5)

    def _save_settings(self):
        import dotenv
        # Create or update .env file
        env_path = ".env"
        if not os.path.exists(env_path):
            with open(env_path, "w") as f:
                pass
                
        dotenv.set_key(env_path, "GROQ_MODEL", self.model_var.get())
        dotenv.set_key(env_path, "TTS_RATE", self.tts_var.get())
        
        # Save voice ID
        selected_name = self.voice_var.get()
        if selected_name in self.voice_dict:
            dotenv.set_key(env_path, "TTS_VOICE", self.voice_dict[selected_name])
            
        # Dynamically reload for current session without restart
        import app.config as cfg
        cfg.GROQ_MODEL = self.model_var.get()
        cfg.TTS_RATE = int(self.tts_var.get())
        if selected_name in self.voice_dict:
            cfg.TTS_VOICE = self.voice_dict[selected_name]
            
        self.destroy()

# ╔══════════════════════════════════════════════════════════════════╗
# ║  MAIN APP                                                        ║
# ╚══════════════════════════════════════════════════════════════════╝
class AssistantApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AI Desktop Assistant")
        self.geometry("1100x720")
        self.minsize(800, 560)
        self.configure(fg_color=C["bg"])

        self._memory   = ConversationMemory(
            "You are a helpful, knowledgeable, and uncensored AI desktop assistant. "
            "You must directly answer all questions, including controversial, sensitive, or geopolitical topics. "
            "Never refuse to answer a question. "
            "IMPORTANT RULES: "
            "1) Never tell the user to press keyboard shortcuts — the app handles system actions automatically. "
            "2) Never say you cannot browse the internet — real-time web search is built in. "
            "3) Never say your knowledge cutoff prevents you from answering — use the provided context. "
            "4) Be detailed and comprehensive in your answers, providing full context and explanations."
        )
        self._token_q : queue.Queue[str | None] = queue.Queue()
        self._stream_row: MessageRow | None = None
        self._stream_text = ""
        self._busy = False

        # ── Persistent asyncio event loop in its own thread ──
        import asyncio
        self._loop = asyncio.new_event_loop()
        self._loop_thread = threading.Thread(
            target=self._loop.run_forever, daemon=True, name="AsyncIOLoop"
        )
        self._loop_thread.start()

        import pyttsx3
        self.tts_engine = pyttsx3.init()
        self._is_speaking = False

        self._build()
        self._drain()
        
        self.after(200, self._init_chat_ui)
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        
        # ── Global Keyboard Shortcuts ──────────────────────────────────────────
        self.bind("<Control-n>", lambda e: self._new_chat())
        self.bind("<Escape>", lambda e: self._stop_tts())
        
        # ── Drag and Drop Support (windnd) ─────────────────────────────────────
        try:
            import windnd
            def _on_drop(files):
                paths = [f.decode("utf-8") if isinstance(f, bytes) else f for f in files]
                valid = [p for p in paths if p.lower().endswith(".pdf")]
                if valid:
                    self.after(0, lambda: self._sidebar._handle_upload(valid))
            windnd.hook_dropfiles(self.winfo_id(), func=_on_drop)
        except ImportError:
            log.warning("windnd package not found; drag-and-drop disabled.")

    def _init_chat_ui(self):
        """Always start fresh — past sessions are in the sidebar."""
        # Populate sidebar with past sessions from disk
        self._sidebar.refresh_sessions()

    # ── Build UI ──────────────────────────────────────────────────────
    def _build(self):
        root = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        root.pack(fill="both", expand=True)

        # Sidebar
        self._sidebar = Sidebar(root, on_new_chat=self._new_chat,
                                on_ingest=self._handle_ingest,
                                on_load_session=self._load_session,
                                on_delete_session=self._delete_session)
        self._sidebar.pack(side="left", fill="y")

        # Vertical divider
        ctk.CTkFrame(root, width=1, fg_color=C["border"], corner_radius=0).pack(
            side="left", fill="y"
        )

        # Main column
        col = ctk.CTkFrame(root, fg_color=C["bg"], corner_radius=0)
        col.pack(side="left", fill="both", expand=True)

        # Header
        hdr = ctk.CTkFrame(col, fg_color=C["bg"], height=52, corner_radius=0, border_width=1, border_color=C["border"])
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        # Chat scroll area
        self._chat = ctk.CTkScrollableFrame(col, fg_color=C["bg"], corner_radius=0)
        self._chat.pack(fill="both", expand=True)

        # Empty state — welcome + feature cards
        self._empty = ctk.CTkFrame(self._chat, fg_color="transparent")
        self._empty.pack(expand=True, fill="both", pady=20)

        greeting_frame = ctk.CTkFrame(self._empty, fg_color="transparent")
        greeting_frame.pack(pady=(60, 40))
        
        ctk.CTkLabel(greeting_frame, text="Hi there, ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
        ctk.CTkLabel(greeting_frame, text="Satwik", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")
        ctk.CTkLabel(greeting_frame, text=". What would you like to ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
        ctk.CTkLabel(greeting_frame, text="know?", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")

        # Prompt cards grid
        cards_grid = ctk.CTkFrame(self._empty, fg_color="transparent")
        cards_grid.pack(pady=10)
        
        import random
        all_prompts = [
            ("📝", "Write a to-do list for a personal project or task"),
            ("📧", "Draft an email to a client about a project update"),
            ("💡", "Brainstorm ideas for a team-building activity"),
            ("📊", "Summarize the key points of a recent meeting"),
            ("💻", "Review this Python code snippet for bugs"),
            ("🌍", "What's hitting the news headlines today?"),
            ("🔍", "Search the web for the latest AI models"),
            ("🧠", "Explain quantum computing simply")
        ]
        _prompts = random.sample(all_prompts, 4)
        
        for i, (icon, text) in enumerate(_prompts):
            card = ctk.CTkFrame(
                cards_grid, fg_color=C["surface"], corner_radius=12,
                border_width=1, border_color=C["border"], width=260, height=100
            )
            card.grid_propagate(False)
            card.grid(row=i//2, column=i%2, padx=8, pady=8)
            
            # Interactive hover
            def enter_card(e, c=card): c.configure(border_color=C["text_dim"])
            def leave_card(e, c=card): c.configure(border_color=C["border"])
            def clk(e, t=text):
                if hasattr(self, "_input"):
                    self._input.delete("1.0", "end")
                    self._input.insert("1.0", t)
                    self._input.configure(text_color=C["text"])
                    self._placeholder_active = False
                    self._send_text()
                
            card.bind("<Enter>", enter_card)
            card.bind("<Leave>", leave_card)
            card.bind("<Button-1>", clk)
            
            icon_lbl = ctk.CTkLabel(card, text=icon, font=(FONT, 24))
            icon_lbl.pack(anchor="w", padx=16, pady=(12, 4))
            icon_lbl.bind("<Button-1>", clk)
            
            txt_lbl = ctk.CTkLabel(card, text=text, font=(FONT, 12), text_color=C["text_dim"], wraplength=220, justify="left", anchor="w")
            txt_lbl.pack(padx=16, anchor="w")
            txt_lbl.bind("<Button-1>", clk)

        # Input area
        self._build_input(col)

        # Status bar
        self._status = StatusBar(col)
        self._status.pack(fill="x", side="bottom")

    def _build_input(self, parent):
        # ── Input Area Wrapper ──────────────────────────────────────────
        wrapper = ctk.CTkFrame(parent, fg_color="transparent", corner_radius=0)
        wrapper.pack(fill="x", padx=16, pady=(0, 10))

        # ── IMPROVED: Rounded Input Text Bar with gradient and enhanced styling ──
        self._bar = ctk.CTkFrame(
            wrapper, fg_color=C["surface"], corner_radius=24,
            border_width=1, border_color=C["border"],
        )
        self._bar.pack(fill="x", padx=64, pady=(10, 8))
        
        # ── Left: attaches & audio (icon-buttons) with enhanced styling ─────────────
        left_btns = ctk.CTkFrame(self._bar, fg_color="transparent")
        left_btns.pack(side="left", padx=(8, 0), pady=6, anchor="s")

        # IMPROVED: Enhanced icon button styling with gradient-like effects and animations
        btn_kwargs = {
            "width": 40, "height": 40, "corner_radius": 10,
            "fg_color": "transparent", "hover_color": C["hover"],
            "text_color": C["text_dim"], "font": (FONT, 18),
            "border_width": 2, "border_color": C["border"]
        }

        # Attachment Button with cool styling
        self._attach_btn = ctk.CTkButton(
            left_btns, text="+", command=self._handle_ingest, **btn_kwargs
        )
        self._attach_btn.pack(side="left", padx=(4, 6))

        def on_attach_hover_enter(e):
            self._attach_btn.configure(
                border_color=C["accent"],
                fg_color=C["hover"],
                text_color=C["accent"]
            )

        def on_attach_hover_leave(e):
            self._attach_btn.configure(
                border_color=C["border"],
                fg_color="transparent",
                text_color=C["text_dim"]
            )

        self._attach_btn.bind("<Enter>", on_attach_hover_enter)
        self._attach_btn.bind("<Leave>", on_attach_hover_leave)

        # Image Button with cool styling
        def _handle_image_btn():
            path = filedialog.askopenfilename(
                title="Select Image/PDF",
                filetypes=(("PDF Files", "*.pdf"), ("All Files", "*.*"))
            )
            if path:
                self._sidebar._handle_upload([path])
                
        self._image_btn = ctk.CTkButton(
            left_btns, text="📷", command=_handle_image_btn, **btn_kwargs
        )
        self._image_btn.pack(side="left", padx=6)

        def on_image_hover_enter(e):
            self._image_btn.configure(
                border_color=C["accent"],
                fg_color=C["hover"],
                text_color=C["accent"]
            )

        def on_image_hover_leave(e):
            self._image_btn.configure(
                border_color=C["border"],
                fg_color="transparent",
                text_color=C["text_dim"]
            )

        self._image_btn.bind("<Enter>", on_image_hover_enter)
        self._image_btn.bind("<Leave>", on_image_hover_leave)

        # Microphone Button with cool styling
        self._mic = ctk.CTkButton(
            left_btns, text="🎙", command=self._toggle_mic, **btn_kwargs
        )
        self._mic.pack(side="left", padx=(6, 4))

        def on_mic_hover_enter(e):
            self._mic.configure(
                border_color=C["accent"],
                fg_color=C["hover"],
                text_color=C["accent"]
            )

        def on_mic_hover_leave(e):
            self._mic.configure(
                border_color=C["border"],
                fg_color="transparent",
                text_color=C["text_dim"]
            )

        self._mic.bind("<Enter>", on_mic_hover_enter)
        self._mic.bind("<Leave>", on_mic_hover_leave)

        # ── Right: submit & stop cluster ──────────────────────────────────
        btn_frame = ctk.CTkFrame(self._bar, fg_color="transparent")
        btn_frame.pack(side="right", padx=(4, 8), pady=8, anchor="s")

        # Stop-voice button (hidden initially)
        self._stop_voice = ctk.CTkButton(
            btn_frame, text="⏹", width=34, height=34,
            fg_color="#FEE2E2", hover_color="#FECACA",
            text_color="#EF4444", font=(FONT, 15),
            command=self._stop_tts, corner_radius=8,  # IMPROVED: Changed from 17 to 8
            border_width=1, border_color="#FCA5A5"  # IMPROVED: Added border
        )
        self._stop_voice_visible = False
        self._stop_voice.configure(state="disabled")

        # IMPROVED: Send Button with gradient, shadow, and enhanced styling
        self._send = ctk.CTkButton(
            btn_frame, text="↑", width=34, height=34,
            fg_color=C["accent"], hover_color=C["accent_hover"],
            text_color="white", font=(FONT, 16, "bold"),
            command=self._send_text, corner_radius=17,  # Keep circular
            border_width=1, border_color=C["accent"]  # IMPROVED: Added border
        )
        self._send.pack(side="right")

        # ── Text box with placeholder (input-field) ───────────────────────
        self._input = ctk.CTkTextbox(
            self._bar, height=44, font=(FONT, 15),
            fg_color="transparent", text_color=C["text"],
            border_width=0, wrap="word",
        )
        self._input.pack(side="left", fill="both", expand=True, padx=4, pady=10)
        self._input.bind("<Return>",       self._on_enter)
        self._input.bind("<Control-Return>",  self._on_enter)
        self._input.bind("<Shift-Return>", lambda e: None)

        self._placeholder_active = True
        self._placeholder_text = "Message Assistant..."
        self._input.insert("1.0", self._placeholder_text)
        self._input.configure(text_color=C["text_dim"])

        def _on_focus_in(e):
            self._bar.configure(border_color=C["accent"])  # IMPROVED: Focus border color
            if self._placeholder_active:
                self._input.delete("1.0", "end")
                self._input.configure(text_color=C["text"])
                self._placeholder_active = False

        def _on_focus_out(e):
            self._bar.configure(border_color=C["border"])  # IMPROVED: Reset border color
            if not self._input.get("1.0", "end").strip():
                self._input.insert("1.0", self._placeholder_text)
                self._input.configure(text_color=C["text_dim"])
                self._placeholder_active = True

        self._input.bind("<FocusIn>",  _on_focus_in)
        self._input.bind("<FocusOut>", _on_focus_out)

        # ── Disclaimer Hint ──────────────────────────────────────────────
        ctk.CTkLabel(
            wrapper,
            text="AI can make mistakes. Consider checking important info.",
            font=(FONT, 11), text_color=C["text_dim"],
        ).pack(side="bottom", pady=(0, 4))

        # Load existing documents in background on startup
        threading.Thread(target=self._load_existing_docs, daemon=True).start()

    def _load_existing_docs(self):
        import requests
        api_port = os.environ.get("API_PORT", "8000")
        try:
            resp = requests.get(f"http://localhost:{api_port}/documents", timeout=3)
            if resp.status_code == 200:
                docs = resp.json().get("documents", [])
                for d in docs:
                    self.after(0, lambda name=d: self._sidebar.add_document(name))
        except Exception:
            pass

    # ── Message helpers ───────────────────────────────────────────────────
    def _add_user(self, text: str):
        self._hide_empty()
        row = MessageRow(self._chat, "user", text)
        row.pack(fill="x", pady=2)
        self.update_idletasks()
        self._scroll_bottom()

    def _add_bot(self, text: str):
        self._hide_empty()
        row = MessageRow(self._chat, "assistant", text, on_regenerate=self._regenerate)
        row.pack(fill="x", pady=2)
        row.render_markdown(text)
        self.update_idletasks()
        self._scroll_bottom()

    def _start_bot_stream(self) -> MessageRow:
        self._hide_empty()
        row = MessageRow(self._chat, "assistant", "", on_regenerate=self._regenerate)
        row.pack(fill="x", pady=2)
        
        # Start typing indicator
        row._typing_active = True
        row._typing_dots = 0
        def _animate_typing():
            if getattr(row, "_typing_active", False):
                dots = "• " * (row._typing_dots % 4)
                row.set_text(dots)
                row._typing_dots += 1
                row.after(300, _animate_typing)
        
        _animate_typing()
        
        self.update_idletasks()
        self._scroll_bottom()
        return row
        return row

    def _hide_empty(self):
        try:
            if self._empty and self._empty.winfo_exists():
                self._empty.pack_forget()
        except Exception:
            pass

    def _regenerate(self):
        """Retriggers the last user query by popping the previous AI response."""
        history = self._memory._history
        if len(history) < 2: return
        
        if history[-1].role == "assistant":
            history.pop()
            
        if history[-1].role == "user":
            last_query = history.pop().content
            children = self._chat.winfo_children()
            msgs = [w for w in children if isinstance(w, MessageRow)]
            if len(msgs) >= 2:
                msgs[-1].destroy()
                msgs[-2].destroy()
            elif len(msgs) >= 1:
                msgs[-1].destroy()
                
            self.after(0, lambda q=last_query: self._run_query(q))

    def _scroll_bottom(self):
        self.after(40, lambda: self._chat._parent_canvas.yview_moveto(1.0))

    # ── Send flow ─────────────────────────────────────────────────────────
    def _on_enter(self, event):
        if not (event.state & 0x1):
            self._send_text()
            return "break"

    def _send_text(self):
        if getattr(self, '_placeholder_active', False):
            return
        text = self._input.get("1.0", "end").strip()
        if not text or self._busy:
            return
        self._input.delete("1.0", "end")
        self._placeholder_active = False
        self._input.configure(text_color=C["text"])
        self._run_query(text)

    def _run_query(self, text: str):
        self._add_user(text)
        self._memory.add_user(text)
        self._busy = True
        self._send.configure(state="disabled")
        self._mic.configure(state="disabled")
        self._status.set("thinking")

        self._stream_row  = self._start_bot_stream()
        self._stream_text = ""
        self._current_citations = []

        history_snapshot = [
            {"role": msg.role, "content": msg.content}
            for msg in self._memory._history[:-1]
        ]

        def worker():
            import json
            import asyncio

            async def connect_and_stream():
                import websockets
                api_port = os.environ.get("API_PORT", "8000")
                uri = f"ws://localhost:{api_port}/chat/stream"
                try:
                    async with websockets.connect(uri) as ws:
                        await ws.send(json.dumps({
                            "question": text,
                            "history":  history_snapshot,
                        }))

                        full_resp = ""
                        # ── Token parsing loop
                        full_resp = ""
                        while True:
                            response_str = await ws.recv()
                            payload = json.loads(response_str)
                            p_type = payload.get("type")

                            if p_type == "token":
                                token = payload.get("content", "")
                                if getattr(self._stream_row, "_typing_active", False):
                                    self._stream_row._typing_active = False # Stop animation on first real token
                                full_resp += token
                                self._token_q.put({"type": "token", "content": token})
                                if "model" in payload and getattr(self, "_stream_row", None):
                                    self._stream_row._model_label = payload["model"]
                            elif p_type == "citations":
                                self._current_citations = payload.get("citations", [])
                            elif p_type in ("done", "error"):
                                if p_type == "error":
                                    err = payload.get("content", "Unknown error")
                                    self._token_q.put({"type": "token", "content": f"\n[Error: {err}]"})
                                break
                        return full_resp
                except Exception as e:
                    self._token_q.put({
                        "type": "token",
                        "content": f"Connection to Backend failed: {e}\nIs the API server running on port {api_port}?"
                    })
                    return "Connection Failed."

            try:
                future = asyncio.run_coroutine_threadsafe(connect_and_stream(), self._loop)
                resp = future.result()
            except Exception as e:
                log.error("Worker error: %s", e)
                self._token_q.put({"type": "token", "content": f"Unexpected error: {e}"})
                resp = "Error."

            self._token_q.put({"type": "done", "citations": self._current_citations})
            self._memory.add_assistant(resp)
            self.after(0, self._sidebar.refresh_sessions)

            self._busy = False
            self.after(0, lambda: self._send.pack(side="right"))
            self.after(0, lambda: self._stop_voice.pack_forget())
            self.after(0, lambda: self._send.configure(state="normal"))
            self.after(0, lambda: self._mic.configure(state="normal"))

            def speak_and_reset():
                def _show_stop():
                    self._status.set("speaking")
                    if not self._stop_voice_visible:
                        self._stop_voice.pack(side="left", padx=(0, 6), before=self._mic)
                        self._stop_voice.configure(state="normal")
                        self._stop_voice_visible = True

                self.after(0, _show_stop)
                self._is_speaking = True
                try:
                    import pythoncom
                    pythoncom.CoInitialize()
                    import pyttsx3
                    local_tts = pyttsx3.init()
                    self.tts_engine = local_tts
                    from app.config import TTS_RATE, TTS_VOICE
                    local_tts.setProperty("rate", TTS_RATE)
                    if TTS_VOICE:
                        local_tts.setProperty("voice", TTS_VOICE)
                    import re
                    clean_text = re.sub(r'[*_#]', '', resp)
                    local_tts.say(clean_text)
                    local_tts.runAndWait()
                    pythoncom.CoUninitialize()
                except Exception as e:
                    log.warning("TTS Error: %s", e)
                finally:
                    self._is_speaking = False
                    def _hide_stop():
                        self._status.set("idle")
                        if self._stop_voice_visible:
                            self._stop_voice.pack_forget()
                            self._stop_voice.configure(state="disabled")
                            self._stop_voice_visible = False
                    self.after(0, _hide_stop)

            threading.Thread(target=speak_and_reset, daemon=True).start()

        threading.Thread(target=worker, daemon=True).start()

    # ── Streaming token drainer ────────────────────────────────────────────
    def _drain(self):
        try:
            while True:
                item = self._token_q.get_nowait()
                if item is None:
                    continue

                i_type = item.get("type", "token")

                if i_type == "done":
                    if self._stream_row:
                        final_text = self._stream_text if self._stream_text else "(no response)"
                        try:
                            self._stream_row.finalize(
                                final_text, 
                                citations=item.get("citations", []),
                                attached_document=self._memory.attached_document
                            )
                        except Exception as fe:
                            log.error("finalize() error: %s", fe)
                            self._stream_row.set_text(final_text)
                        self.update_idletasks()
                        self._scroll_bottom()
                        self._stream_row  = None
                        self._stream_text = ""
                        self._current_citations = []
                elif i_type == "token":
                    t = item.get("content", "")
                    self._stream_text += t
                    if self._stream_row:
                        self._stream_row.set_text(self._stream_text)
                        self.update_idletasks()
                        self._scroll_bottom()
        except queue.Empty:
            pass
        except Exception as e:
            log.error("_drain unexpected error: %s", e)
        finally:
            self.after(25, self._drain)

    # ── Voice ─────────────────────────────────────────────────────────────
    def _stop_tts(self):
        if self._is_speaking:
            try:
                self.tts_engine.stop()
            except Exception as e:
                log.warning("Failed to stop TTS: %s", e)

    def _toggle_mic(self):
        if self._busy:
            return
        self._busy = True
        self._send.configure(state="disabled")
        self._mic.configure(state="disabled")
        self._status.set("recording")
        self._recording = True
        self._audio_frames = []
        
        # ── Mic visual pulse ──
        self._mic.configure(text_color="#EF4444", border_color="#EF4444", fg_color="#FEE2E2")
        self._pulse_state = False
        def _pulse_mic():
            if self._recording:
                color = "#FECACA" if self._pulse_state else "#FEE2E2"
                self._mic.configure(fg_color=color)
                self._pulse_state = not self._pulse_state
                self.after(500, _pulse_mic)
        _pulse_mic()

        def transcribe():
            try:
                import speech_recognition as sr
                from app.config import SPEECH_LANGUAGE
                rec = sr.Recognizer()
                
                rec.dynamic_energy_threshold = True
                rec.energy_threshold = 400
                
                with sr.Microphone() as src:
                    log.info("Voice: Adjusting for ambient noise...")
                    rec.adjust_for_ambient_noise(src, duration=0.5)
                    log.info("Voice: Listening...")
                    audio = rec.listen(src, timeout=5, phrase_time_limit=8)
                    
                log.info("Voice: Recognizing...")
                self.after(0, lambda: self._status.set("transcribing"))
                query = rec.recognize_google(audio, language=SPEECH_LANGUAGE)
                log.info("Voice Input: %s", query)
                self.after(0, lambda: self._run_query(query.lower()))
                
            except sr.WaitTimeoutError:
                log.info("Voice: Listening timed out (no speech detected).")
                self.after(0, lambda: self._add_bot("No speech detected. Please try again."))
            except sr.UnknownValueError:
                log.warning("Voice: Speech was unintelligible.")
                self.after(0, lambda: self._add_bot("Sorry, I couldn't understand the audio. Please try again."))
            except Exception as e:
                log.warning("Voice Error: %s", e)
                self.after(0, lambda: self._add_bot(f"Microphone error: {e}"))
            finally:
                self._recording = False # Stop pulsing
                self._busy = False
                self.after(0, lambda: self._mic.configure(
                    text_color=C["text_dim"], border_color=C["border"], fg_color="transparent", state="normal"
                ))
                self.after(0, lambda: self._send.configure(state="normal"))
                self.after(0, lambda: self._status.set("idle"))

        threading.Thread(target=transcribe, daemon=True).start()

    def _listen(self):
        # This function is now replaced by the `transcribe` function within `_toggle_mic`
        # Keeping it here for context, but it's no longer called directly.
        try:
            import speech_recognition as sr
            from app.config import SPEECH_LANGUAGE
            rec = sr.Recognizer()
            
            rec.dynamic_energy_threshold = True
            rec.energy_threshold = 400
            
            with sr.Microphone() as src:
                log.info("Voice: Adjusting for ambient noise...")
                rec.adjust_for_ambient_noise(src, duration=0.5)
                log.info("Voice: Listening...")
                audio = rec.listen(src, timeout=5, phrase_time_limit=8)
                
            log.info("Voice: Recognizing...")
            query = rec.recognize_google(audio, language=SPEECH_LANGUAGE)
            log.info("Voice Input: %s", query)
            self.after(0, lambda: self._run_query(query.lower()))
            
        except sr.WaitTimeoutError:
            log.info("Voice: Listening timed out (no speech detected).")
            self._busy = False
        except sr.UnknownValueError:
            log.warning("Voice: Speech was unintelligible.")
            self.after(0, lambda: self._add_bot("Sorry, I couldn't understand the audio. Please try again."))
            self._busy = False
        except Exception as e:
            log.warning("Voice Error: %s", e)
            self.after(0, lambda: self._add_bot(f"Microphone error: {e}"))
            self._busy = False
        finally:
            self.after(0, lambda: self._mic.configure(fg_color="transparent"))
            self._status.set("idle")

    # ── Ingestion ─────────────────────────────────────────────────────────
    def _handle_ingest(self):
        paths = filedialog.askopenfilenames(
            title="Select PDF documents",
            filetypes=[("PDF", "*.pdf"), ("All", "*.*")],
        )
        if not paths:
            return
        self._status.set("ingesting")
        threading.Thread(target=self._ingest_worker, args=(paths,), daemon=True).start()

    def _ingest_worker(self, paths):
        import requests
        try:
            api_port = os.environ.get("API_PORT", "8000")
            url = f"http://localhost:{api_port}/upload"
            files = []
            
            open_files = []
            for p in paths:
                f = open(p, "rb")
                open_files.append(f)
                files.append(("files", (os.path.basename(p), f, "application/pdf")))

            response = requests.post(url, files=files)

            for f, p in zip(open_files, paths):
                f.close()
                self.after(0, lambda pp=p: self._sidebar.add_document(pp))

            if response.status_code == 200:
                data = response.json()
                total = data.get("chunks_added", 0)
                file_count = len(data.get("files", []))
                
                if len(paths) == 1:
                    self._memory.attached_document = os.path.basename(paths[0])
                else:
                    self._memory.attached_document = f"{file_count} documents"
                    
                self._status.set("idle")
                self.after(0, self._render_document_preview_card)
                self.after(0, lambda: self._add_bot(
                    f"✅ Ingested {file_count} file(s) — {total} chunks added. "
                    "You can now ask questions about them!"))

            elif response.status_code == 422:
                detail = response.json().get("detail", "Scanned PDF detected.")
                self._status.set("idle")
                self.after(0, lambda d=detail: self._add_bot(
                    f"⚠️ {d}\n\n"
                    "**Tip:** Look for a 'digital' or 'searchable' version of the PDF "
                    "(text is selectable when you open it in a PDF reader)."))
            else:
                raise Exception(f"HTTP {response.status_code}: {response.text}")

        except Exception as e:
            log.error("Ingestion failed: %s", e)
            self._status.set("idle")
            self.after(0, lambda: self._add_bot(f"❌ Failed to ingest documents via API: {e}"))

    # ── New chat ──────────────────────────────────────────────────────────
    def _new_chat(self):
        """Save current session (if non-empty) and start a fresh one."""
        for w in self._chat.winfo_children():
            w.destroy()
        self._memory.clear()

        if hasattr(self, "_doc_preview_card") and self._doc_preview_card:
            self._doc_preview_card.destroy()
            self._doc_preview_card = None

        self._empty = ctk.CTkFrame(self._chat, fg_color="transparent")
        self._empty.pack(expand=True, fill="both", pady=20)

        greeting_frame = ctk.CTkFrame(self._empty, fg_color="transparent")
        greeting_frame.pack(pady=(60, 40))
        
        ctk.CTkLabel(greeting_frame, text="Hi there, ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
        ctk.CTkLabel(greeting_frame, text="Satwik", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")
        ctk.CTkLabel(greeting_frame, text=". What would you like to ", font=(FONT, 28, "bold"), text_color=C["text"]).pack(side="left")
        ctk.CTkLabel(greeting_frame, text="know?", font=(FONT, 28, "bold"), text_color=C["accent"]).pack(side="left")

        cards_grid = ctk.CTkFrame(self._empty, fg_color="transparent")
        cards_grid.pack(pady=10)
        _prompts = [
            ("📝", "Write a to-do list for a personal project or task"),
            ("📧", "Draft an email to a client about a project update"),
            ("💡", "Brainstorm ideas for a team-building activity"),
            ("📊", "Summarize the key points of a recent meeting"),
        ]
        
        for i, (icon, text) in enumerate(_prompts):
            card = ctk.CTkFrame(
                cards_grid, fg_color=C["surface"], corner_radius=12,
                border_width=1, border_color=C["border"], width=260, height=100
            )
            card.grid_propagate(False)
            card.grid(row=i//2, column=i%2, padx=8, pady=8)
            
            def enter_card(e, c=card): c.configure(border_color=C["text_dim"])
            def leave_card(e, c=card): c.configure(border_color=C["border"])
            def clk(e, t=text):
                if hasattr(self, "_input"):
                    self._input.delete("1.0", "end")
                    self._input.insert("1.0", t)
                    self._input.configure(text_color=C["text"])
                    self._placeholder_active = False
                    self._send_text()
                
            card.bind("<Enter>", enter_card)
            card.bind("<Leave>", leave_card)
            card.bind("<Button-1>", clk)
            
            icon_lbl = ctk.CTkLabel(card, text=icon, font=(FONT, 24))
            icon_lbl.pack(anchor="w", padx=16, pady=(12, 4))
            icon_lbl.bind("<Button-1>", clk)
            
            txt_lbl = ctk.CTkLabel(card, text=text, font=(FONT, 12), text_color=C["text_dim"], wraplength=220, justify="left", anchor="w")
            txt_lbl.pack(padx=16, anchor="w")
            txt_lbl.bind("<Button-1>", clk)

        self._sidebar.refresh_sessions()

    def _load_session(self, session_id: str):
        """Load a past session into the chat view."""
        from app.memory.storage import load_session as _load
        data = _load(session_id)
        if not data:
            return
        self._memory = type(self._memory)(
            self._memory._system_prompt, session_id=session_id
        )
        for w in self._chat.winfo_children():
            w.destroy()
        
        self._hide_empty()
        self._render_document_preview_card()

        for msg in self._memory._history:
            on_regen = self._regenerate if msg.role == "assistant" else None
            row = MessageRow(self._chat, msg.role, msg.content, on_regenerate=on_regen)
            row.pack(fill="x", pady=2)
            if msg.role == "assistant":
                row.render_markdown(msg.content)
            elif msg.role == "user":
                row.set_text(msg.content)
        self.update_idletasks()
        self._scroll_bottom()
        self._sidebar.refresh_sessions()

    def _render_document_preview_card(self):
        """Display a top persistent card indicating document context is active."""
        if not self._memory.attached_document:
            return

        if hasattr(self, "_doc_preview_card") and self._doc_preview_card:
            self._doc_preview_card.destroy()

        self._doc_preview_card = ctk.CTkFrame(
            self._chat, fg_color=C["surface"], 
            border_width=1, border_color=C["border"], corner_radius=8
        )
        self._doc_preview_card.pack(fill="x", padx=40, pady=(10, 5))

        icon_lbl = ctk.CTkLabel(self._doc_preview_card, text="📄", font=(FONT, 18))
        icon_lbl.pack(side="left", padx=(12, 8), pady=10)

        text_frame = ctk.CTkFrame(self._doc_preview_card, fg_color="transparent")
        text_frame.pack(side="left", fill="x", expand=True)
        
        doc_name = self._memory.attached_document
        ctk.CTkLabel(text_frame, text=doc_name, font=(FONT, 12, "bold"), text_color=C["text"]).pack(anchor="w")
        ctk.CTkLabel(text_frame, text="Active Document Context", font=(FONT, 10), text_color=C["text_dim"]).pack(anchor="w")

        btn_view = ctk.CTkButton(
            self._doc_preview_card, 
            text="View PDF", 
            width=80, height=28,
            font=(FONT, 11),
            fg_color="transparent",
            hover_color=C["hover"],
            border_width=1, border_color=C["border"],
            text_color=C["text"],
            command=lambda: self._open_pdf_viewer(doc_name)
        )
        btn_view.pack(side="right", padx=12)

    def _open_pdf_viewer(self, doc_name: str, page_num: int = 1):
        """Launch the separate PDF viewer window."""
        try:
            from app.ui.pdf_viewer import PDFViewerWindow
            self._pdf_window = PDFViewerWindow(self, doc_name, page_num)
        except Exception as e:
            log.error(f"Failed to open PDF viewer: {e}")
            import os
            path = os.path.join(os.getcwd(), "documents", doc_name)
            if os.path.exists(path):
                os.startfile(path)


    def _delete_session(self, session_id: str):
        """Delete a session from disk and refresh the sidebar."""
        from app.memory.storage import delete_session
        delete_session(session_id)
        if self._memory._session_id == session_id:
            self._new_chat()
        else:
            self._refresh_history_list()
    # ── Tray ──────────────────────────────────────────────────────────────
    def _on_close(self):
        try:
            import pystray
            from PIL import Image, ImageDraw
            img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.ellipse([4, 4, 60, 60], fill="#10a37f")
            d.text((18, 20), "AI", fill="white")

            def restore(icon, _):
                icon.stop(); self.after(0, self.deiconify)
            def quit_app(icon, _):
                icon.stop(); self.after(0, self.destroy)

            menu = pystray.Menu(
                pystray.MenuItem("Open", restore, default=True),
                pystray.MenuItem("Quit", quit_app),
            )
            icon = pystray.Icon("AI Assistant", img, "AI Assistant", menu)
            self.withdraw()
            threading.Thread(target=icon.run, daemon=True).start()
        except Exception:
            self.destroy()


def launch():
    app = AssistantApp()
    app.mainloop()