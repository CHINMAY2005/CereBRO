"use client";
import { getApiUrl } from "../config";

import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plus, MessageSquare, BookOpen, FileText, ChevronRight, ChevronLeft, GraduationCap, Pencil, Brain, BarChart3, Layers, Users, Clock } from "lucide-react";
import { cn } from "@/lib/utils";
import DocumentModal from "./DocumentModal";

interface RecentChat {
  id: string;
  title: string;
  updated_at: string;
}

export default function Sidebar({
  onNewChat,
  onOpenHistory,
  onExportChat,
  onSelectDocument,
  onSelectSession,
  currentView = "chat",
  onSelectView,
  refreshTrigger,
}: {
  onNewChat?: () => void;
  onOpenHistory?: () => void;
  onExportChat?: () => void;
  onSelectDocument?: (doc: string | null) => void;
  onSelectSession?: (sessionId: string) => void;
  currentView?: string;
  onSelectView?: (view: string) => void;
  refreshTrigger?: number;
}) {
  const [isCollapsed, setIsCollapsed] = useState(false);
  const [isDocModalOpen, setIsDocModalOpen] = useState(false);

  // Editable name — persisted in localStorage
  const [userName, setUserName] = useState("Satwik");
  const [isEditingName, setIsEditingName] = useState(false);
  const nameInputRef = useRef<HTMLInputElement>(null);

  // Recent chats — fetched from backend
  const [recentChats, setRecentChats] = useState<RecentChat[]>([]);

  useEffect(() => {
    const saved = localStorage.getItem("cerebro_user_name");
    if (saved) setUserName(saved);
  }, []);

  // Fetch recent chats on mount and whenever a new chat starts
  useEffect(() => {
    const fetchRecent = async () => {
      try {
        const res = await fetch(getApiUrl("/sessions"));
        const data = await res.json();
        const sessions: RecentChat[] = data.sessions || [];
        // Show the 5 most recent
        setRecentChats(sessions.slice(0, 5));
      } catch {
        // Backend not reachable — silent fail
      }
    };
    fetchRecent();

    // Refresh every 10 seconds to pick up new chats
    const interval = setInterval(fetchRecent, 10000);
    return () => clearInterval(interval);
  }, [refreshTrigger]);

  const handleNameSave = () => {
    const trimmed = userName.trim();
    if (trimmed) {
      setUserName(trimmed);
      localStorage.setItem("cerebro_user_name", trimmed);
    } else {
      setUserName("Satwik");
      localStorage.setItem("cerebro_user_name", "Satwik");
    }
    setIsEditingName(false);
  };

  const startEditing = () => {
    setIsEditingName(true);
    setTimeout(() => nameInputRef.current?.focus(), 50);
  };

  return (
    <motion.aside
      initial={{ width: 280 }}
      animate={{ width: isCollapsed ? 80 : 280 }}
      transition={{ type: "spring", stiffness: 300, damping: 30 }}
      className="h-screen flex flex-col border-r border-warm-border bg-study-950/80 backdrop-blur-xl rounded-none absolute md:relative z-20 overflow-hidden"
    >
      {/* Header & Logo */}
      <div className="p-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="relative flex items-center justify-center p-2 rounded-xl bg-gradient-to-br from-amber-glow/15 to-sage/15 border border-amber-glow/25 shadow-[0_0_15px_rgba(245,166,35,0.15)]">
            <GraduationCap className="w-6 h-6 text-amber-glow" />
          </div>
          <AnimatePresence>
            {!isCollapsed && (
              <motion.span
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -10 }}
                className="font-serif font-bold text-lg tracking-wide text-gradient whitespace-nowrap"
              >
                CereBro
              </motion.span>
            )}
          </AnimatePresence>
        </div>
        
        {/* Always visible collapse toggle */}
        <button 
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="p-2 rounded-full hover:bg-warm-200 transition-colors text-foreground/60"
        >
          {isCollapsed ? <ChevronRight size={18} /> : <ChevronLeft size={18} />}
        </button>
      </div>

      {/* New Study Session Button */}
      <div className="px-4 py-3">
        <button 
          onClick={onNewChat}
          className={cn(
            "w-full relative group overflow-hidden rounded-xl p-[1px] transition-all duration-300 hover:shadow-[0_0_20px_rgba(245,166,35,0.2)]",
            isCollapsed ? "aspect-square" : "h-12"
          )}
        >
          <span className="absolute inset-0 bg-gradient-to-r from-amber-glow via-amber-bright to-sage opacity-60 group-hover:opacity-100 transition-opacity" />
          <div className={cn(
            "relative h-full w-full bg-study-900 rounded-[11px] flex items-center justify-center gap-2 group-hover:bg-transparent transition-all duration-300",
            !isCollapsed && "px-4 justify-start"
          )}>
            <Plus className={cn("w-5 h-5 text-white flex-shrink-0", isCollapsed ? "" : "group-hover:text-white text-amber-glow")} />
            {!isCollapsed && <span className="font-semibold text-white whitespace-nowrap">New Study Session</span>}
          </div>
        </button>
      </div>

      {/* Navigation */}
      <div className="flex-1 overflow-y-auto px-3 py-4 space-y-6 scrollbar-hide">
        {/* Recent Study Sessions — live from backend */}
        <div>
          {!isCollapsed && <h3 className="px-3 mb-2 text-xs font-semibold text-foreground/35 uppercase tracking-wider">Recent Sessions</h3>}
          <div className="space-y-1">
            {recentChats.length === 0 ? (
              !isCollapsed && <div className="px-3 py-2 text-sm text-foreground/30 italic">No recent sessions</div>
            ) : (
              recentChats.map((chat) => (
                <button
                  key={chat.id}
                  onClick={() => onSelectSession?.(chat.id)}
                  className="w-full flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-warm-200 text-foreground/60 hover:text-foreground transition-colors group"
                  title={chat.title}
                >
                  <MessageSquare size={16} className="text-foreground/30 group-hover:text-amber-glow transition-colors flex-shrink-0" />
                  {!isCollapsed && (
                    <span className="text-sm truncate whitespace-nowrap">{chat.title}</span>
                  )}
                </button>
              ))
            )}
          </div>
        </div>

        {/* Study Tools section */}
        <div>
           {!isCollapsed && <h3 className="px-3 mb-2 text-xs font-semibold text-foreground/35 uppercase tracking-wider">Study Tools</h3>}
           <div className="space-y-1">
            <button onClick={() => onSelectView?.("chat")} className={cn("w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 transition-colors group", currentView === "chat" ? "bg-amber-glow/10 text-foreground" : "text-foreground/60 hover:text-foreground")}>
                <BookOpen size={18} className={cn("transition-colors flex-shrink-0", currentView === "chat" ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Tutor Chat</span>}
            </button>
            <button onClick={() => onSelectView?.("learning-path")} className={cn("w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 transition-colors group", currentView === "learning-path" ? "bg-amber-glow/10 text-foreground" : "text-foreground/60 hover:text-foreground")}>
                <Layers size={18} className={cn("transition-colors flex-shrink-0", currentView === "learning-path" ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">My Learning Path</span>}
            </button>
            <button onClick={() => onSelectView?.("flashcards")} className={cn("w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 transition-colors group", currentView === "flashcards" ? "bg-amber-glow/10 text-foreground" : "text-foreground/60 hover:text-foreground")}>
                <FileText size={18} className={cn("transition-colors flex-shrink-0", currentView === "flashcards" ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Flashcards</span>}
            </button>
            <button onClick={() => onSelectView?.("dashboard")} className={cn("w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 transition-colors group", currentView === "dashboard" ? "bg-amber-glow/10 text-foreground" : "text-foreground/60 hover:text-foreground")}>
                <BarChart3 size={18} className={cn("transition-colors flex-shrink-0", currentView === "dashboard" ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Progress Dashboard</span>}
            </button>
            <button onClick={() => onSelectView?.("quiz")} className={cn("w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 transition-colors group", currentView === "quiz" ? "bg-amber-glow/10 text-foreground" : "text-foreground/60 hover:text-foreground")}>
                <Brain size={18} className={cn("transition-colors flex-shrink-0", currentView === "quiz" ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Diagnostic Quiz</span>}
            </button>
            <button onClick={() => onSelectView?.("parent")} className={cn("w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 transition-colors group", currentView === "parent" ? "bg-amber-glow/10 text-foreground" : "text-foreground/60 hover:text-foreground")}>
                <Users size={18} className={cn("transition-colors flex-shrink-0", currentView === "parent" ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Parent / Teacher</span>}
            </button>
            <button onClick={() => onOpenHistory?.()} className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 text-foreground/60 hover:text-foreground transition-colors group">
                <Clock size={18} className="text-foreground/30 flex-shrink-0 group-hover:text-amber-glow transition-colors" />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Study History</span>}
            </button>
            <button onClick={() => setIsDocModalOpen(true)} className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-warm-200 text-foreground/60 hover:text-foreground transition-colors group">
                <FileText size={18} className="text-foreground/30 flex-shrink-0 group-hover:text-amber-glow transition-colors" />
                {!isCollapsed && <span className="text-sm whitespace-nowrap">Study Sources</span>}
            </button>
           </div>
        </div>
      </div>

      {/* Footer Profile — editable name */}
      <div className="p-4 border-t border-warm-border">
        <div className="w-full flex items-center gap-3 p-2 rounded-xl">
          <div className="w-9 h-9 rounded-full bg-gradient-to-br from-amber-glow to-sage flex items-center justify-center border border-white/20 shadow-[0_0_10px_rgba(245,166,35,0.25)] flex-shrink-0">
            <span className="font-bold text-study-900 text-sm">{userName.charAt(0).toUpperCase()}</span>
          </div>
          {!isCollapsed && (
            <div className="flex-1 min-w-0 flex items-center gap-2">
              {isEditingName ? (
                <input
                  ref={nameInputRef}
                  type="text"
                  value={userName}
                  onChange={(e) => setUserName(e.target.value)}
                  onBlur={handleNameSave}
                  onKeyDown={(e) => { if (e.key === "Enter") handleNameSave(); if (e.key === "Escape") { setIsEditingName(false); } }}
                  className="bg-warm-200 border border-amber-glow/30 rounded-md px-2 py-1 text-sm text-foreground outline-none focus:border-amber-glow w-full transition-colors"
                  maxLength={20}
                />
              ) : (
                <div className="flex items-center gap-2 group cursor-pointer" onClick={startEditing}>
                  <span className="text-sm font-semibold text-foreground truncate">{userName}</span>
                  <Pencil size={13} className="text-foreground/30 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0" />
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <DocumentModal isOpen={isDocModalOpen} onClose={() => setIsDocModalOpen(false)} onSelectDocument={onSelectDocument} />

    </motion.aside>
  );
}
