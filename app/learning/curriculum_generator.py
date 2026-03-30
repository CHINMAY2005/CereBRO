import json
import os
import asyncio
from pathlib import Path
from typing import Dict, Any

from app.logger import get_logger
from app.backend.llm_client import groq_client
from app.config import GROQ_MODEL

log = get_logger("learning.curriculum")

TOPIC_DATA_DIR = Path("app/learning/topic_data")

# Fallback in case Groq fails
FALLBACK_ROADMAP = {
  "subject": "General Studies",
  "topics": [
    {"name": "Introduction", "prerequisites": [], "bloom_level": 1, "description": "Basic introduction to the subject."},
    {"name": "Core Concepts", "prerequisites": ["Introduction"], "bloom_level": 2, "description": "Understanding the foundational elements."},
    {"name": "Advanced Application", "prerequisites": ["Core Concepts"], "bloom_level": 3, "description": "Applying the concepts to real-world scenarios."}
  ]
}

async def generate_curriculum(subject: str) -> Dict[str, Any]:
    """
    Generate or load a JSON syllabus tree for a given subject.
    If it exists in topic_data/<subject>.json, load it.
    Otherwise, prompt Groq to generate it, save it, and return.
    """
    if not subject:
        subject = "High School Physics"
        
    # Clean string to create a safe filename
    filename_safe_subject = "".join([c if c.isalnum() else "_" for c in subject.lower()])
    filepath = TOPIC_DATA_DIR / f"{filename_safe_subject}.json"
    
    TOPIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    if filepath.exists():
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            log.warning("Failed to load existing syllabus for %s: %s", subject, e)
            
    log.info("Generating dynamic curriculum for: %s", subject)
    
    if not groq_client:
        log.error("No Groq client available for curriculum generation.")
        return FALLBACK_ROADMAP

    prompt = f"""
    You are an expert curriculum designer. The student has requested to study the following subject: "{subject}".
    
    Create a highly structured, step-by-step learning roadmap of 6 to 10 core topics that completely cover the subject from beginner to advanced.
    
    You MUST return ONLY a valid JSON object matching the exact structure below. No markdown formatting, no explanations.
    
    {{
      "subject": "{subject}",
      "topics": [
        {{
           "name": "Topic Name",
           "prerequisites": ["List exact names of prerequisite topics, or empty array if none"],
           "bloom_level": 1, 
           "description": "Short 1-sentence description"
        }}
      ]
    }}
    
    Important: The 'bloom_level' must be an integer from 1 (Remembering) up to 6 (Creating) representing the cognitive complexity of the topic.
    """

    try:
        response = await groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=GROQ_MODEL,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        
        result_str = response.choices[0].message.content
        data = json.loads(result_str)
        
        # Save it for next time
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
            
        return data
        
    except Exception as e:
        log.error("Failed to generate dynamic curriculum with Groq: %s", e)
        return FALLBACK_ROADMAP

async def generate_curriculum_from_document(filename: str) -> Dict[str, Any]:
    """Generate a curriculum solely based on an uploaded document."""
    # Clean string to create a safe filename
    filename_safe = "".join([c if c.isalnum() else "_" for c in filename.lower()])
    filepath = TOPIC_DATA_DIR / f"file_{filename_safe}.json"
    
    TOPIC_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    if filepath.exists():
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            log.warning("Failed to load existing syllabus for file %s: %s", filename, e)

    log.info("Generating dynamic curriculum for file: %s", filename)
    if not groq_client:
        return FALLBACK_ROADMAP

    try:
        from app.rag import vector_store
        
        # Retrieve all chunks for this source
        results = vector_store._col.get(where={"source": filename})
        docs = results.get("documents") if results else None
        if not docs:
            log.warning("No context found for file: %s", filename)
            return FALLBACK_ROADMAP

        # Concatenate context up to ~15000 chars to avoid exceeding context window
        context = "\n\n".join(str(d) for d in docs)[:15000]

        prompt = f"""
        You are an expert curriculum designer. The student wants a study roadmap explicitly based on the following document content:
        
        CONTENT START
        {context}
        CONTENT END
        
        Create a highly structured, step-by-step learning roadmap of 6 to 10 core topics that completely cover the material in the document.
        
        You MUST return ONLY a valid JSON object matching the exact structure below. No markdown formatting, no explanations.
        
        {{
          "subject": "{filename}",
          "topics": [
            {{
               "name": "Topic Name",
               "prerequisites": ["List exact names of prerequisite topics, or empty array if none"],
               "bloom_level": 1, 
               "description": "Short 1-sentence description"
            }}
          ]
        }}
        
        Important: The 'bloom_level' must be an integer from 1 (Remembering) up to 6 (Creating).
        """

        response = await groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=GROQ_MODEL,
            temperature=0.3,
            response_format={"type": "json_object"}
        )
        data = json.loads(response.choices[0].message.content)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return data
    except Exception as e:
        log.error("Failed to generate curriculum for file %s: %s", filename, e)
        return FALLBACK_ROADMAP
