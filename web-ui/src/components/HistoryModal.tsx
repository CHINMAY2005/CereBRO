"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { X, MessageSquare, Trash2, Loader2, Edit2, Check, Clock } from "lucide-react";
import { cn } from "@/lib/utils";

interface ChatSession {
  id: string;
  title: string;
  updated_at: string;
}

interface HistoryModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectSession: (sessionId: string) => void;
}

export default function HistoryModal({ isOpen, onClose, onSelectSession }: HistoryModalProps) {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [isDeleting, setIsDeleting] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState("");

  useEffect(() => {
    let mounted = true;
    
    const fetchSessions = async () => {
      setIsLoading(true);
      try {
        const res = await authFetch(getApiUrl("/sessions"));
        const data = await res.json();
        if (mounted) setSessions(data.sessions || []);
      } catch (error) {
        console.error("Failed to fetch sessions", error);
      } finally {
        if (mounted) setIsLoading(false);
      }
    };

    if (isOpen) {
      fetchSessions();
    }
    
    return () => {
      mounted = false;
    };
  }, [isOpen]);

  const handleDelete = async (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation(); // prevent selecting the session
    if (!confirm("Are you sure you want to delete this study session?")) return;
    
    setIsDeleting(sessionId);
    try {
      const res = await authFetch(getApiUrl(`/sessions/${sessionId}`), {
        method: "DELETE"
      });
      if (res.ok) {
        setSessions(sessions.filter(s => s.id !== sessionId));
      } else {
        alert("Failed to delete session.");
      }
    } catch (error) {
      console.error("Failed to delete session", error);
    } finally {
      setIsDeleting(null);
    }
  };

  const handleRename = async (e: React.MouseEvent, session: ChatSession) => {
    e.stopPropagation();
    setEditingId(session.id);
    setEditTitle(session.title);
  };

  const submitRename = async (e: React.MouseEvent | React.FormEvent, sessionId: string) => {
    e.stopPropagation();
    e.preventDefault();
    if (!editTitle.trim()) {
      setEditingId(null);
      return;
    }

    try {
      const res = await authFetch(getApiUrl(`/sessions/${sessionId}`), {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: editTitle.trim() })
      });
      if (res.ok) {
        setSessions(sessions.map(s => s.id === sessionId ? { ...s, title: editTitle.trim() } : s));
      } else {
        alert("Failed to rename session.");
      }
    } catch (error) {
      console.error("Failed to rename session", error);
    } finally {
      setEditingId(null);
    }
  };

  const handleSelect = (sessionId: string) => {
    onSelectSession(sessionId);
    onClose();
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
                <Clock className="text-amber-glow w-5 h-5" />
                <h2 className="text-lg font-semibold text-foreground">Study History</h2>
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
                  <p>Loading history...</p>
                </div>
              ) : sessions.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-foreground/40 gap-3">
                  <MessageSquare className="w-12 h-12 text-foreground/15 mb-2" />
                  <p className="text-sm font-medium">No previous sessions</p>
                  <p className="text-xs text-center px-8">Your study history will appear here once you start learning.</p>
                </div>
              ) : (
                <div className="space-y-2">
                  {sessions.map((session) => (
                    <div 
                      key={session.id} 
                      onClick={() => handleSelect(session.id)}
                      className="flex items-center justify-between p-3 rounded-xl bg-warm-100 border border-warm-border hover:border-amber-glow/20 cursor-pointer transition-colors group"
                    >
                      <div className="flex items-center gap-3 overflow-hidden flex-1">
                        <MessageSquare className="w-5 h-5 text-amber-glow shrink-0" />
                        {editingId === session.id ? (
                          <form onSubmit={(e) => submitRename(e, session.id)} className="flex-1 flex items-center gap-2 mr-2">
                             <input 
                               type="text"
                               autoFocus
                               value={editTitle}
                               onChange={(e) => setEditTitle(e.target.value)}
                               onClick={(e) => e.stopPropagation()}
                               className="w-full bg-study-950 border border-amber-glow/30 rounded-md px-2 py-1 text-sm text-foreground outline-none"
                             />
                             <button type="submit" className="text-sage hover:text-sage-bright p-1">
                               <Check size={16} />
                             </button>
                          </form>
                        ) : (
                          <div className="flex flex-col overflow-hidden">
                            <span className="text-sm text-foreground/70 truncate font-medium">{session.title}</span>
                            <span className="text-xs text-foreground/30 truncate">{new Date(session.updated_at).toLocaleString()}</span>
                          </div>
                        )}
                      </div>
                      
                      {/* Actions */}
                      {editingId !== session.id && (
                        <div className="flex items-center opacity-0 group-hover:opacity-100 transition-opacity">
                          <button
                            onClick={(e) => handleRename(e, session)}
                            className="p-2 text-foreground/30 hover:text-amber-glow hover:bg-warm-200 rounded-lg transition-colors shrink-0"
                            title="Rename Session"
                          >
                            <Edit2 className="w-4 h-4" />
                          </button>
                          <button
                            onClick={(e) => handleDelete(e, session.id)}
                            disabled={isDeleting === session.id}
                            className="p-2 text-foreground/30 hover:text-red-400 hover:bg-red-500/10 rounded-lg transition-colors shrink-0"
                            title="Delete Session"
                          >
                            {isDeleting === session.id ? (
                              <Loader2 className="w-4 h-4 animate-spin" />
                            ) : (
                              <Trash2 className="w-4 h-4" />
                            )}
                          </button>
                        </div>
                      )}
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
