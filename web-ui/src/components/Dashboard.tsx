"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { TrendingUp, Clock, Flame, BookOpen, Award, BarChart3 } from "lucide-react";

interface ProgressData {
  mastery: Record<string, number>;
  study_streak: number;
  total_study_time: number;
  subject: string;
}

const getMasteryColor = (score: number) => {
  if (score >= 0.8) return "from-sage to-sage-bright";
  if (score >= 0.5) return "from-amber-glow to-amber-bright";
  if (score > 0) return "from-amber-500 to-orange-400";
  return "from-gray-600 to-gray-500";
};

const getMasteryLabel = (score: number) => {
  if (score >= 0.8) return "Mastered";
  if (score >= 0.5) return "In Progress";
  if (score > 0) return "Developing";
  return "Not Started";
};

export default function Dashboard() {
  const [progress, setProgress] = useState<ProgressData | null>(null);
  const [loading, setLoading] = useState(true);
  const [documents, setDocuments] = useState<string[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<string>("");

  useEffect(() => {
    authFetch(getApiUrl("/documents"))
      .then((res) => res.json())
      .then((data) => setDocuments(data.documents || []))
      .catch((err) => console.error("Failed to fetch documents:", err));
  }, []);

  useEffect(() => {
    const fetchProgress = async () => {
      try {
        setLoading(true);
        const url = selectedDoc ? getApiUrl(`/dashboard/progress?filename=${encodeURIComponent(selectedDoc)}`) : getApiUrl("/dashboard/progress");
        const res = await authFetch(url);
        const data = await res.json();
        setProgress(data);
      } catch (err) {
        console.error("Failed to fetch dashboard:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchProgress();
  }, [selectedDoc]);

  const masteryEntries = Object.entries(progress?.mastery || {});
  const avgMastery = masteryEntries.length > 0
    ? masteryEntries.reduce((sum, [, v]) => sum + v, 0) / masteryEntries.length
    : 0;
  const masteredCount = masteryEntries.filter(([, v]) => v >= 0.8).length;
  const totalStudyMins = progress?.total_study_time
    ? Math.round(progress.total_study_time / 60)
    : 0;

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="w-8 h-8 border-2 border-amber-glow border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="p-6 md:p-8 h-full overflow-y-auto scrollbar-hide">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        {/* Header */}
        <div className="mb-8 flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <h2 className="font-serif text-3xl font-bold mb-1">
              Progress <span className="text-gradient">Dashboard</span>
            </h2>
            <p className="text-foreground/40">{progress?.subject || "General Overview"}</p>
          </div>
          {documents.length > 0 && (
            <select
              value={selectedDoc}
              onChange={(e) => setSelectedDoc(e.target.value)}
              className="bg-warm-100 border border-warm-border rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-amber-glow/50 min-w-[200px]"
              style={{ color: "black", background: "white" }}
            >
              <option value="">General Overview</option>
              {documents.map((doc) => (
                <option key={doc} value={doc}>{doc}</option>
              ))}
            </select>
          )}
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-10">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border hover:border-amber-glow/20 transition-colors group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2 rounded-xl bg-amber-glow/10 group-hover:bg-amber-glow/15 transition-colors">
                <BarChart3 className="w-5 h-5 text-amber-glow" />
              </div>
              <span className="text-sm text-foreground/40">Overall Mastery</span>
            </div>
            <p className="text-3xl font-bold">{Math.round(avgMastery * 100)}%</p>
            <div className="w-full bg-warm-200 h-1.5 rounded-full mt-3">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${avgMastery * 100}%` }}
                transition={{ duration: 1, ease: "easeOut" }}
                className="bg-gradient-to-r from-amber-glow to-sage h-1.5 rounded-full"
              />
            </div>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border hover:border-lavender/20 transition-colors group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2 rounded-xl bg-lavender/10 group-hover:bg-lavender/15 transition-colors">
                <Flame className="w-5 h-5 text-lavender" />
              </div>
              <span className="text-sm text-foreground/40">Study Streak</span>
            </div>
            <p className="text-3xl font-bold">
              {progress?.study_streak || 0}
              <span className="text-lg text-foreground/30 font-normal ml-1">days</span>
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border hover:border-sage/20 transition-colors group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2 rounded-xl bg-sage/10 group-hover:bg-sage/15 transition-colors">
                <Award className="w-5 h-5 text-sage" />
              </div>
              <span className="text-sm text-foreground/40">Topics Mastered</span>
            </div>
            <p className="text-3xl font-bold">
              {masteredCount}
              <span className="text-lg text-foreground/30 font-normal ml-1">/ {masteryEntries.length || "–"}</span>
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border hover:border-amber-bright/20 transition-colors group"
          >
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2 rounded-xl bg-amber-bright/10 group-hover:bg-amber-bright/15 transition-colors">
                <Clock className="w-5 h-5 text-amber-bright" />
              </div>
              <span className="text-sm text-foreground/40">Study Time</span>
            </div>
            <p className="text-3xl font-bold">
              {totalStudyMins}
              <span className="text-lg text-foreground/30 font-normal ml-1">min</span>
            </p>
          </motion.div>
        </div>

        {/* Topic Mastery Breakdown */}
        <div className="bg-warm-100 border border-warm-border rounded-2xl p-6">
          <div className="flex items-center gap-3 mb-6">
            <BookOpen className="w-5 h-5 text-amber-glow" />
            <h3 className="text-xl font-semibold">Topic Mastery Breakdown</h3>
          </div>

          {masteryEntries.length === 0 ? (
            <div className="text-center py-12">
              <TrendingUp className="w-12 h-12 text-foreground/15 mx-auto mb-4" />
              <p className="text-foreground/35 text-lg mb-2">No mastery data yet</p>
              <p className="text-foreground/25 text-sm">Take a diagnostic quiz to get started!</p>
            </div>
          ) : (
            <div className="space-y-4">
              {masteryEntries.map(([topic, score], index) => (
                <motion.div
                  key={topic}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.1 * index }}
                  className="group"
                >
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-sm font-medium text-foreground/70 group-hover:text-foreground transition-colors">{topic}</span>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs px-2 py-0.5 rounded-full border ${
                        score >= 0.8 ? "border-sage/30 text-sage bg-sage/10" :
                        score >= 0.5 ? "border-amber-glow/30 text-amber-glow bg-amber-glow/10" :
                        score > 0 ? "border-amber-500/30 text-amber-400 bg-amber-500/10" :
                        "border-warm-border text-foreground/30 bg-warm-100"
                      }`}>
                        {getMasteryLabel(score)}
                      </span>
                      <span className="text-sm text-foreground/40 w-10 text-right">{Math.round(score * 100)}%</span>
                    </div>
                  </div>
                  <div className="w-full bg-warm-200 h-2 rounded-full overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${score * 100}%` }}
                      transition={{ duration: 0.8, delay: 0.1 * index, ease: "easeOut" }}
                      className={`h-2 rounded-full bg-gradient-to-r ${getMasteryColor(score)}`}
                    />
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </motion.div>
    </div>
  );
}
