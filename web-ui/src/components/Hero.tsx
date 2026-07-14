"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useRef, useCallback } from "react";
import { motion } from "framer-motion";
import { Upload, Search, BookOpen, ArrowRight, Brain, Lightbulb, FileText } from "lucide-react";
import { cn } from "@/lib/utils";

const TOPIC_SUGGESTIONS = [
  {
    icon: <Brain className="w-5 h-5 text-amber-glow" />,
    title: "Assess My Knowledge",
    description: "Take a diagnostic quiz to find gaps",
    action: "diagnostic quiz",
  },
  {
    icon: <Lightbulb className="w-5 h-5 text-sage" />,
    title: "Explain a Concept",
    description: "e.g., Newton's Third Law, Photosynthesis",
    action: "explain",
  },
  {
    icon: <FileText className="w-5 h-5 text-lavender" />,
    title: "Review Flashcards",
    description: "Practice your due flashcards today",
    action: "flashcard",
  },
  {
    icon: <BookOpen className="w-5 h-5 text-amber-bright" />,
    title: "Continue My Roadmap",
    description: "Resume your personalized learning path",
    action: "learning",
  },
];

const containerVariants = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.08 },
  },
};

const itemVariants = {
  hidden: { opacity: 0, y: 16 },
  show: { opacity: 1, y: 0, transition: { type: "spring" as const, stiffness: 300, damping: 24 } },
};

