"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Brain, CheckCircle2, XCircle, ChevronRight, Loader2, Trophy } from "lucide-react";

interface DiagnosticQuestion {
  id: string;
  text: string;
  options: string[];
  correct_option: string;
  topic: string;
  bloom_level: number;
  explanation: string;
}

interface QuizData {
  subject: string;
  questions: DiagnosticQuestion[];
}

type QuizPhase = "intro" | "loading" | "quiz" | "review" | "results";

export default function DiagnosticQuiz() {
  const [phase, setPhase] = useState<QuizPhase>("intro");
  const [quiz, setQuiz] = useState<QuizData | null>(null);
  const [currentQ, setCurrentQ] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState<string | null>(null);
  const [showExplanation, setShowExplanation] = useState(false);
  const [answers, setAnswers] = useState<{ topic: string; correct: boolean }[]>([]);
  const [submitting, setSubmitting] = useState(false);
  const [documents, setDocuments] = useState<string[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<string>("");

  useEffect(() => {
    authFetch(getApiUrl("/documents"))
      .then((res) => res.json())
      .then((data) => setDocuments(data.documents || []))
      .catch((err) => console.error("Failed to fetch documents:", err));
  }, []);

  const startQuiz = async () => {
    setPhase("loading");
    try {
      const url = selectedDoc ? getApiUrl(`/diagnostic/start?filename=${encodeURIComponent(selectedDoc)}`) : getApiUrl("/diagnostic/start");
      const res = await authFetch(url, { method: "POST" });
      const data = await res.json();
      if (data.questions && data.questions.length > 0) {
        setQuiz(data);
        setCurrentQ(0);
        setAnswers([]);
        setPhase("quiz");
      } else {
        // No questions generated — fallback gracefully
        setPhase("intro");
        alert("Could not generate quiz questions. Please check your API key and try again.");
      }
    } catch (err) {
      console.error("Failed to start diagnostic:", err);
      setPhase("intro");
    }
  };

  const handleSelectAnswer = (option: string) => {
    if (showExplanation) return; // Already answered
    setSelectedAnswer(option);
  };

  const handleConfirm = () => {
    if (!selectedAnswer || !quiz) return;
    const question = quiz.questions[currentQ];
    const isCorrect = selectedAnswer === question.correct_option;
    setAnswers([...answers, { topic: question.topic, correct: isCorrect }]);
    setShowExplanation(true);
  };

  const handleNext = () => {
    setSelectedAnswer(null);
    setShowExplanation(false);
    if (currentQ + 1 < (quiz?.questions.length || 0)) {
      setCurrentQ(currentQ + 1);
    } else {
      setPhase("results");
      submitAnswers();
    }
  };

  const submitAnswers = async () => {
    setSubmitting(true);
    try {
      const url = selectedDoc ? getApiUrl(`/diagnostic/submit?filename=${encodeURIComponent(selectedDoc)}`) : getApiUrl("/diagnostic/submit");
      await authFetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ answers }),
      });
    } catch (err) {
      console.error("Failed to submit diagnostic:", err);
    } finally {
      setSubmitting(false);
    }
  };

  const totalCorrect = answers.filter((a) => a.correct).length;
  const totalQuestions = quiz?.questions.length || 0;
  const score = totalQuestions > 0 ? Math.round((totalCorrect / totalQuestions) * 100) : 0;
  const question = quiz?.questions[currentQ];

  return (
    <div className="p-6 md:p-8 h-full flex flex-col items-center justify-center overflow-y-auto scrollbar-hide">
      <AnimatePresence mode="wait">
        {/* INTRO */}
        {phase === "intro" && (
          <motion.div
            key="intro"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="text-center max-w-lg"
          >
            <div className="w-20 h-20 mx-auto mb-6 rounded-full bg-gradient-to-br from-amber-glow/15 to-lavender/15 border border-amber-glow/25 flex items-center justify-center">
              <Brain className="w-10 h-10 text-amber-glow" />
            </div>
            <h2 className="font-serif text-3xl font-bold mb-3">
              <span className="text-gradient">Diagnostic</span> Quiz
            </h2>
            <p className="text-foreground/40 mb-2">High School Physics</p>
            <p className="text-foreground/30 text-sm mb-8 leading-relaxed">
              This short quiz will assess your knowledge on the subject. Select a specific document below if you want tailored questions!
            </p>
            {documents.length > 0 && (
              <div className="mb-6">
                <select
                  value={selectedDoc}
                  onChange={(e) => setSelectedDoc(e.target.value)}
                  className="w-full bg-warm-100 border border-warm-border rounded-xl px-4 py-3 text-sm focus:outline-none focus:border-amber-glow/50"
                  style={{ color: "black", background: "white" }}
                >
                  <option value="">General Subject</option>
                  {documents.map((doc) => (
                    <option key={doc} value={doc}>{doc}</option>
                  ))}
                </select>
              </div>
            )}
            <button
              onClick={startQuiz}
              className="px-8 py-3 rounded-xl bg-gradient-to-r from-amber-glow to-sage text-study-900 font-semibold hover:opacity-90 transition-all hover:shadow-[0_0_30px_rgba(245,166,35,0.2)]"
            >
              Start Quiz
            </button>
          </motion.div>
        )}

        {/* LOADING */}
        {phase === "loading" && (
          <motion.div
            key="loading"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="text-center"
          >
            <Loader2 className="w-12 h-12 text-amber-glow animate-spin mx-auto mb-4" />
            <p className="text-foreground/40">Generating personalized questions…</p>
            <p className="text-foreground/25 text-sm mt-1">This may take a moment</p>
          </motion.div>
        )}

        {/* QUIZ */}
        {phase === "quiz" && question && (
          <motion.div
            key={`q-${currentQ}`}
            initial={{ opacity: 0, x: 40 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -40 }}
            transition={{ type: "spring", stiffness: 300, damping: 30 }}
            className="w-full max-w-2xl"
          >
            {/* Progress */}
            <div className="flex items-center justify-between mb-6">
              <span className="text-foreground/30 text-sm uppercase tracking-wider">
                Question {currentQ + 1} of {totalQuestions}
              </span>
              <span className="text-xs px-3 py-1 rounded-full border border-amber-glow/25 text-amber-glow bg-amber-glow/10">
                {question.topic}
              </span>
            </div>
            <div className="w-full bg-warm-200 h-1 rounded-full mb-8 overflow-hidden">
              <motion.div
                animate={{ width: `${((currentQ + 1) / totalQuestions) * 100}%` }}
                className="h-1 bg-gradient-to-r from-amber-glow to-sage rounded-full"
              />
            </div>

            {/* Question Card */}
            <div className="bg-warm-100 border border-warm-border p-8 rounded-2xl mb-6">
              <p className="text-xs text-foreground/25 mb-3 uppercase tracking-wider">
                Bloom&apos;s Level {question.bloom_level}
              </p>
              <h3 className="text-xl md:text-2xl font-light leading-relaxed">{question.text}</h3>
            </div>

            {/* Options */}
            <div className="flex flex-col gap-3 mb-6">
              {question.options.map((option, i) => {
                const isSelected = selectedAnswer === option;
                const isCorrect = option === question.correct_option;
                const showResult = showExplanation;

                let borderClass = "border-warm-border hover:bg-warm-200";
                if (isSelected && !showResult) borderClass = "border-amber-glow bg-amber-glow/8";
                if (showResult && isCorrect) borderClass = "border-sage bg-sage/10";
                if (showResult && isSelected && !isCorrect) borderClass = "border-red-500 bg-red-500/10";

                return (
                  <button
                    key={i}
                    onClick={() => handleSelectAnswer(option)}
                    disabled={showExplanation}
                    className={`px-6 py-4 rounded-xl border text-left transition-all flex items-center gap-3 ${borderClass} disabled:cursor-default`}
                  >
                    <span className="w-7 h-7 rounded-full border border-warm-border-strong flex items-center justify-center text-xs text-foreground/35 flex-shrink-0">
                      {String.fromCharCode(65 + i)}
                    </span>
                    <span className="flex-1">{option}</span>
                    {showResult && isCorrect && <CheckCircle2 className="w-5 h-5 text-sage flex-shrink-0" />}
                    {showResult && isSelected && !isCorrect && <XCircle className="w-5 h-5 text-red-400 flex-shrink-0" />}
                  </button>
                );
              })}
            </div>

            {/* Explanation */}
            <AnimatePresence>
              {showExplanation && (
                <motion.div
                  initial={{ opacity: 0, height: 0 }}
                  animate={{ opacity: 1, height: "auto" }}
                  exit={{ opacity: 0, height: 0 }}
                  className="bg-warm-100 border border-warm-border rounded-xl p-5 mb-6 overflow-hidden"
                >
                  <p className="text-sm text-foreground/60 leading-relaxed">{question.explanation}</p>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Actions */}
            <div className="flex justify-end gap-3">
              {!showExplanation ? (
                <button
                  onClick={handleConfirm}
                  disabled={!selectedAnswer}
                  className="px-6 py-2.5 rounded-xl bg-warm-200 hover:bg-warm-300 transition-colors disabled:opacity-30 disabled:cursor-not-allowed flex items-center gap-2"
                >
                  Confirm <CheckCircle2 className="w-4 h-4" />
                </button>
              ) : (
                <button
                  onClick={handleNext}
                  className="px-6 py-2.5 rounded-xl bg-gradient-to-r from-amber-glow to-sage text-study-900 font-medium hover:opacity-90 transition-all flex items-center gap-2"
                >
                  {currentQ + 1 < totalQuestions ? "Next Question" : "See Results"} <ChevronRight className="w-4 h-4" />
                </button>
              )}
            </div>
          </motion.div>
        )}

        {/* RESULTS */}
        {phase === "results" && (
          <motion.div
            key="results"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0 }}
            className="text-center max-w-lg"
          >
            <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-gradient-to-br from-amber-glow/15 to-sage/15 border border-amber-glow/25 flex items-center justify-center">
              <Trophy className="w-12 h-12 text-amber-glow" />
            </div>
            <h2 className="font-serif text-3xl font-bold mb-2">Quiz Complete!</h2>
            <p className="text-5xl font-bold text-gradient my-6">{score}%</p>
            <p className="text-foreground/40 mb-2">
              You got <strong className="text-foreground">{totalCorrect}</strong> out of <strong className="text-foreground">{totalQuestions}</strong> correct
            </p>
            {submitting && <p className="text-foreground/25 text-sm">Updating your learning path…</p>}
            <p className="text-foreground/30 text-sm mt-4 leading-relaxed">
              Your mastery scores have been updated. Check your <strong className="text-foreground/50">Learning Path</strong> to see your personalized roadmap.
            </p>
            <div className="flex gap-3 justify-center mt-8">
              <button
                onClick={() => { setPhase("intro"); setQuiz(null); setAnswers([]); setCurrentQ(0); }}
                className="px-6 py-2.5 rounded-xl border border-warm-border hover:bg-warm-200 transition-colors"
              >
                Retake Quiz
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
