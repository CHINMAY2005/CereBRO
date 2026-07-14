"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { X, FileText, Trash2, Loader2, Database } from "lucide-react";

interface DocumentModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectDocument?: (doc: string) => void;
}

export default function DocumentModal({ isOpen, onClose, onSelectDocument }: DocumentModalProps) {
  const [documents, setDocuments] = useState<string[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isDeleting, setIsDeleting] = useState<string | null>(null);

  useEffect(() => {
    let mounted = true;
    
    const fetchDocuments = async () => {
      setIsLoading(true);
      try {
        const res = await authFetch(getApiUrl("/documents"));
        const data = await res.json();
        if (mounted) setDocuments(data.documents || []);
      } catch (error) {
        console.error("Failed to fetch documents", error);
      } finally {
        if (mounted) setIsLoading(false);
      }
    };

    if (isOpen) {
      fetchDocuments();
    }
    
    return () => {
      mounted = false;
    };
  }, [isOpen]);

  const handleDelete = async (filename: string) => {
    setIsDeleting(filename);
    try {
      const res = await authFetch(getApiUrl(`/documents/${encodeURIComponent(filename)}`), {
        method: "DELETE"
      });
      if (res.ok) {
        setDocuments(documents.filter(d => d !== filename));
      } else {
        alert("Failed to delete document.");
      }
    } catch (error) {
      console.error("Failed to delete document", error);
    } finally {
      setIsDeleting(null);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="absolute inset-0 z-50 bg-black/50 backdrop-blur-sm"
          />
          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: 20 }}
            className="absolute z-50 top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-full max-w-lg glass-panel bg-study-900 border border-warm-border-strong rounded-2xl shadow-2xl overflow-hidden flex flex-col"
            style={{ maxHeight: "80vh" }}
          >
            {/* Header */}
            <div className="p-5 border-b border-warm-border flex items-center justify-between bg-warm-100">
              <div className="flex items-center gap-3">
                <Database className="text-amber-glow w-5 h-5" />
                <h2 className="text-lg font-semibold text-foreground">Study Sources</h2>
              </div>
              <button 
                onClick={onClose}
                className="p-1 rounded-lg text-foreground/40 hover:text-foreground hover:bg-warm-200 transition-colors"
              >
                <X size={20} />
              </button>
            </div>

            {/* Content */}
            <div className="p-5 overflow-y-auto flex-1 min-h-[300px]">
              {isLoading ? (
                <div className="flex flex-col items-center justify-center h-full text-foreground/40 gap-3">
                  <Loader2 className="w-8 h-8 animate-spin text-amber-glow" />
                  <p>Loading documents...</p>
                </div>
              ) : documents.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-foreground/40 gap-3">
                  <FileText className="w-12 h-12 text-foreground/15 mb-2" />
                  <p className="text-sm font-medium">No documents found</p>
                  <p className="text-xs text-center px-8">Upload files using the attachment icon in the chat input below to add them to your study sources.</p>
                </div>
              ) : (
                <div className="space-y-2">
                  {documents.map((doc) => (
                    <div 
                      key={doc} 
                      onClick={() => {
                        if (onSelectDocument) {
                          onSelectDocument(doc);
                          onClose();
                        }
                      }}
                      className={`flex items-center justify-between p-3 rounded-xl bg-warm-100 border border-warm-border hover:border-amber-glow/20 transition-colors group ${onSelectDocument ? 'cursor-pointer' : ''}`}
                    >
                      <div className="flex items-center gap-3 overflow-hidden">
                        <FileText className="w-5 h-5 text-amber-glow shrink-0" />
                        <span className="text-sm text-foreground/70 truncate">{doc}</span>
                      </div>
                      <button
                        onClick={(e) => { e.stopPropagation(); handleDelete(doc); }}
                        disabled={isDeleting === doc}
                        className="p-2 text-foreground/30 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-colors shrink-0"
                        title="Delete Document"
                      >
                        {isDeleting === doc ? (
                          <Loader2 className="w-4 h-4 animate-spin" />
                        ) : (
                          <Trash2 className="w-4 h-4" />
                        )}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
