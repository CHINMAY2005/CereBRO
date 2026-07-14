"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Paperclip, Mic, StopCircle, ArrowUp, FileText, X, ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";

interface InputBarProps {
  onSendMessage: (msg: string) => void;
  isGenerating: boolean;
  onStop: () => void;
  attachedDocuments: string[];
  onDocumentToggle: (doc: string | null) => void;
  isSpeaking?: boolean;
  onStopSpeaking?: () => void;
}

export default function InputBar({ onSendMessage, isGenerating, onStop, attachedDocuments, onDocumentToggle, isSpeaking, onStopSpeaking }: InputBarProps) {
  const [text, setText] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const [showDocPicker, setShowDocPicker] = useState(false);
  const [documents, setDocuments] = useState<string[]>([]);
  const docPickerRef = useRef<HTMLDivElement>(null);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 200)}px`;
    }
  }, [text]);

  // Fetch documents for the picker — re-fetches every time the dropdown opens
  useEffect(() => {
    if (!showDocPicker) return;
    const fetchDocs = async () => {
      try {
        const res = await authFetch(getApiUrl("/documents"));
        const data = await res.json();
        setDocuments(data.documents || []);
      } catch (error) {
        console.error("Failed to fetch documents", error);
      }
    };
    fetchDocs();
  }, [showDocPicker]);

  // Close doc picker when clicking outside
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (docPickerRef.current && !docPickerRef.current.contains(e.target as Node)) {
        setShowDocPicker(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Poll voice background listening status
  useEffect(() => {
    const checkVoiceStatus = async () => {
      try {
        const res = await authFetch(getApiUrl("/voice/status"));
        if (res.ok) {
          const data = await res.json();
          setIsRecording(data.listening);
        }
      } catch (e) {}
    };
    
    checkVoiceStatus();
    const interval = setInterval(checkVoiceStatus, 3000);
    return () => clearInterval(interval);
  }, []);

  const toggleVoice = async () => {
    const targetState = !isRecording;
    setIsRecording(targetState);
    
    try {
      const endpoint = targetState ? "start" : "stop";
      const res = await authFetch(getApiUrl(`/voice/${endpoint}`), { method: "POST" });
      if (!res.ok) {
        setIsRecording(!targetState);
      }
    } catch (e) {
      console.error("Failed to toggle voice", e);
      setIsRecording(!targetState);
    }
  };

  const fileInputRef = useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = useState(false);

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = event.target.files;
    if (!selectedFiles || selectedFiles.length === 0) return;

    setIsUploading(true);
    const formData = new FormData();
    const fileNames: string[] = [];

    for (let i = 0; i < selectedFiles.length; i++) {
      formData.append("files", selectedFiles[i]);
      fileNames.push(selectedFiles[i].name);
    }

    try {
      const response = await authFetch(getApiUrl("/upload"), {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errData = await response.json().catch(() => null);
        const detail = errData?.detail || response.statusText;
        throw new Error(detail);
      }

      const label = fileNames.length === 1
        ? fileNames[0]
        : `${fileNames.length} files (${fileNames.join(", ")})`;
      alert(`Successfully uploaded and indexed ${label}!`);
    } catch (error) {
      console.error("Upload error:", error);
      alert(`Upload failed: ${error instanceof Error ? error.message : "Unknown error"}`);
    } finally {
      setIsUploading(false);
      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  };

  const triggerFileUpload = () => {
    fileInputRef.current?.click();
  };

  const handleSend = () => {
    if (text.trim() && !isGenerating) {
      onSendMessage(text);
      setText("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Build placeholder text based on selected docs
  const placeholder = attachedDocuments.length === 1
    ? `Ask about ${attachedDocuments[0]}...`
    : attachedDocuments.length > 1
    ? `Ask across ${attachedDocuments.length} selected documents...`
    : "Ask CereBro about your study material...";

  return (
    <div className="w-full max-w-4xl mx-auto px-4 pb-6 pt-2 relative">
      <motion.div
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        className="relative flex flex-col w-full rounded-3xl glass-panel bg-warm-200/50 focus-within:ring-1 focus-within:ring-amber-glow/30 focus-within:bg-warm-200 transition-all duration-300"
      >
        {/* Selected Document Chips */}
        <AnimatePresence>
          {attachedDocuments.length > 0 && (
            <motion.div
              initial={{ opacity: 0, y: 5 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 5 }}
              className="px-5 pt-3 pb-1 flex flex-wrap gap-1.5"
            >
              {attachedDocuments.map((doc) => (
                <span
                  key={doc}
                  className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-amber-glow/10 border border-amber-glow/25 text-xs text-amber-glow font-medium"
                >
                  <FileText size={12} />
                  {doc}
                  <button
                    onClick={() => onDocumentToggle(doc)}
                    className="ml-1 hover:text-foreground transition-colors"
                    title={`Remove ${doc}`}
                  >
                    <X size={12} />
                  </button>
                </span>
              ))}
              {/* Clear all */}
              {attachedDocuments.length > 1 && (
                <button
                  onClick={() => onDocumentToggle(null)}
                  className="text-xs text-foreground/30 hover:text-foreground/60 px-2 py-1 rounded-full hover:bg-warm-200 transition-colors"
                >
                  Clear all
                </button>
              )}
            </motion.div>
          )}
        </AnimatePresence>

        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          className="w-full max-h-[200px] min-h-[56px] bg-transparent resize-none outline-none text-foreground placeholder:text-foreground/25 px-5 pt-4 pb-2 text-[15px] leading-relaxed scrollbar-hide"
          rows={1}
        />

        <div className="flex items-center justify-between px-3 pb-3">
          {/* Hidden File Input — multiple enabled */}
          <input
            type="file"
            ref={fileInputRef}
            className="hidden"
            onChange={handleFileUpload}
            accept=".pdf,.txt,.md,.csv,.json,.docx"
            multiple
          />

          {/* Left Action Icons */}
          <div className="flex items-center gap-1.5">
            <ActionIconButton
              icon={<Paperclip size={18} className={isUploading ? "animate-bounce text-amber-glow" : ""} />}
              tooltip="Attach Study Material"
              onClick={triggerFileUpload}
              disabled={isUploading}
            />

            {/* Document Scope Picker */}
            <div className="relative" ref={docPickerRef}>
              <button
                onClick={() => { setShowDocPicker(!showDocPicker); }}
                className={cn(
                  "p-2 rounded-xl transition-colors flex items-center gap-1",
                  attachedDocuments.length > 0
                    ? "text-amber-glow bg-amber-glow/10"
                    : "text-foreground/35 hover:text-amber-glow hover:bg-warm-200"
                )}
                title="Select Documents to Query"
              >
                <FileText size={18} />
                {attachedDocuments.length > 0 && (
                  <span className="text-[10px] font-bold tabular-nums">
                    {attachedDocuments.length}
                  </span>
                )}
                <ChevronDown size={12} />
              </button>

              <AnimatePresence>
                {showDocPicker && (
                  <motion.div
                    initial={{ opacity: 0, y: 5, scale: 0.95 }}
                    animate={{ opacity: 1, y: 0, scale: 1 }}
                    exit={{ opacity: 0, y: 5, scale: 0.95 }}
                    className="absolute bottom-full left-0 mb-2 w-72 max-h-64 overflow-y-auto glass-panel bg-study-800 border border-warm-border-strong rounded-xl shadow-2xl p-2 z-50"
                  >
                    {/* Clear all option */}
                    <button
                      onClick={() => { onDocumentToggle(null); setShowDocPicker(false); }}
                      className={cn(
                        "w-full text-left px-3 py-2 rounded-lg text-sm transition-colors",
                        attachedDocuments.length === 0
                          ? "bg-amber-glow/10 text-amber-glow"
                          : "text-foreground/60 hover:bg-warm-200 hover:text-foreground"
                      )}
                    >
                      All Documents (Default)
                    </button>
                    {documents.map((doc) => {
                      const isSelected = attachedDocuments.includes(doc);
                      return (
                        <button
                          key={doc}
                          onClick={() => { onDocumentToggle(doc); }}
                          className={cn(
                            "w-full text-left px-3 py-2 rounded-lg text-sm transition-colors flex items-center gap-2 truncate",
                            isSelected
                              ? "bg-amber-glow/10 text-amber-glow"
                              : "text-foreground/60 hover:bg-warm-200 hover:text-foreground"
                          )}
                        >
                          <div className={cn(
                            "w-3.5 h-3.5 rounded border flex-shrink-0 flex items-center justify-center transition-colors",
                            isSelected ? "bg-amber-glow border-amber-glow" : "border-foreground/20"
                          )}>
                            {isSelected && <span className="text-[8px] text-study-900 font-bold">✓</span>}
                          </div>
                          <FileText size={14} className="shrink-0" />
                          <span className="truncate">{doc}</span>
                        </button>
                      );
                    })}
                    {documents.length === 0 && (
                      <p className="px-3 py-2 text-xs text-foreground/30">No documents uploaded yet.</p>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
            
            {isSpeaking && onStopSpeaking && (
              <button
                onClick={onStopSpeaking}
                className="p-2 ml-1 rounded-xl text-red-400 hover:text-white hover:bg-red-500/20 shadow-[0_0_15px_rgba(239,68,68,0.3)] animate-bounce transition-all bg-red-500/10 flex items-center gap-1"
                title="Stop Audio"
              >
                <StopCircle size={18} />
                <span className="text-xs font-semibold pr-1 hidden sm:inline">Stop Audio</span>
              </button>
            )}
            
            <button
              onClick={toggleVoice}
              className={`p-2 rounded-xl transition-all duration-300 ${
                isRecording
                  ? "bg-red-500/20 text-red-500 hover:bg-red-500/30 shadow-[0_0_15px_rgba(239,68,68,0.3)] animate-pulse"
                  : "text-foreground/35 hover:text-amber-glow hover:bg-warm-200"
              }`}
              title="Toggle Voice Assistant"
            >
              <Mic size={18} />
            </button>
          </div>

          {/* Right Send/Stop Button */}
          <div>
            {isGenerating ? (
              <button
                onClick={onStop}
                className="w-9 h-9 rounded-full bg-red-500/10 text-red-500 hover:bg-red-500/20 hover:text-red-400 flex items-center justify-center transition-all border border-red-500/20"
              >
                <StopCircle size={20} />
              </button>
            ) : (
              <button
                onClick={handleSend}
                disabled={!text.trim()}
                className={`w-9 h-9 rounded-full flex items-center justify-center transition-all duration-300 ${
                  text.trim()
                    ? "bg-gradient-to-br from-amber-glow to-sage text-study-900 shadow-[0_0_15px_rgba(245,166,35,0.3)] hover:shadow-[0_0_20px_rgba(245,166,35,0.5)] hover:scale-105 opacity-100 cursor-pointer"
                    : "bg-warm-200 text-foreground/25 cursor-not-allowed opacity-50"
                }`}
              >
                <ArrowUp size={20} strokeWidth={2.5} />
              </button>
            )}
          </div>
        </div>
      </motion.div>
      <div className="text-center mt-3">
        <span className="text-xs text-foreground/25">CereBro can make mistakes. Consider verifying important information.</span>
      </div>
    </div>
  );
}

function ActionIconButton({
  icon,
  tooltip,
  onClick,
  disabled
}: {
  icon: React.ReactNode;
  tooltip: string;
  onClick?: () => void;
  disabled?: boolean;
}) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={cn(
        "p-2 rounded-xl transition-colors",
        disabled ? "text-foreground/15 cursor-not-allowed" : "text-foreground/35 hover:text-amber-glow hover:bg-warm-200"
      )}
      title={tooltip}
    >
      {icon}
    </button>
  );
}
