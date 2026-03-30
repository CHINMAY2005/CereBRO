import json
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from app.backend.llm_client import groq_client
from app.config import GROQ_MODEL

class DiagnosticQuestion(BaseModel):
    id: str = Field(description="Unique string ID for the question, e.g., 'q1'")
    text: str = Field(description="The question text")
    options: List[str] = Field(description="List of 4 multiple choice options")
    correct_option: str = Field(description="The exact text of the correct option")
    topic: str = Field(description="The topic this question belongs to from the topic tree")
    bloom_level: int = Field(description="Bloom's taxonomy level (1 to 6) for this question")
    explanation: str = Field(description="Explanation of the correct answer")

class DiagnosticQuizOutput(BaseModel):
    subject: str = Field(description="The subject of the quiz")
    questions: List[DiagnosticQuestion] = Field(description="List of diagnostic questions")

async def generate_diagnostic_quiz(subject: str, topics: List[Dict[str, Any]]) -> DiagnosticQuizOutput:
    """
    Generates a diagnostic quiz based on a subject and its topic tree.
    Uses the Groq API to generate structured standard JSON output.
    """
    topics_list = ", ".join([f"{t['name']} (Bloom level: {t.get('bloom_level', 1)})" for t in topics])
    
    system_prompt = (
        "You are an expert educational AI. Your task is to generate a comprehensive diagnostic quiz. "
        "Output ONLY valid JSON matching this exact structure:\n"
        "{\n"
        '  "subject": "subject name",\n'
        '  "questions": [\n'
        "    {\n"
        '      "id": "q1",\n'
        '      "text": "Question text here?",\n'
        '      "options": ["Option A", "Option B", "Option C", "Option D"],\n'
        '      "correct_option": "Option A",\n'
        '      "topic": "Topic Name",\n'
        '      "bloom_level": 1,\n'
        '      "explanation": "Why Option A is correct."\n'
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"Subject: {subject}\n"
        f"Topics: {topics_list}\n\n"
        "Guidelines:\n"
        "1. Create 1 question per topic.\n"
        "2. Complexity MUST match the specified Bloom's taxonomy level.\n"
        "3. Do NOT wrap the JSON in markdown code blocks or any other key."
    )

    if not groq_client:
        return DiagnosticQuizOutput(subject=subject, questions=[])

    try:
        completion = await groq_client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": "Generate the diagnostic quiz JSON now."}
            ],
            response_format={"type": "json_object"},
            temperature=0.3
        )
        
        response_content = completion.choices[0].message.content
        data = json.loads(response_content)
        
        # Robust handling for potential wrapper keys like "quiz" or "diagnostic_quiz"
        if "quiz" in data:
            data = data["quiz"]
        elif "diagnostic_quiz" in data:
            data = data["diagnostic_quiz"]
            
        return DiagnosticQuizOutput(**data)
        
    except Exception as e:
        print(f"Error generating diagnostic quiz: {e}")
        return DiagnosticQuizOutput(subject=subject, questions=[])

def analyze_diagnostic_results(results: List[Dict[str, Any]], all_topics: List[str]) -> Dict[str, float]:
    """
    Takes the students' answers, scores them, and identifies initial mastery levels.
    results format: [{"topic": "Kinematics", "correct": True}, {"topic": "Vectors", "correct": False}]
    Returns mastery dictionary: {"Kinematics": 0.5, "Vectors": 0.0}
    """
    topic_scores = {topic: {"total": 0, "correct": 0} for topic in all_topics}
    
    for ans in results:
        t = ans.get("topic")
        if t in topic_scores:
            topic_scores[t]["total"] += 1
            if ans.get("correct"):
                topic_scores[t]["correct"] += 1
                
    mastery = {}
    for topic, stats in topic_scores.items():
        if stats["total"] > 0:
            mastery[topic] = stats["correct"] / stats["total"]
        else:
            mastery[topic] = 0.0
            
    return mastery
