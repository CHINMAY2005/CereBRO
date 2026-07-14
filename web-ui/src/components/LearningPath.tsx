"use client";
import { getApiUrl, authFetch } from "../config";

import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import { MapPin, CheckCircle2, Circle, Lock, ChevronRight, BookOpen, Loader2, MessageSquareShare, Map as MapIcon, Layers } from "lucide-react";

interface PathTopic {
  name: string;
  status: string; // "mastered" | "in-progress" | "not-started"
  score: number;
  description: string;
  bloom_level: number;
  prerequisites?: string[];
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
  const [viewMode, setViewMode] = useState<"timeline" | "mindmap">("timeline");

  useEffect(() => {
    authFetch(getApiUrl("/documents"))
      .then((res) => res.json())
      .then((data) => setDocuments(data.documents || []))
      .catch((err) => console.error("Failed to fetch documents:", err));
  }, []);

  useEffect(() => {
    const fetchPath = async () => {
      setLoading(true);
      try {
        const url = selectedDoc ? getApiUrl(`/learning-path?filename=${encodeURIComponent(selectedDoc)}`) : getApiUrl("/learning-path");
        const res = await authFetch(url);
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
          <div className="flex items-center gap-3">
            {/* View Mode Toggle */}
            {topics.length > 0 && (
              <div className="flex bg-warm-100/80 border border-warm-border rounded-xl p-1 text-sm mr-2" style={{ color: "black", background: "white" }}>
                <button
                  onClick={() => setViewMode("timeline")}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded-lg font-medium transition-all ${
                    viewMode === "timeline"
                      ? "bg-study-900 text-white shadow-sm"
                      : "text-foreground/60 hover:text-foreground"
                  }`}
                >
                  <Layers className="w-3.5 h-3.5" />
                  Timeline
                </button>
                <button
                  onClick={() => setViewMode("mindmap")}
                  className={`flex items-center gap-1.5 px-3 py-1 rounded-lg font-medium transition-all ${
                    viewMode === "mindmap"
                      ? "bg-study-900 text-white shadow-sm"
                      : "text-foreground/60 hover:text-foreground"
                  }`}
                >
                  <MapIcon className="w-3.5 h-3.5" />
                  Mind Map
                </button>
              </div>
            )}
            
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
        </div>

        {topics.length === 0 ? (
          <div className="text-center py-20">
            <MapPin className="w-12 h-12 text-foreground/15 mx-auto mb-4" />
            <p className="text-foreground/35 text-lg mb-2">No learning path yet</p>
            <p className="text-foreground/25 text-sm">Take a diagnostic quiz to generate your personalized roadmap.</p>
          </div>
        ) : viewMode === "timeline" ? (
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
        ) : (
          <MindMapView topics={topics} onTopicSelect={(name) => onTopicSelect?.(name, selectedDoc)} />
        )}
      </motion.div>
    </div>
  );
}

function MindMapView({
  topics,
  onTopicSelect,
}: {
  topics: PathTopic[];
  onTopicSelect: (name: string) => void;
}) {
  const [hoveredNode, setHoveredNode] = useState<string | null>(null);

  // Compute node positions
  const nodes = topics.map((t) => ({
    name: t.name,
    status: t.status,
    score: t.score,
    description: t.description,
    bloom_level: t.bloom_level,
    prerequisites: t.prerequisites || [],
    layer: 0,
    x: 0,
    y: 0,
  }));

  const mapByName = new Map<string, typeof nodes[0]>();
  nodes.forEach((n) => mapByName.set(n.name, n));

  // Determine layers (DAG depth)
  let changed = true;
  for (let iter = 0; iter < 100 && changed; iter++) {
    changed = false;
    for (const node of nodes) {
      let maxPrereqLayer = -1;
      for (const prereqName of node.prerequisites) {
        const prereqNode = mapByName.get(prereqName);
        if (prereqNode) {
          maxPrereqLayer = Math.max(maxPrereqLayer, prereqNode.layer);
        }
      }
      const targetLayer = maxPrereqLayer + 1;
      if (node.layer !== targetLayer) {
        node.layer = targetLayer;
        changed = true;
      }
    }
  }

  const maxLayer = Math.max(...nodes.map((n) => n.layer), 0);
  const colWidth = maxLayer > 0 ? (800 - 200) / maxLayer : 0;
  const xOffset = 100;

  // Group by layer for Y division
  const nodesByLayer: Record<number, typeof nodes> = {};
  nodes.forEach((n) => {
    n.x = n.layer * colWidth + xOffset;
    if (!nodesByLayer[n.layer]) nodesByLayer[n.layer] = [];
    nodesByLayer[n.layer].push(n);
  });

  Object.entries(nodesByLayer).forEach(([layerStr, layerNodes]) => {
    const count = layerNodes.length;
    layerNodes.forEach((node, idx) => {
      node.y = ((idx + 0.5) / count) * 440 + 30; // Spaced between 30 and 470
    });
  });

  // Collect edges
  const edges: { from: typeof nodes[0]; to: typeof nodes[0]; id: string }[] = [];
  nodes.forEach((node) => {
    node.prerequisites.forEach((pName) => {
      const parent = mapByName.get(pName);
      if (parent) {
        edges.push({
          from: parent,
          to: node,
          id: `${parent.name}->${node.name}`,
        });
      }
    });
  });

  return (
    <div className="relative w-full overflow-x-auto select-none rounded-3xl border border-warm-border bg-warm-100 p-4">
      <div className="min-w-[800px] h-[520px] relative">
        <svg className="w-full h-full" viewBox="0 0 800 520">
          <defs>
            <filter id="glow-mastered" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="0" stdDeviation="5" floodColor="#7CB98B" floodOpacity="0.4" />
            </filter>
            <filter id="glow-progress" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="0" stdDeviation="5" floodColor="#F5A623" floodOpacity="0.4" />
            </filter>
            <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 0 2 L 8 5 L 0 8 z" fill="rgba(0,0,0,0.15)" />
            </marker>
          </defs>

          {/* Render edges */}
          {edges.map((edge) => {
            const isHovered = hoveredNode === edge.from.name || hoveredNode === edge.to.name;
            const isMastered = edge.from.status === "mastered" && edge.to.status === "mastered";
            const isInProgress = edge.from.status !== "not-started" && edge.to.status === "in-progress";

            const x1 = edge.from.x + 90;
            const y1 = edge.from.y;
            const x2 = edge.to.x - 90;
            const y2 = edge.to.y;
            const cx1 = (x1 + x2) / 2;
            const cy1 = y1;
            const cx2 = (x1 + x2) / 2;
            const cy2 = y2;
            const d = `M ${x1} ${y1} C ${cx1} ${cy1}, ${cx2} ${cy2}, ${x2} ${y2}`;

            let strokeColor = "rgba(0, 0, 0, 0.08)";
            if (isHovered) {
              strokeColor = isInProgress ? "#F5A623" : isMastered ? "#7CB98B" : "#F5A623";
            } else if (isMastered) {
              strokeColor = "rgba(124, 185, 139, 0.4)";
            } else if (isInProgress) {
              strokeColor = "rgba(245, 166, 35, 0.4)";
            }

            return (
              <path
                key={edge.id}
                d={d}
                fill="none"
                stroke={strokeColor}
                strokeWidth={isHovered ? 2.5 : 1.5}
                strokeDasharray={isInProgress ? "4,4" : undefined}
                className="transition-colors duration-300"
                markerEnd={isHovered ? undefined : "url(#arrow)"}
              />
            );
          })}

          {/* Render nodes */}
          {nodes.map((node) => {
            const isHovered = hoveredNode === node.name;
            const isMastered = node.status === "mastered";
            const isInProgress = node.status === "in-progress";
            const isNotStarted = node.status === "not-started";

            let cardClass = "bg-white border-warm-border";
            let glowFilter = undefined;
            if (isMastered) {
              cardClass = "bg-sage/5 border-sage/35 shadow-[0_0_15px_rgba(124,185,139,0.1)] text-study-950";
              if (isHovered) glowFilter = "url(#glow-mastered)";
            } else if (isInProgress) {
              cardClass = "bg-amber-glow/5 border-amber-glow/35 shadow-[0_0_15px_rgba(245,166,35,0.1)] text-study-950 ring-1 ring-amber-glow/10";
              if (isHovered) glowFilter = "url(#glow-progress)";
            } else {
              cardClass = "bg-warm-50/50 border-warm-border/60 text-foreground/45 opacity-75 hover:opacity-100";
            }

            return (
              <g
                key={node.name}
                className="cursor-pointer"
                onMouseEnter={() => setHoveredNode(node.name)}
                onMouseLeave={() => setHoveredNode(null)}
                onClick={() => onTopicSelect(node.name)}
                filter={glowFilter}
              >
                <foreignObject
                  x={node.x - 90}
                  y={node.y - 45}
                  width={180}
                  height={90}
                  className="overflow-visible"
                >
                  <motion.div
                    animate={{ scale: isHovered ? 1.05 : 1 }}
                    transition={{ type: "spring", stiffness: 400, damping: 25 }}
                    className={`w-[180px] h-[90px] p-3 rounded-2xl border flex flex-col justify-between text-left transition-shadow transition-colors duration-200 select-none ${cardClass}`}
                  >
                    <div className="flex-1 min-w-0 pr-1">
                      <div className="flex items-center gap-1.5 mb-0.5">
                        <span className={`text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded-md ${
                          isMastered ? "bg-sage/10 text-sage" : isInProgress ? "bg-amber-glow/10 text-amber-glow" : "bg-warm-200 text-foreground/30"
                        }`}>
                          L{node.bloom_level}
                        </span>
                        {isInProgress && (
                          <span className="w-1.5 h-1.5 rounded-full bg-amber-glow animate-pulse" />
                        )}
                      </div>
                      <h4 className="text-xs font-bold truncate leading-tight mt-1">
                        {node.name}
                      </h4>
                    </div>

                    <div className="flex items-end justify-between mt-1 pt-1 border-t border-warm-border/20">
                      <span className="text-[10px] text-foreground/35 truncate max-w-[110px]">
                        {isMastered ? "Mastered" : isInProgress ? "In Progress" : "Locked"}
                      </span>
                      {node.score > 0 && (
                        <span className={`text-[10px] font-bold ${isMastered ? "text-sage" : "text-amber-glow"}`}>
                          {Math.round(node.score * 100)}%
                        </span>
                      )}
                    </div>
                  </motion.div>
                </foreignObject>
              </g>
            );
          })}
        </svg>
      </div>
      <div className="text-[10px] text-center text-foreground/30 mt-3 flex items-center justify-center gap-4">
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-sage" /> Mastered</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-amber-glow animate-pulse" /> In Progress</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-warm-300" /> Locked</span>
      </div>
    </div>
  );
}
