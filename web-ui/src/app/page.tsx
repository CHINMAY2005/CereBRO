"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useCallback, useEffect } from "react";
import Sidebar from "@/components/Sidebar";
import Hero from "@/components/Hero";
import ChatArea, { Message } from "@/components/ChatArea";
import InputBar from "@/components/InputBar";
import HistoryModal from "@/components/HistoryModal";
import Dashboard from "@/components/Dashboard";
import FlashcardView from "@/components/FlashcardView";
import DiagnosticQuiz from "@/components/DiagnosticQuiz";
import LearningPath from "@/components/LearningPath";
import ParentView from "@/components/ParentView";
import AuthModal from "@/components/AuthModal";
import LandingPage from "@/components/LandingPage";
import { useChatWebSocket } from "@/hooks/useChatWebSocket";
import { motion, AnimatePresence } from "framer-motion";

export default function Home() {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean | null>(null);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const { messages, isGenerating, sendMessage, stopGeneration, clearChat, loadSession, attachedDocuments, toggleDocument, isSpeaking, stopSpeaking, sessionId } = useChatWebSocket();
  const [isHistoryModalOpen, setIsHistoryModalOpen] = useState(false);
  const [currentView, setCurrentView] = useState("chat");
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  useEffect(() => {
    if (typeof window !== "undefined") {
      const token = localStorage.getItem("cerebro_token");
      setIsAuthenticated(!!token);
    }
  }, []);

  useEffect(() => {
    if (sessionId) setRefreshTrigger(prev => prev + 1);
  }, [sessionId]);




  const handleSend = useCallback((text: string) => {
    sendMessage(text);
  }, [sendMessage]);

  const handleFileUpload = useCallback(async (files: FileList) => {
    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
      formData.append("files", files[i]);
    }
    try {
      const res = await authFetch(getApiUrl("/upload"), { method: "POST", body: formData });
      if (res.ok) {
        const data = await res.json();
        const uploadedNames = data.files || [];
        uploadedNames.forEach((name: string) => {
          if (!attachedDocuments.includes(name)) {
            toggleDocument(name);
          }
        });
        // We do not alert here to keep the UI smooth, 
        // they will see it attached in the input bar!
      } else {
        alert("Upload failed.");
      }
    } catch {
      alert("Upload failed — is the backend running?");
    }
  }, [attachedDocuments, toggleDocument]);

  const handleExportChat = useCallback(() => {
    if (messages.length === 0) {
      alert("No chat to export.");
      return;
    }
    const content = messages.map(m => `[${m.role.toUpperCase()}]\n${m.content}\n`).join("\n");
    const blob = new Blob([content], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `study-export-${new Date().toISOString().split('T')[0]}.txt`;
    a.click();
    URL.revokeObjectURL(url);
  }, [messages]);

  const renderView = () => {
    switch (currentView) {
      case "dashboard":
        return (
          <motion.div key="dashboard" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex-1 w-full h-full">
            <Dashboard />
          </motion.div>
        );
      case "flashcards":
        return (
          <motion.div key="flashcards" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex-1 w-full h-full">
            <FlashcardView />
          </motion.div>
        );
      case "learning-path":
        return (
          <motion.div key="learning-path" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex-1 w-full h-full">
            <LearningPath 
              onTopicSelect={(topic, documentName) => {
                setCurrentView("chat");
                if (documentName && !attachedDocuments.includes(documentName)) {
                  toggleDocument(documentName);
                }
                
                // Track backend progress
                authFetch(getApiUrl(`/dashboard/mastery/increment?topic_id=${encodeURIComponent(topic)}`), { method: "POST" })
                  .catch(e => console.error("Failed to increment mastery", e));
                  
                setTimeout(() => handleSend(`Teach me about: ${topic}.`), 100);
              }} 
            />
          </motion.div>
        );
      case "quiz":
        return (
          <motion.div key="quiz" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex-1 w-full h-full">
            <DiagnosticQuiz />
          </motion.div>
        );
      case "parent":
        return (
          <motion.div key="parent" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="flex-1 w-full h-full">
            <ParentView />
          </motion.div>
        );
      case "chat":
      default:
        if (messages.length === 0) {
          return (
            <motion.div 
              key="hero"
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95, filter: "blur(10px)" }}
              transition={{ duration: 0.4 }}
              className="flex-1 flex flex-col w-full h-full overflow-y-auto"
            >
              <Hero onSelectPrompt={(prompt) => {
                const p = prompt.toLowerCase();
                if (p.includes("quiz")) setCurrentView("quiz");
                else if (p.includes("flashcard")) setCurrentView("flashcards");
                else if (p.includes("learning") || p.includes("roadmap")) setCurrentView("learning-path");
                else handleSend(prompt);
              }} 
              onFileUpload={handleFileUpload}
              />
            </motion.div>
          );
        }
        return (
          <motion.div 
            key="chat"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex-1 flex flex-col w-full h-full overflow-hidden"
          >
            <ChatArea messages={messages} isGenerating={isGenerating} />
          </motion.div>
        );
    }
  };

  return (
    <div className="flex h-screen w-full overflow-hidden bg-study-900 text-foreground relative">
      {isAuthenticated === null ? (
        <div className="flex h-screen w-full items-center justify-center bg-study-950 text-white">
          <div className="w-10 h-10 border-4 border-amber-glow border-t-transparent rounded-full animate-spin" />
        </div>
      ) : !isAuthenticated ? (
        <>
          <LandingPage onGetStarted={() => setShowAuthModal(true)} />
          <AnimatePresence>
            {showAuthModal && (
              <AuthModal
                onSuccess={() => {
                  setIsAuthenticated(true);
                  setShowAuthModal(false);
                  setRefreshTrigger((prev) => prev + 1);
                }}
                onClose={() => setShowAuthModal(false)}
              />
            )}
          </AnimatePresence>
        </>
      ) : (
        <>
          {/* Background warm radial glow effect */}
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[80vw] h-[50vh] bg-amber-glow/8 blur-[120px] rounded-[100%] pointer-events-none opacity-40 mix-blend-screen" />
          
          <Sidebar 
            onNewChat={() => { clearChat(); setCurrentView("chat"); }} 
            onOpenHistory={() => setIsHistoryModalOpen(true)} 
            onExportChat={handleExportChat} 
            onSelectDocument={toggleDocument} 
            onSelectSession={(id) => { loadSession(id); setCurrentView("chat"); }}
            currentView={currentView}
            onSelectView={setCurrentView}
            refreshTrigger={refreshTrigger}
          />
          
          <main className="flex-1 flex flex-col relative z-10 w-full md:w-auto h-full overflow-hidden font-sans">
            {/* Top Gradient Border */}
            <div className="absolute top-0 left-0 w-full h-[1px] bg-gradient-to-r from-transparent via-amber-glow/20 to-transparent z-20" />

            <AnimatePresence mode="wait">
              {renderView()}
            </AnimatePresence>

            {currentView === "chat" && (
              <div className="w-full relative z-30 bg-gradient-to-t from-study-900 via-study-900/90 to-transparent pt-10">
                <InputBar
                  onSendMessage={handleSend}
                  isGenerating={isGenerating}
                  onStop={stopGeneration}
                  attachedDocuments={attachedDocuments}
                  onDocumentToggle={toggleDocument}
                  isSpeaking={isSpeaking}
                  onStopSpeaking={stopSpeaking}
                />
              </div>
            )}
          </main>

          <HistoryModal 
            isOpen={isHistoryModalOpen} 
            onClose={() => setIsHistoryModalOpen(false)} 
            onSelectSession={loadSession} 
          />
        </>
      )}
    </div>
  );
}
