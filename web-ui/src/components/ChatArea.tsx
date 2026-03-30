"use client";

import { motion } from "framer-motion";
import { User, Copy, Check } from "lucide-react";
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { cn } from "@/lib/utils";
import RagDebugPanel, { RagDebug, Citation } from "@/components/RagDebugPanel";

export interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  ragDebug?: RagDebug;
  citations?: Citation[];
}

interface ChatAreaProps {
  messages: Message[];
  isGenerating: boolean;
}

export default function ChatArea({ messages, isGenerating }: ChatAreaProps) {
  return (
    <div className="flex-1 w-full max-w-4xl mx-auto overflow-y-auto px-4 pt-8 pb-4 scrollbar-hide">
      <div className="space-y-6 flex flex-col justify-end">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} />
        ))}

        {isGenerating && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="flex items-start gap-4 max-w-[85%]"
          >
            <div className="flex-shrink-0 w-8 h-8 rounded-full bg-study-800 border border-amber-glow/20 shadow-[0_0_10px_rgba(245,166,35,0.12)] flex items-center justify-center mt-1">
              <span className="text-[10px] text-amber-glow font-semibold">CB</span>
            </div>
            
            <div className="glass-panel px-5 py-3.5 rounded-2xl rounded-tl-sm self-start flex items-center gap-1.5 h-12">
              <motion.div
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ repeat: Infinity, duration: 1.4, delay: 0 }}
                className="w-1.5 h-1.5 rounded-full bg-amber-glow shadow-[0_0_8px_rgba(245,166,35,0.6)]"
              />
              <motion.div
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ repeat: Infinity, duration: 1.4, delay: 0.2 }}
                className="w-1.5 h-1.5 rounded-full bg-sage shadow-[0_0_8px_rgba(124,185,139,0.6)]"
              />
              <motion.div
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ repeat: Infinity, duration: 1.4, delay: 0.4 }}
                className="w-1.5 h-1.5 rounded-full bg-lavender shadow-[0_0_8px_rgba(167,139,250,0.6)]"
              />
            </div>
          </motion.div>
        )}
      </div>
    </div>
  );
}

function MessageBubble({ message }: { message: Message }) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="w-full">
    <motion.div
      initial={{ opacity: 0, scale: 0.95, y: 20 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      transition={{ type: "spring", stiffness: 260, damping: 20 }}
      className={cn(
        "flex items-start gap-4 w-full",
        isUser ? "justify-end" : "justify-start"
      )}
      layout
    >
      {!isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-study-800 border border-amber-glow/20 shadow-[0_0_10px_rgba(245,166,35,0.12)] flex items-center justify-center mt-1">
          <span className="text-[10px] text-amber-glow font-semibold">CB</span>
        </div>
      )}

      <div className="group relative max-w-[85%] md:max-w-[75%]">
        <div
          className={cn(
            "px-5 py-3.5 text-[15px] leading-relaxed",
            isUser
              ? "rounded-2xl rounded-tr-sm bg-amber-glow/8 border border-amber-glow/10 backdrop-blur-xl"
              : "rounded-2xl rounded-tl-sm glass-panel"
          )}
        >
          {isUser ? (
            message.content
          ) : (
            <div className="prose prose-invert prose-sm md:prose-base max-w-none break-words
                         prose-p:leading-relaxed prose-pre:bg-study-950 prose-pre:border prose-pre:border-warm-border
                         prose-a:text-amber-glow hover:prose-a:text-amber-bright transition-colors">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {message.content}
              </ReactMarkdown>
            </div>
          )}
        </div>

        {/* Copy button appears on hover */}
        <div
          className={cn(
            "absolute top-2 transition-opacity duration-200 opacity-0 group-hover:opacity-100",
            isUser ? "-left-10" : "-right-10"
          )}
        >
          <button
            onClick={handleCopy}
            className="p-1.5 rounded-lg bg-warm-200 hover:bg-warm-300 border border-warm-border text-foreground/40 hover:text-foreground transition-all shadow-md"
            title="Copy"
          >
            {copied ? <Check size={14} className="text-sage" /> : <Copy size={14} />}
          </button>
        </div>
      </div>

      {isUser && (
        <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-amber-glow to-sage flex items-center justify-center mt-1 border border-white/20 shadow-[0_0_10px_rgba(245,166,35,0.25)]">
          <span className="text-[10px] font-bold text-study-900">S</span>
        </div>
      )}
    </motion.div>

    {/* RAG Debug Panel — only shown for assistant messages that have debug data */}
    {!isUser && message.ragDebug && (
      <div className="pl-12 mt-1">
        <RagDebugPanel debug={message.ragDebug} citations={message.citations ?? []} />
      </div>
    )}
    </div>
  );
}
