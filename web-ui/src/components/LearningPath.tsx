"use client";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { MapPin, CheckCircle2, Circle, Lock, ChevronRight, BookOpen, Loader2, MessageSquareShare } from "lucide-react";

interface PathTopic {
  name: string;
  status: string; // "mastered" | "in-progress" | "not-started"
  score: number;
  description: string;
  bloom_level: number;
}

interface PathData {
  path: PathTopic[];
  subject: string;
}

const statusConfig: Record<string, { icon: React.ReactNode; color: string; dotColor: string; label: string }> = {
  mastered: {
    icon: <CheckCircle2 className="w-5 h-5" />,
    color: "text-sage",
    dotColor: "bg-sage border-sage-bright shadow-[0_0_10px_rgba(124,185,139,0.3)]",
    label: "Mastered",
  },
  "in-progress": {
    icon: <BookOpen className="w-5 h-5" />,
    color: "text-amber-glow",
    dotColor: "bg-amber-glow border-amber-bright shadow-[0_0_10px_rgba(245,166,35,0.3)]",
    label: "In Progress",
  },
  "not-started": {
    icon: <Circle className="w-5 h-5" />,
    color: "text-foreground/25",
    dotColor: "bg-foreground/15 border-foreground/25",
    label: "Not Started",
  },
};

const bloomLabels: Record<number, string> = {
  1: "Remember",
  2: "Understand",
  3: "Apply",
  4: "Analyze",
  5: "Evaluate",
  6: "Create",
};

interface LearningPathProps {
  onTopicSelect?: (topic: string, documentName: string) => void;
}

export default function LearningPath({ onTopicSelect }: LearningPathProps) {
  const [data, setData] = useState<PathData | null>(null);
  const [loading, setLoading] = useState(true);
  const [documents, setDocuments] = useState<string[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<string>("");

  useEffect(() => {
    fetch("http://127.0.0.1:8000/documents")
      .then((res) => res.json())
      .then((data) => setDocuments(data.documents || []))
      .catch((err) => console.error("Failed to fetch documents:", err));
  }, []);

  useEffect(() => {
    const fetchPath = async () => {
      setLoading(true);
      try {
        const url = selectedDoc ? `http://127.0.0.1:8000/learning-path?filename=${encodeURIComponent(selectedDoc)}` : "http://127.0.0.1:8000/learning-path";
        const res = await fetch(url);
        const d = await res.json();
        setData(d);
      } catch (err) {
        console.error("Failed to fetch learning path:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchPath();
  }, [selectedDoc]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="w-8 h-8 border-2 border-amber-glow border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const topics = data?.path || [];

  return (
    <div className="p-6 md:p-8 h-full overflow-y-auto scrollbar-hide">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="max-w-3xl mx-auto"
      >
        {/* Header */}
        <div className="mb-10 flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h2 className="font-serif text-3xl font-bold mb-1">
              My <span className="text-gradient">Learning Path</span>
            </h2>
            <p className="text-foreground/40">{data?.subject || "General Subject"}</p>
          </div>
          {documents.length > 0 && (
            <select
              value={selectedDoc}
              onChange={(e) => setSelectedDoc(e.target.value)}
              className="bg-warm-100 border border-warm-border rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-amber-glow/50 min-w-[200px]"
              style={{ color: "black", background: "white" }}
            >
              <option value="">General Subject</option>
              {documents.map((doc) => (
                <option key={doc} value={doc}>{doc}</option>
              ))}
            </select>
          )}
        </div>

        {topics.length === 0 ? (
          <div className="text-center py-20">
            <MapPin className="w-12 h-12 text-foreground/15 mx-auto mb-4" />
            <p className="text-foreground/35 text-lg mb-2">No learning path yet</p>
            <p className="text-foreground/25 text-sm">Take a diagnostic quiz to generate your personalized roadmap.</p>
          </div>
        ) : (
          <div className="relative ml-5">
            {/* Vertical line */}
            <div className="absolute left-0 top-0 bottom-0 w-[2px] bg-gradient-to-b from-amber-glow/25 via-sage/15 to-foreground/5" />

            {topics.map((topic, index) => {
              const config = statusConfig[topic.status] || statusConfig["not-started"];
              const isActive = topic.status === "in-progress";

              return (
                <motion.div
                  key={topic.name}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.08 * index }}
                  className={`relative pl-10 pb-10 last:pb-0 group`}
                >
                  {/* Dot on timeline */}
                  <div className={`absolute left-[-7px] top-1.5 w-4 h-4 rounded-full border-2 border-study-900 ${config.dotColor} transition-all`} />

                  {/* Card */}
                  <div
                    onClick={() => {
                      if (onTopicSelect) {
                        onTopicSelect(topic.name, selectedDoc);
                      }
                    }}
                    className={`p-5 rounded-2xl border transition-all cursor-pointer hover:border-amber-glow/50 group ${
                      isActive
                        ? "bg-amber-glow/5 border-amber-glow/15 hover:border-amber-glow/30 shadow-[0_0_20px_rgba(245,166,35,0.04)]"
                        : topic.status === "mastered"
                        ? "bg-sage/5 border-sage/10 hover:border-sage/20"
                        : "bg-warm-100 border-warm-border hover:border-warm-border-strong"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <h3 className={`text-lg font-semibold flex items-center gap-2 ${topic.status === "not-started" ? "text-foreground/35" : "text-foreground"}`}>
                            {topic.name}
                            <MessageSquareShare className="w-4 h-4 text-transparent group-hover:text-amber-glow transition-colors" />
                          </h3>
                          {isActive && (
                            <span className="w-2 h-2 rounded-full bg-amber-glow animate-pulse" />
                          )}
                        </div>
                        <p className="text-sm text-foreground/35 leading-relaxed mb-3">{topic.description}</p>
                        <div className="flex items-center gap-3 flex-wrap">
                          <span className={`text-xs flex items-center gap-1 ${config.color}`}>
                            {config.icon}
                            {config.label}
                            {topic.score > 0 && ` (${Math.round(topic.score * 100)}%)`}
                          </span>
                          <span className="text-xs text-foreground/15 px-2 py-0.5 rounded-full border border-warm-border">
                            Bloom&apos;s L{topic.bloom_level}: {bloomLabels[topic.bloom_level] || "Unknown"}
                          </span>
                        </div>
                      </div>

                      {/* Mastery ring */}
                      {topic.score > 0 && (
                        <div className="relative w-12 h-12 flex-shrink-0">
                          <svg className="w-12 h-12 -rotate-90" viewBox="0 0 36 36">
                            <circle cx="18" cy="18" r="15.9" fill="none" stroke="rgba(255,248,235,0.06)" strokeWidth="2.5" />
                            <motion.circle
                              cx="18" cy="18" r="15.9"
                              fill="none"
                              stroke={topic.status === "mastered" ? "#7CB98B" : "#F5A623"}
                              strokeWidth="2.5"
                              strokeLinecap="round"
                              strokeDasharray="100"
                              initial={{ strokeDashoffset: 100 }}
                              animate={{ strokeDashoffset: 100 - topic.score * 100 }}
                              transition={{ duration: 1, delay: 0.1 * index }}
                            />
                          </svg>
                          <span className="absolute inset-0 flex items-center justify-center text-xs font-bold">
                            {Math.round(topic.score * 100)}
                          </span>
                        </div>
                      )}
                    </div>
                  </div>
                </motion.div>
              );
            })}
          </div>
        )}
      </motion.div>
    </div>
  );
}
