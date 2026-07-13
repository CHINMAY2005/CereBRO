from typing import List, Dict, Any, Set
from collections import deque, defaultdict

def get_topological_sort(topics: List[Dict[str, Any]]) -> List[str]:
    """
    Performs a topological sort on the topic prerequisite graph.
    topics: [{"name": "A", "prerequisites": []}, {"name": "B", "prerequisites": ["A"]}]
    Returns: Ordered list of topic names.
    """
    adj_list = defaultdict(list)
    in_degree = defaultdict(int)
    
    # Initialize all vertices
    for topic in topics:
        name = topic["name"]
        in_degree[name] = 0
        
    for topic in topics:
        name = topic["name"]
        prereqs = topic.get("prerequisites", [])
        for p in prereqs:
            adj_list[p].append(name)
            in_degree[name] += 1
            
    # Queue for all nodes with 0 in-degree
    queue = deque([k for k, v in in_degree.items() if v == 0])
    ordered_topics = []
    
    while queue:
        curr = queue.popleft()
        ordered_topics.append(curr)
        for neighbor in adj_list[curr]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
                
    if len(ordered_topics) != len(in_degree):
        raise ValueError("Cycle detected in prerequisite graph!")
        
    return ordered_topics

def generate_personalized_path(topics: List[Dict[str, Any]], mastery: Dict[str, float], threshold: float = 0.8) -> List[Dict[str, Any]]:
    """
    Generates a personalized learning path skipping mastered topics.
    """
    ordered_topic_names = get_topological_sort(topics)
    
    topic_map = {t["name"]: t for t in topics}
    learning_path = []
    
    for name in ordered_topic_names:
        score = mastery.get(name, 0.0)
        topic = topic_map[name]
        
        # Determine status
        if score >= threshold:
            status = "mastered"
        elif score > 0.0:
            status = "in-progress"
        else:
            status = "not-started"
            
        # Add to path
        learning_path.append({
            "name": name,
            "status": status,
            "score": score,
            "description": topic.get("description", ""),
            "bloom_level": topic.get("bloom_level", 1),
            "prerequisites": topic.get("prerequisites", [])
        })
        
    return learning_path
