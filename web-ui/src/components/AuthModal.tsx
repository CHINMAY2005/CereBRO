"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Brain, Lock, User, Plus, X, Tag } from "lucide-react";
import { getApiUrl } from "../config";

interface AuthModalProps {
  onSuccess: () => void;
  onClose?: () => void;
}

export default function AuthModal({ onSuccess, onClose }: AuthModalProps) {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [interestInput, setInterestInput] = useState("");
  const [interests, setInterests] = useState<string[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAddInterest = () => {
    const val = interestInput.trim();
    if (val && !interests.includes(val)) {
      setInterests([...interests, val]);
      setInterestInput("");
    }
  };

  const handleRemoveInterest = (item: string) => {
    setInterests(interests.filter((i) => i !== item));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      if (isLogin) {
        // Login Flow
        const res = await fetch(getApiUrl("auth/login"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail || "Invalid username or password");
        }
        localStorage.setItem("cerebro_token", data.token);
        localStorage.setItem("cerebro_name", data.name);
        localStorage.setItem("cerebro_interests", JSON.stringify(data.interests));
        onSuccess();
      } else {
        // Register Flow
        if (!name.trim()) throw new Error("Name is required");
        const res = await fetch(getApiUrl("auth/register"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            username,
            password,
            name,
            interests,
          }),
        });
        const data = await res.json();
        if (!res.ok) {
          throw new Error(data.detail || "Registration failed");
        }
        // Auto-login after successful registration
        const loginRes = await fetch(getApiUrl("auth/login"), {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username, password }),
        });
        const loginData = await loginRes.json();
        if (loginRes.ok) {
          localStorage.setItem("cerebro_token", loginData.token);
          localStorage.setItem("cerebro_name", loginData.name);
          localStorage.setItem("cerebro_interests", JSON.stringify(loginData.interests));
          onSuccess();
        } else {
          setIsLogin(true);
        }
      }
    } catch (err: any) {
      setError(err.message || "An error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-study-950/75 backdrop-blur-md p-4">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.95 }}
        className="w-full max-w-md overflow-hidden rounded-3xl border border-warm-border/50 bg-warm-50/80 p-6 md:p-8 shadow-2xl backdrop-blur-xl relative"
      >
        {onClose && (
          <button
            onClick={onClose}
            className="absolute top-4 right-4 p-2 rounded-full hover:bg-study-900/10 text-foreground/40 hover:text-foreground transition-colors z-10"
            type="button"
          >
            <X className="w-5 h-5" />
          </button>
        )}
        {/* Brand Header */}
        <div className="flex flex-col items-center mb-6 text-center">
          <div className="w-12 h-12 rounded-2xl bg-amber-glow/10 flex items-center justify-center mb-3">
            <Brain className="w-7 h-7 text-amber-glow" />
          </div>
          <h2 className="font-serif text-2xl font-bold mb-1">
            Cere<span className="text-gradient">Bro</span>
          </h2>
          <p className="text-sm text-foreground/40">
            {isLogin ? "Welcome back to your personalized tutor" : "Create your personalized learning profile"}
          </p>
        </div>

        {/* Tab Toggle */}
        <div className="flex bg-warm-100 border border-warm-border rounded-xl p-1 mb-6 text-sm" style={{ color: "black", background: "white" }}>
          <button
            onClick={() => {
              setIsLogin(true);
              setError("");
            }}
            className={`flex-1 py-1.5 rounded-lg font-medium transition-all ${
              isLogin ? "bg-study-900 text-white shadow-sm" : "text-foreground/60 hover:text-foreground"
            }`}
          >
            Login
          </button>
          <button
            onClick={() => {
              setIsLogin(false);
              setError("");
            }}
            className={`flex-1 py-1.5 rounded-lg font-medium transition-all ${
              !isLogin ? "bg-study-900 text-white shadow-sm" : "text-foreground/60 hover:text-foreground"
            }`}
          >
            Register
          </button>
        </div>

        {/* Error Alert */}
        <AnimatePresence mode="wait">
          {error && (
            <motion.div
              initial={{ opacity: 0, y: -10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              className="bg-red-500/10 border border-red-500/20 text-red-500 text-sm p-3 rounded-xl mb-4 text-center font-medium"
            >
              {error}
            </motion.div>
          )}
        </AnimatePresence>

        {/* Auth Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          {!isLogin && (
            <div>
              <label className="block text-xs font-bold text-foreground/45 uppercase tracking-wider mb-1.5">
                Full Name
              </label>
              <div className="relative">
                <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-foreground/30">
                  <User className="w-4 h-4" />
                </span>
                <input
                  type="text"
                  required
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="Full Name"
                  className="w-full bg-warm-100 border border-warm-border rounded-xl py-2.5 pl-10 pr-4 text-sm focus:outline-none focus:border-amber-glow/50"
                  style={{ color: "black", background: "white" }}
                />
              </div>
            </div>
          )}

          <div>
            <label className="block text-xs font-bold text-foreground/45 uppercase tracking-wider mb-1.5">
              Username
            </label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-foreground/30">
                <User className="w-4 h-4" />
              </span>
              <input
                type="text"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                placeholder="Username"
                className="w-full bg-warm-100 border border-warm-border rounded-xl py-2.5 pl-10 pr-4 text-sm focus:outline-none focus:border-amber-glow/50"
                style={{ color: "black", background: "white" }}
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-bold text-foreground/45 uppercase tracking-wider mb-1.5">
              Password
            </label>
            <div className="relative">
              <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-foreground/30">
                <Lock className="w-4 h-4" />
              </span>
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Password"
                className="w-full bg-warm-100 border border-warm-border rounded-xl py-2.5 pl-10 pr-4 text-sm focus:outline-none focus:border-amber-glow/50"
                style={{ color: "black", background: "white" }}
              />
            </div>
          </div>

          {!isLogin && (
            <div>
              <label className="block text-xs font-bold text-foreground/45 uppercase tracking-wider mb-1.5">
                My Interests
              </label>
              <div className="flex gap-2 mb-2">
                <div className="relative flex-1">
                  <span className="absolute inset-y-0 left-0 flex items-center pl-3 text-foreground/30">
                    <Tag className="w-4 h-4" />
                  </span>
                  <input
                    type="text"
                    value={interestInput}
                    onChange={(e) => setInterestInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") {
                        e.preventDefault();
                        handleAddInterest();
                      }
                    }}
                    placeholder="AI, Physics, Chess..."
                    className="w-full bg-warm-100 border border-warm-border rounded-xl py-2.5 pl-10 pr-4 text-sm focus:outline-none focus:border-amber-glow/50"
                    style={{ color: "black", background: "white" }}
                  />
                </div>
                <button
                  type="button"
                  onClick={handleAddInterest}
                  className="bg-study-900 text-white rounded-xl px-4 flex items-center justify-center hover:opacity-90"
                >
                  <Plus className="w-4 h-4" />
                </button>
              </div>

              {/* Interests tag container */}
              <div className="flex flex-wrap gap-1.5 max-h-[80px] overflow-y-auto mt-2">
                {interests.map((item) => (
                  <span
                    key={item}
                    className="flex items-center gap-1 text-[10px] bg-study-900/10 text-study-950 font-bold px-2 py-0.5 rounded-full border border-study-900/20"
                  >
                    {item}
                    <button type="button" onClick={() => handleRemoveInterest(item)}>
                      <X className="w-3 h-3 hover:text-red-500" />
                    </button>
                  </span>
                ))}
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-study-900 text-white font-bold py-3 rounded-2xl transition-all hover:opacity-95 shadow-md flex items-center justify-center gap-2 mt-6"
          >
            {loading ? (
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
            ) : isLogin ? (
              "Sign In"
            ) : (
              "Create Account"
            )}
          </button>
        </form>
      </motion.div>
    </div>
  );
}
