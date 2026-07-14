import { getApiUrl, getWsUrl, authFetch, getAuthToken } from "../config";
import { useState, useRef, useCallback, useEffect } from "react";
import { Message } from "@/components/ChatArea";
import type { RagDebug, Citation } from "@/components/RagDebugPanel";

export function useChatWebSocket() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [attachedDocuments, setAttachedDocuments] = useState<string[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  // Track the current streaming assistant message ID so we can attach debug data
  const currentAssistantIdRef = useRef<string | null>(null);
  // Pending citations buffer (citations arrive before rag_debug sometimes)
  const pendingCitationsRef = useRef<Citation[]>([]);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const voiceWsRef = useRef<WebSocket | null>(null);

  // Auto-reconnect or cleanup logic can go here
  useEffect(() => {
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (voiceWsRef.current) {
        voiceWsRef.current.close();
      }
    };
  }, []);

  // Set up Voice WebSocket
  useEffect(() => {
    let reconnectTimer: NodeJS.Timeout;
    const connectVoiceWs = () => {
      try {
        const token = getAuthToken();
        const wsUrl = getWsUrl("/voice/ws") + (token ? `?token=${encodeURIComponent(token)}` : "");
        const ws = new WebSocket(wsUrl);
        voiceWsRef.current = ws;

        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.type === "voice_transcription") {
              // Add a user message with the transcribed speech
              const newUserMsg: Message = { id: Date.now().toString() + "-" + Math.random().toString(36).substring(7) + "-user-v", role: "user", content: data.content };
              setMessages((prev) => [...prev, newUserMsg]);
            } else if (data.type === "voice_response") {
              // Add an assistant message with the voice response
              const newAssistantMsg: Message = { id: Date.now().toString() + "-" + Math.random().toString(36).substring(7) + "-ai-v", role: "assistant", content: data.content };
              setMessages((prev) => [...prev, newAssistantMsg]);
            } else if (data.type === "voice_speaking_start") {
              setIsSpeaking(true);
            } else if (data.type === "voice_speaking_end") {
              setIsSpeaking(false);
            } else if (data.type === "voice_error") {
              const newErrorMsg: Message = { id: Date.now().toString() + "-" + Math.random().toString(36).substring(7) + "-err-v", role: "assistant", content: `[Voice Error: ${data.content}]` };
              setMessages((prev) => [...prev, newErrorMsg]);
            }
          } catch (e) {
            console.error("Failed to parse voice WS message", e);
          }
        };

        ws.onclose = () => {
          reconnectTimer = setTimeout(connectVoiceWs, 3000); // auto-reconnect
        };
        ws.onerror = (error) => {
          // Intentionally silent or console only so we don't spam the UI if it drops
        };
      } catch (e) {
         console.error("Failed to connect voice WS", e);
      }
    };

    connectVoiceWs();

    return () => {
      clearTimeout(reconnectTimer);
      if (voiceWsRef.current) {
        voiceWsRef.current.onclose = null; // disable auto-reconnect
        voiceWsRef.current.close();
      }
    };
  }, []);

  const stopGeneration = useCallback(() => {
    if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
    }
    setIsGenerating(false);
  }, []);

  const clearChat = useCallback(() => {
    stopGeneration();
    setMessages([]);
    setSessionId(null);
  }, [stopGeneration]);

  const loadSession = useCallback(async (id: string) => {
    try {
      const res = await authFetch(getApiUrl(`/sessions/${id}`));
      if (res.ok) {
        const data = await res.json();
        const loadedMessages = (data.messages || []).map((m: any, index: number) => ({
          id: `${id}-${index}`,
          role: m.role,
          content: m.content
        }));
        setMessages(loadedMessages);
        setSessionId(id);
      }
    } catch (e) {
      console.error("Failed to load session", e);
    }
  }, []);

  // Stop and cancel speech synthesis
  const stopSpeaking = useCallback(() => {
    setIsSpeaking(false);
    if (typeof window !== "undefined" && window.speechSynthesis) {
      window.speechSynthesis.cancel();
    }
  }, []);

  // Toggle a document in/out of the attached list
  const toggleDocument = useCallback((doc: string | null) => {
    if (!doc) {
      setAttachedDocuments([]);
      return;
    }
    setAttachedDocuments((prev) =>
      prev.includes(doc) ? prev.filter((d) => d !== doc) : [...prev, doc]
    );
  }, []);

  const sendMessage = useCallback((text: string) => {
    if (!text.trim() || isGenerating) return;

    const newUserMsg: Message = { id: Date.now().toString(), role: "user", content: text };
    
    // Create an empty assistant message to stream into
    const assistantId = "ai-" + Date.now().toString();
    const newAssistantMsg: Message = { id: assistantId, role: "assistant", content: "" };

    // Track this message ID for attaching debug data later
    currentAssistantIdRef.current = assistantId;
    pendingCitationsRef.current = [];

    setMessages((prev) => [...prev, newUserMsg, newAssistantMsg]);
    setIsGenerating(true);

    try {
      const token = getAuthToken();
      const wsUrl = getWsUrl("/chat/stream") + (token ? `?token=${encodeURIComponent(token)}` : "");
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        // Send previous history + new question
        // Exclude the currently streaming empty assistant message
        setMessages((currentMessages) => {
          const history = currentMessages
            .filter((m) => m.id !== assistantId && m.id !== newUserMsg.id)
            .map((m) => ({ role: m.role, content: m.content }));

          ws.send(
            JSON.stringify({
              question: text,
              history: history,
              session_id: sessionId,
              attached_documents: attachedDocuments,  // multi-doc scoped RAG
            })
          );
          return currentMessages;
        });
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          
          if (data.type === "token") {
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantId
                  ? { ...msg, content: msg.content + (data.content || "") }
                  : msg
              )
            );
          } else if (data.type === "citations") {
            // Buffer citations — will be attached when rag_debug arrives
            const citations: Citation[] = data.citations || [];
            pendingCitationsRef.current = citations;
            // Also attach immediately to the message
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantId
                  ? { ...msg, citations }
                  : msg
              )
            );
          } else if (data.type === "rag_debug") {
            const ragDebug: RagDebug = {
              pre_rerank_count: data.pre_rerank_count,
              pre_rerank_order: data.pre_rerank_order,
              rerank_scores: data.rerank_scores,
              latency_ms: data.latency_ms,
              search_query: data.search_query,
              original_query: data.original_query,
              intent: data.intent,
            };
            setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantId
                  ? { ...msg, ragDebug, citations: msg.citations ?? pendingCitationsRef.current }
                  : msg
              )
            );
          } else if (data.type === "session_meta") {
            if (data.session_id) {
              setSessionId(data.session_id);
            }
          } else if (data.type === "error") {
             setMessages((prev) =>
              prev.map((msg) =>
                msg.id === assistantId
                  ? { ...msg, content: msg.content + `\n\n[Error: ${data.content}]` }
                  : msg
              )
            );
            setIsGenerating(false);
            ws.close();
          } else if (data.type === "done") {
            setIsGenerating(false);
            ws.close();
          }
        } catch (e) {
          console.error("Failed to parse WS message", e);
        }
      };

      ws.onerror = (error) => {
        console.error("WebSocket error:", error);
        setIsGenerating(false);
      };

      ws.onclose = () => {
        setIsGenerating(false);
      };
    } catch (e) {
      console.error("Failed to connect to backend", e);
      setIsGenerating(false);
      setMessages((prev) =>
        prev.map((msg) =>
          msg.id === assistantId
            ? { ...msg, content: "Connection to Backend failed. Is the API server running on port 8000?" }
            : msg
        )
      );
    }
  }, [isGenerating, sessionId, attachedDocuments]);

  return {
    messages,
    isGenerating,
    sendMessage,
    stopGeneration,
    clearChat,
    loadSession,
    sessionId,
    attachedDocuments,
    toggleDocument,
    isSpeaking,
    stopSpeaking,
  };
}
