"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { Users, BookCheck, TrendingUp, Clock, ShieldCheck, AlertTriangle } from "lucide-react";

interface ParentData {
  summary: string;
  mastered_topics: number;
  in_progress_topics: number;
  total_study_time_mins: number;
}

interface StudentProfile {
  name: string;
  interests: string[];
  current_subject: string;
  study_streak: number;
}

export default function ParentView() {
  const [data, setData] = useState<ParentData | null>(null);
  const [profile, setProfile] = useState<StudentProfile | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [parentRes, profileRes] = await Promise.all([
          authFetch(getApiUrl("/dashboard/parent")),
          authFetch(getApiUrl("/student/profile")),
        ]);
        const parentData = await parentRes.json();
        const profileData = await profileRes.json();
        setData(parentData);
        setProfile(profileData);
      } catch (err) {
        console.error("Failed to fetch parent data:", err);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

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
        className="max-w-4xl mx-auto"
      >
        {/* Header */}
        <div className="flex items-center gap-3 mb-8">
          <div className="p-3 rounded-xl bg-lavender/10 border border-lavender/15">
            <Users className="w-6 h-6 text-lavender" />
          </div>
          <div>
            <h2 className="font-serif text-3xl font-bold">
              Parent & Teacher <span className="text-gradient">Dashboard</span>
            </h2>
            <p className="text-foreground/40">
              Monitoring {profile?.name || "Student"}&apos;s progress in {profile?.current_subject || "Physics"}
            </p>
          </div>
        </div>

        {/* Stats Row */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border"
          >
            <div className="flex items-center gap-2 mb-2">
              <BookCheck className="w-4 h-4 text-sage" />
              <span className="text-sm text-foreground/40">Topics Mastered</span>
            </div>
            <p className="text-3xl font-bold text-sage">{data?.mastered_topics ?? 0}</p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border"
          >
            <div className="flex items-center gap-2 mb-2">
              <TrendingUp className="w-4 h-4 text-amber-glow" />
              <span className="text-sm text-foreground/40">In Progress</span>
            </div>
            <p className="text-3xl font-bold text-amber-glow">{data?.in_progress_topics ?? 0}</p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border"
          >
            <div className="flex items-center gap-2 mb-2">
              <Clock className="w-4 h-4 text-amber-bright" />
              <span className="text-sm text-foreground/40">Total Study Time</span>
            </div>
            <p className="text-3xl font-bold">
              {data?.total_study_time_mins ?? 0}
              <span className="text-lg text-foreground/30 font-normal ml-1">min</span>
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="p-5 rounded-2xl bg-warm-100 border border-warm-border"
          >
            <div className="flex items-center gap-2 mb-2">
              <ShieldCheck className="w-4 h-4 text-lavender" />
              <span className="text-sm text-foreground/40">Study Streak</span>
            </div>
            <p className="text-3xl font-bold text-lavender">
              {profile?.study_streak ?? 0}
              <span className="text-lg text-foreground/30 font-normal ml-1">days</span>
            </p>
          </motion.div>
        </div>

        {/* Summary Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="bg-warm-100 border border-warm-border p-6 rounded-2xl mb-6"
        >
          <h3 className="text-xl font-semibold mb-3 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-amber-glow" />
            Progress Summary
          </h3>
          <p className="text-foreground/50 leading-relaxed">{data?.summary || "No data available yet."}</p>
        </motion.div>

        {/* Student Info Card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="bg-warm-100 border border-warm-border p-6 rounded-2xl"
        >
          <h3 className="text-xl font-semibold mb-4">Student Profile</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-foreground/30 mb-1">Name</p>
              <p className="text-foreground font-medium">{profile?.name || "Student"}</p>
            </div>
            <div>
              <p className="text-sm text-foreground/30 mb-1">Current Subject</p>
              <p className="text-foreground font-medium">{profile?.current_subject || "N/A"}</p>
            </div>
            <div className="md:col-span-2">
              <p className="text-sm text-foreground/30 mb-2">Interests</p>
              <div className="flex flex-wrap gap-2">
                {(profile?.interests || []).length > 0 ? (
                  profile!.interests.map((interest) => (
                    <span
                      key={interest}
                      className="px-3 py-1 text-sm rounded-full bg-lavender/10 border border-lavender/15 text-lavender"
                    >
                      {interest}
                    </span>
                  ))
                ) : (
                  <span className="text-foreground/25 text-sm">No interests set</span>
                )}
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </div>
  );
}