export default function Hero({ onSelectPrompt, onFileUpload }: { onSelectPrompt: (prompt: string) => void; onFileUpload?: (files: FileList) => void }) {
  const [subjectInput, setSubjectInput] = useState("");
  const [isDragOver, setIsDragOver] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleSubjectSubmit = () => {
    if (subjectInput.trim()) {
      onSelectPrompt(`I want to study ${subjectInput.trim()}. Give me an overview and help me build a learning roadmap.`);
      setSubjectInput("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter") {
      e.preventDefault();
      handleSubjectSubmit();
    }
  };

  const handleFiles = useCallback((files: FileList | null) => {
    if (!files || files.length === 0) return;
    if (onFileUpload) {
      onFileUpload(files);
    } else {
      // Fallback: upload via the standard endpoint
      const formData = new FormData();
      for (let i = 0; i < files.length; i++) {
        formData.append("files", files[i]);
      }
      authFetch(getApiUrl("/upload"), { method: "POST", body: formData })
        .then((res) => {
          if (res.ok) {
            const names = Array.from(files).map((f) => f.name).join(", ");
            alert(`Successfully uploaded: ${names}`);
          } else {
            alert("Upload failed.");
          }
        })
        .catch(() => alert("Upload failed — is the backend running?"));
    }
  }, [onFileUpload]);

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
    handleFiles(e.dataTransfer.files);
  };

  return (
    <div className="flex-1 flex flex-col items-center justify-center p-6 w-full max-w-4xl mx-auto">
      {/* Hero Title */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
        className="text-center mb-10"
      >
        <h1 className="font-serif text-4xl md:text-5xl lg:text-6xl font-black mb-4 tracking-tight">
          What would you like to{" "}
          <span className="text-gradient">study</span>
          <span className="text-gradient">?</span>
        </h1>
        <p className="text-foreground/40 text-lg md:text-xl max-w-2xl mx-auto">
          Upload your study material or pick a subject to create a personalized learning roadmap.
        </p>
      </motion.div>

      {/* Upload + Subject Entry Row */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, delay: 0.15 }}
        className="w-full grid grid-cols-1 md:grid-cols-2 gap-4 mb-10"
      >
        {/* PDF Upload Dropzone */}
        <div
          onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
          onDragLeave={() => setIsDragOver(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
          className={cn(
            "relative flex flex-col items-center justify-center p-8 rounded-2xl border-2 border-dashed cursor-pointer transition-all duration-300 group min-h-[160px]",
            isDragOver
              ? "border-amber-glow bg-amber-glow/10 shadow-[0_0_30px_rgba(245,166,35,0.15)]"
              : "border-warm-border-strong bg-warm-100 hover:border-amber-glow/40 hover:bg-warm-200 hover:shadow-[0_0_20px_rgba(245,166,35,0.08)]"
          )}
        >
          <input
            ref={fileInputRef}
            type="file"
            className="hidden"
            accept=".pdf,.txt,.md,.csv,.json,.docx"
            multiple
            onChange={(e) => handleFiles(e.target.files)}
          />
          <div className={cn(
            "p-3 rounded-xl mb-3 transition-colors",
            isDragOver ? "bg-amber-glow/20" : "bg-warm-200 group-hover:bg-amber-glow/10"
          )}>
            <Upload className={cn("w-7 h-7 transition-colors", isDragOver ? "text-amber-glow" : "text-foreground/30 group-hover:text-amber-glow")} />
          </div>
          <p className="text-sm font-medium text-foreground/70 mb-1">Upload Study Material</p>
          <p className="text-xs text-foreground/30">PDF, TXT, DOCX, MD — drag & drop or click</p>
        </div>

        {/* Subject Input */}
        <div className="flex flex-col items-center justify-center p-8 rounded-2xl border border-warm-border bg-warm-100 min-h-[160px]">
          <div className="p-3 rounded-xl bg-warm-200 mb-3">
            <Search className="w-7 h-7 text-foreground/30" />
          </div>
          <p className="text-sm font-medium text-foreground/70 mb-3">Or enter a subject</p>
          <div className="flex w-full gap-2">
            <input
              type="text"
              value={subjectInput}
              onChange={(e) => setSubjectInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder="e.g., Quantum Physics, Organic Chemistry..."
              className="flex-1 bg-warm-200 border border-warm-border rounded-xl px-4 py-2.5 text-sm text-foreground placeholder:text-foreground/25 outline-none focus:border-amber-glow/40 transition-colors"
            />
            <button
              onClick={handleSubjectSubmit}
              disabled={!subjectInput.trim()}
              className={cn(
                "p-2.5 rounded-xl transition-all duration-300",
                subjectInput.trim()
                  ? "bg-gradient-to-br from-amber-glow to-sage text-study-900 shadow-[0_0_15px_rgba(245,166,35,0.25)] hover:shadow-[0_0_20px_rgba(245,166,35,0.4)] hover:scale-105"
                  : "bg-warm-200 text-foreground/25 cursor-not-allowed"
              )}
            >
              <ArrowRight size={20} strokeWidth={2.5} />
            </button>
          </div>
        </div>
      </motion.div>

      {/* Quick Start Suggestions */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 md:grid-cols-2 gap-3 w-full"
      >
        {TOPIC_SUGGESTIONS.map((item, i) => (
          <motion.button
            key={i}
            variants={itemVariants}
            onClick={() => onSelectPrompt(item.title + " " + item.description.toLowerCase())}
            whileHover={{ y: -3, scale: 1.01 }}
            whileTap={{ scale: 0.98 }}
            className="group relative flex items-center gap-4 p-4 text-left rounded-xl bg-warm-100 hover:bg-warm-200 transition-all border border-warm-border hover:border-warm-border-strong hover:shadow-[0_4px_20px_rgba(245,166,35,0.06)]"
          >
            <div className="p-2.5 rounded-xl bg-warm-200 border border-warm-border group-hover:border-warm-border-strong transition-colors flex-shrink-0">
              {item.icon}
            </div>
            <div>
              <h3 className="text-foreground font-medium text-sm mb-0.5 group-hover:text-amber-glow transition-colors">
                {item.title}
              </h3>
              <p className="text-xs text-foreground/35 line-clamp-1">
                {item.description}
              </p>
            </div>
          </motion.button>
        ))}
      </motion.div>
    </div>
  );
}
