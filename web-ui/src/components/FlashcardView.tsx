"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { RotateCcw, ChevronRight, Inbox, Sparkles } from "lucide-react";

interface FlashcardData {
  id: number;
  front: string;
  back: string;
  topic_id: number | null;
  due: string | null;
  reps: number;
  state: number;
}

const RATINGS = [
  { key: "again", label: "Again", color: "bg-red-500/15 text-red-300 border-red-500/25 hover:bg-red-500/25" },
  { key: "hard", label: "Hard", color: "bg-amber-500/15 text-amber-300 border-amber-500/25 hover:bg-amber-500/25" },
  { key: "good", label: "Good", color: "bg-sage/15 text-sage border-sage/25 hover:bg-sage/25" },
  { key: "easy", label: "Easy", color: "bg-amber-glow/15 text-amber-glow border-amber-glow/25 hover:bg-amber-glow/25" },
];

export default function FlashcardView() {
  const [cards, setCards] = useState<FlashcardData[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [loading, setLoading] = useState(true);
  const [reviewingId, setReviewingId] = useState<number | null>(null);
  const [documents, setDocuments] = useState<string[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<string>("");
  const [generating, setGenerating] = useState(false);

  useEffect(() => {
    authFetch(getApiUrl("/documents"))
      .then((res) => res.json())
      .then((data) => setDocuments(data.documents || []))
      .catch((err) => console.error("Failed to fetch documents:", err));
  }, []);

  useEffect(() => {
    fetchDueCards();
  }, [selectedDoc]);

  const fetchDueCards = async () => {
    setLoading(true);
    try {
      const url = selectedDoc ? getApiUrl(`/flashcards/due?filename=${encodeURIComponent(selectedDoc)}`) : getApiUrl("/flashcards/due");
      const res = await authFetch(url);
      const data = await res.json();
      setCards(data.cards || []);
      setCurrentIndex(0);
      setIsFlipped(false);
    } catch (err) {
      console.error("Failed to fetch flashcards:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    if (!selectedDoc) return;
    setGenerating(true);
    try {
      const res = await authFetch(getApiUrl(`/flashcards/generate?filename=${encodeURIComponent(selectedDoc)}`), {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({})
      });
      if (res.ok) {
        await fetchDueCards();
      }
    } catch (err) {
      console.error("Failed to generate cards:", err);
    } finally {
      setGenerating(false);
    }
  };

  const handleRate = async (rating: string) => {
    const card = cards[currentIndex];
    if (!card || reviewingId) return;

    setReviewingId(card.id);
    try {
      await authFetch(getApiUrl("/flashcards/review"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ id: card.id, rating }),
      });

      // Move to next card
      setIsFlipped(false);
      setTimeout(() => {
        if (currentIndex + 1 < cards.length) {
          setCurrentIndex(currentIndex + 1);
        } else {
          // All done — remove reviewed cards
          setCards([]);
        }
      }, 300);
    } catch (err) {
      console.error("Failed to submit review:", err);
    } finally {
      setReviewingId(null);
    }
  };

  const currentCard = cards[currentIndex];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="w-8 h-8 border-2 border-amber-glow border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="p-6 md:p-8 h-full flex flex-col items-center relative overflow-y-auto scrollbar-hide">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-2xl"
      >
        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h2 className="font-serif text-3xl font-bold">
              <span className="text-gradient">Flashcard</span> Review
            </h2>
            <p className="text-foreground/40 mt-1">
              {cards.length > 0
                ? `${currentIndex + 1} of ${cards.length} cards due`
                : "No cards due for review"}
            </p>
          </div>
          <div className="flex items-center gap-3">
            {documents.length > 0 && (
              <select
                value={selectedDoc}
                onChange={(e) => setSelectedDoc(e.target.value)}
                className="bg-warm-100 border border-warm-border rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-amber-glow/50"
                style={{ color: "black", background: "white" }}
              >
                <option value="">All Topics</option>
                {documents.map((doc) => (
                  <option key={doc} value={doc}>{doc}</option>
                ))}
              </select>
            )}
            <button
              onClick={fetchDueCards}
              className="p-2.5 rounded-xl bg-warm-100 border border-warm-border hover:bg-warm-200 hover:border-amber-glow/20 transition-all"
              title="Refresh"
            >
              <RotateCcw className="w-5 h-5 text-foreground/50" />
            </button>
          </div>
        </div>

        {!currentCard ? (
          /* Empty State */
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            className="flex flex-col items-center justify-center py-24 text-center"
          >
            <div className="w-20 h-20 rounded-full bg-warm-100 border border-warm-border flex items-center justify-center mb-6">
              <Inbox className="w-10 h-10 text-foreground/15" />
            </div>
            <h3 className="text-2xl font-semibold text-foreground/60 mb-2">All caught up!</h3>
            <p className="text-foreground/35 max-w-sm mb-6">
              No flashcards are due right now. Study more topics or wait for your next review session.
            </p>
            {selectedDoc && (
              <button
                onClick={handleGenerate}
                disabled={generating}
                className="px-6 py-3 rounded-full bg-amber-glow text-study-900 font-semibold hover:bg-amber-bright transition-colors disabled:opacity-50 flex items-center gap-2"
              >
                {generating ? <><div className="w-4 h-4 border-2 border-study-900 border-t-transparent rounded-full animate-spin" /> Generating Cards...</> : <><Sparkles className="w-5 h-5" /> Generate from Document</>}
              </button>
            )}
          </motion.div>
        ) : (
          <>
            {/* Flashcard */}
            <div className="perspective-[1200px] w-full mb-10">
              <motion.div
                onClick={() => setIsFlipped(!isFlipped)}
                className="relative w-full aspect-[3/2] cursor-pointer"
                style={{ transformStyle: "preserve-3d" }}
                animate={{ rotateY: isFlipped ? 180 : 0 }}
                transition={{ duration: 0.5, type: "spring", stiffness: 300, damping: 30 }}
              >
                {/* Front */}
                <div
                  className="absolute inset-0 rounded-3xl bg-gradient-to-br from-warm-300 to-warm-100 border border-warm-border-strong p-8 flex flex-col items-center justify-center shadow-2xl"
                  style={{ backfaceVisibility: "hidden" }}
                >
                  <Sparkles className="w-6 h-6 text-amber-glow/40 mb-4" />
                  <p className="text-xs text-foreground/25 uppercase tracking-[0.2em] mb-6">Question</p>
                  <p className="text-xl md:text-2xl font-medium text-center leading-relaxed">
                    {currentCard.front}
                  </p>
                  <p className="absolute bottom-5 text-xs text-foreground/15">Click to reveal answer</p>
                </div>

                {/* Back */}
                <div
                  className="absolute inset-0 rounded-3xl bg-gradient-to-br from-amber-glow/5 to-sage/5 border border-amber-glow/15 p-8 flex flex-col items-center justify-center shadow-2xl"
                  style={{ backfaceVisibility: "hidden", transform: "rotateY(180deg)" }}
                >
                  <p className="text-xs text-amber-glow/40 uppercase tracking-[0.2em] mb-6">Answer</p>
                  <p className="text-xl md:text-2xl font-medium text-center leading-relaxed">
                    {currentCard.back}
                  </p>
                  <p className="absolute bottom-5 text-xs text-foreground/15">Rate your recall below</p>
                </div>
              </motion.div>
            </div>

            {/* Rating Buttons */}
            <AnimatePresence>
              {isFlipped && (
                <motion.div
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 10 }}
                  className="flex gap-3 justify-center w-full"
                >
                  {RATINGS.map((r) => (
                    <button
                      key={r.key}
                      onClick={() => handleRate(r.key)}
                      disabled={reviewingId !== null}
                      className={`px-5 py-2.5 rounded-xl border text-sm font-medium transition-all ${r.color} disabled:opacity-50 disabled:cursor-not-allowed`}
                    >
                      {r.label}
                    </button>
                  ))}
                </motion.div>
              )}
            </AnimatePresence>

            {/* Progress bar */}
            <div className="mt-8 w-full">
              <div className="w-full bg-warm-200 h-1 rounded-full overflow-hidden">
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: `${((currentIndex + 1) / cards.length) * 100}%` }}
                  className="h-1 bg-gradient-to-r from-amber-glow to-sage rounded-full"
                />
              </div>
            </div>
          </>
        )}
      </motion.div>
    </div>
  );
}
