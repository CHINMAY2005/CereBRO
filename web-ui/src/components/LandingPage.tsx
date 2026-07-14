"use client";

import { motion } from "framer-motion";
import { GraduationCap, Brain, Layers, FileText, ArrowRight, CheckCircle2, ChevronRight, BarChart3, Users } from "lucide-react";

interface LandingPageProps {
  onGetStarted: () => void;
}

export default function LandingPage({ onGetStarted }: LandingPageProps) {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.15,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        type: "spring" as const,
        stiffness: 100,
        damping: 15,
      },
    },
  };

  return (
    <div className="min-h-screen w-full bg-study-950 text-foreground overflow-y-auto overflow-x-hidden flex flex-col relative select-none scrollbar-hide">
      {/* Background Glows */}
      <div className="absolute top-[-10%] left-1/4 w-[60vw] h-[40vh] bg-amber-glow/5 blur-[130px] rounded-full pointer-events-none mix-blend-screen" />
      <div className="absolute bottom-[20%] right-[-10%] w-[50vw] h-[50vh] bg-sage/5 blur-[150px] rounded-full pointer-events-none mix-blend-screen" />

      {/* Header Navigation */}
      <header className="w-full max-w-7xl mx-auto px-6 py-6 flex items-center justify-between relative z-20">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-xl bg-gradient-to-br from-amber-glow/15 to-sage/15 border border-amber-glow/20 shadow-[0_0_15px_rgba(245,166,35,0.1)]">
            <GraduationCap className="w-6 h-6 text-amber-glow" />
          </div>
          <span className="font-serif font-bold text-lg tracking-wide text-gradient">CereBro</span>
        </div>

        <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-foreground/60">
          <a href="#features" className="hover:text-foreground transition-colors">Features</a>
          <a href="#methodology" className="hover:text-foreground transition-colors">Methodology</a>
          <a href="#oversight" className="hover:text-foreground transition-colors">Oversight</a>
        </nav>

        <button
          onClick={onGetStarted}
          className="px-5 py-2 text-xs font-semibold rounded-xl border border-warm-border/50 bg-warm-50/5 hover:bg-warm-50/10 transition-all active:scale-95 shadow-sm"
        >
          Sign In
        </button>
      </header>

      {/* Hero Section */}
      <main className="flex-1 max-w-5xl mx-auto px-6 pt-16 pb-20 text-center flex flex-col items-center justify-center relative z-10">
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate="visible"
          className="flex flex-col items-center"
        >
          {/* Badge */}
          <motion.div
            variants={itemVariants}
            className="flex items-center gap-2 px-3 py-1 rounded-full border border-amber-glow/20 bg-amber-glow/5 text-amber-glow text-[11px] font-bold tracking-wide uppercase mb-6"
          >
            <Brain className="w-3.5 h-3.5 animate-pulse" />
            Introducing CereBro 1.0
          </motion.div>

          {/* Heading */}
          <motion.h1
            variants={itemVariants}
            className="font-serif text-4xl sm:text-5xl md:text-6xl font-bold tracking-tight text-white leading-tight max-w-4xl"
          >
            Your Personalized AI <br />
            <span className="text-gradient">Learning Companion</span>
          </motion.h1>

          {/* Description */}
          <motion.p
            variants={itemVariants}
            className="mt-6 text-base sm:text-lg text-foreground/50 max-w-2xl font-light leading-relaxed"
          >
            Upload study materials to generate interactive mind maps, active recall flashcards, and adaptive diagnostic quizzes designed for your unique learning pace.
          </motion.p>

          {/* Call to Action */}
          <motion.div variants={itemVariants} className="mt-10 flex flex-col sm:flex-row gap-4">
            <button
              onClick={onGetStarted}
              className="px-8 py-3.5 bg-gradient-to-r from-amber-glow to-amber-bright text-study-950 font-bold rounded-2xl shadow-[0_0_30px_rgba(245,166,35,0.25)] hover:shadow-[0_0_35px_rgba(245,166,35,0.35)] transition-all flex items-center justify-center gap-2 group text-sm active:scale-[0.98]"
            >
              Start Learning Free
              <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
            </button>
            <a
              href="#features"
              className="px-8 py-3.5 border border-warm-border/40 hover:bg-warm-50/5 text-foreground/80 hover:text-foreground font-semibold rounded-2xl transition-all flex items-center justify-center gap-2 text-sm"
            >
              Explore Features
            </a>
          </motion.div>
        </motion.div>
      </main>

      {/* Features Grid Section */}
      <section id="features" className="w-full bg-study-900/40 border-t border-warm-border/30 py-24 select-none">
        <div className="max-w-6xl mx-auto px-6">
          <div className="text-center mb-16">
            <h2 className="font-serif text-3xl font-bold text-white mb-3">Structured for Mastery</h2>
            <p className="text-sm text-foreground/40 max-w-lg mx-auto">Four core pedagogical tools, aligned to maximize information retention and cognitive recall.</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Bento 1: Mind Map */}
            <motion.div
              whileHover={{ y: -5 }}
              className="p-8 rounded-3xl border border-warm-border/30 bg-study-950/60 backdrop-blur-md flex flex-col justify-between"
            >
              <div>
                <div className="w-10 h-10 rounded-2xl bg-amber-glow/10 border border-amber-glow/20 flex items-center justify-center text-amber-glow mb-6">
                  <Layers className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-white mb-2">Topological Mind Map</h3>
                <p className="text-sm text-foreground/45 leading-relaxed font-light">
                  Visualize connections between topics sorted dynamically by prerequisites. Complete tasks to light up nodes and unlock subsequent advanced subjects.
                </p>
              </div>
              <div className="mt-8 pt-4 border-t border-warm-border/10 flex items-center text-xs font-semibold text-amber-glow gap-1">
                Visual Roadmaps <ChevronRight className="w-3.5 h-3.5" />
              </div>
            </motion.div>

            {/* Bento 2: Adaptive Quiz */}
            <motion.div
              whileHover={{ y: -5 }}
              className="p-8 rounded-3xl border border-warm-border/30 bg-study-950/60 backdrop-blur-md flex flex-col justify-between"
            >
              <div>
                <div className="w-10 h-10 rounded-2xl bg-sage/10 border border-sage/20 flex items-center justify-center text-sage mb-6">
                  <Brain className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-white mb-2">Adaptive Assessments</h3>
                <p className="text-sm text-foreground/45 leading-relaxed font-light">
                  Start with baseline diagnostics, and watch quiz questions dynamically adapt in difficulty based on your active mastery score for each subtopic.
                </p>
              </div>
              <div className="mt-8 pt-4 border-t border-warm-border/10 flex items-center text-xs font-semibold text-sage gap-1">
                Active Recall Diagnostics <ChevronRight className="w-3.5 h-3.5" />
              </div>
            </motion.div>

            {/* Bento 3: Flashcards */}
            <motion.div
              whileHover={{ y: -5 }}
              className="p-8 rounded-3xl border border-warm-border/30 bg-study-950/60 backdrop-blur-md flex flex-col justify-between"
            >
              <div>
                <div className="w-10 h-10 rounded-2xl bg-amber-glow/10 border border-amber-glow/20 flex items-center justify-center text-amber-glow mb-6">
                  <FileText className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-white mb-2">Spaced Repetition Flashcards</h3>
                <p className="text-sm text-foreground/45 leading-relaxed font-light">
                  Powered by the FSRS active-learning algorithm. Generates bite-sized cards directly from your custom notes and schedules them to hit your optimal forget curve.
                </p>
              </div>
              <div className="mt-8 pt-4 border-t border-warm-border/10 flex items-center text-xs font-semibold text-amber-glow gap-1">
                FSRS Algorithmic Learning <ChevronRight className="w-3.5 h-3.5" />
              </div>
            </motion.div>

            {/* Bento 4: RAG Tutor */}
            <motion.div
              whileHover={{ y: -5 }}
              className="p-8 rounded-3xl border border-warm-border/30 bg-study-950/60 backdrop-blur-md flex flex-col justify-between"
            >
              <div>
                <div className="w-10 h-10 rounded-2xl bg-sage/10 border border-sage/20 flex items-center justify-center text-sage mb-6">
                  <CheckCircle2 className="w-5 h-5" />
                </div>
                <h3 className="text-lg font-bold text-white mb-2">Contextual AI Chat Tutor</h3>
                <p className="text-sm text-foreground/45 leading-relaxed font-light">
                  Have interactive conversations scoped strictly to your uploaded documents. Check search intents and reranking stats in real-time with RAG diagnostic logs.
                </p>
              </div>
              <div className="mt-8 pt-4 border-t border-warm-border/10 flex items-center text-xs font-semibold text-sage gap-1">
                Document-Scoped Chat <ChevronRight className="w-3.5 h-3.5" />
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Methodology Section */}
      <section id="methodology" className="w-full py-24 select-none">
        <div className="max-w-5xl mx-auto px-6 grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
          <div>
            <h2 className="font-serif text-3xl font-bold text-white mb-6">Designed with CogSci Principles</h2>
            <div className="space-y-4">
              <div className="flex gap-4">
                <CheckCircle2 className="w-5 h-5 text-amber-glow flex-shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-semibold text-white text-sm">Active Recall</h4>
                  <p className="text-xs text-foreground/45 mt-1">Forcing the brain to retrieve information strengthens neural paths far better than passive re-reading.</p>
                </div>
              </div>
              <div className="flex gap-4">
                <CheckCircle2 className="w-5 h-5 text-amber-glow flex-shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-semibold text-white text-sm">Spaced Repetition</h4>
                  <p className="text-xs text-foreground/45 mt-1">Reviewing material at exponential intervals halts the decay curve, solidifying concepts in long-term memory.</p>
                </div>
              </div>
              <div className="flex gap-4">
                <CheckCircle2 className="w-5 h-5 text-amber-glow flex-shrink-0 mt-0.5" />
                <div>
                  <h4 className="font-semibold text-white text-sm">Topological Scaffolding</h4>
                  <p className="text-xs text-foreground/45 mt-1">Organizing topics by hard prerequisite dependencies prevents knowledge gaps and ensures a strong baseline.</p>
                </div>
              </div>
            </div>
          </div>
          <div className="relative p-6 rounded-3xl border border-warm-border/30 bg-study-900/50 backdrop-blur-md flex flex-col justify-center gap-4">
             <div className="flex items-center justify-between border-b border-warm-border/10 pb-3">
               <span className="text-xs font-bold uppercase tracking-wider text-foreground/40">FSRS Spaced Repetition</span>
               <span className="text-2xs bg-amber-glow/15 text-amber-glow px-2 py-0.5 rounded-full font-bold">Engine Active</span>
             </div>
             <div className="space-y-2">
               <div className="h-2 w-full bg-study-950 rounded-full overflow-hidden">
                 <div className="h-full w-[85%] bg-gradient-to-r from-amber-glow to-amber-bright rounded-full" />
               </div>
               <div className="flex justify-between text-2xs text-foreground/40">
                 <span>Retention Target: 90%</span>
                 <span>Optimal Decay Point: Day 7</span>
               </div>
             </div>
          </div>
        </div>
      </section>

      {/* Parent Oversight Section */}
      <section id="oversight" className="w-full bg-study-900/40 border-t border-warm-border/30 py-24 select-none">
        <div className="max-w-5xl mx-auto px-6 grid grid-cols-1 md:grid-cols-2 gap-12 items-center">
          <div className="order-2 md:order-1 relative p-6 rounded-3xl border border-warm-border/30 bg-study-950/70 backdrop-blur-md flex flex-col gap-4">
             <div className="flex items-center gap-3">
               <div className="w-8 h-8 rounded-full bg-amber-glow/10 flex items-center justify-center text-amber-glow">
                 <BarChart3 className="w-4 h-4" />
               </div>
               <span className="text-sm font-bold text-white">Parent / Teacher Summary</span>
             </div>
             <div className="space-y-2 text-xs text-foreground/45 leading-relaxed font-light">
               <p className="border-l-2 border-amber-glow pl-3 py-1 bg-amber-glow/5 rounded-r-lg">
                 "Student is maintaining a 7-day study streak, mastering 12 topics in Quantum Physics."
               </p>
               <div className="grid grid-cols-2 gap-2 mt-4 text-center">
                 <div className="p-3 bg-study-900 rounded-xl border border-warm-border/10">
                   <div className="font-bold text-white text-base">12</div>
                   <div className="text-3xs text-foreground/40 mt-1 uppercase font-bold">Topics Mastered</div>
                 </div>
                 <div className="p-3 bg-study-900 rounded-xl border border-warm-border/10">
                   <div className="font-bold text-white text-base">2.5 hrs</div>
                   <div className="text-3xs text-foreground/40 mt-1 uppercase font-bold">Active Study Time</div>
                 </div>
               </div>
             </div>
          </div>
          <div className="order-1 md:order-2">
            <h2 className="font-serif text-3xl font-bold text-white mb-6">Empowering Parent & Teacher Support</h2>
            <p className="text-sm text-foreground/45 leading-relaxed font-light mb-6">
              A built-in Parent/Teacher View translates raw study metrics and flashcard repetitions into clear, actionable progress summaries. Keep educators updated on mastery gains and topic milestones without interrupting focus.
            </p>
            <button
              onClick={onGetStarted}
              className="text-sm font-semibold text-amber-glow flex items-center gap-1.5 hover:opacity-85 transition-opacity"
            >
              Get Started Now <ChevronRight className="w-4 h-4" />
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="w-full max-w-7xl mx-auto px-6 py-12 border-t border-warm-border/10 text-center text-xs text-foreground/30 mt-auto">
        &copy; {new Date().getFullYear()} CereBro. All rights reserved. CogSci-designed personalized study companion.
      </footer>
    </div>
  );
}
