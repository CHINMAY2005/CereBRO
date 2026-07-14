import os
import uuid
import asyncio
from contextlib import asynccontextmanager
from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException, Request, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import bcrypt

from app.models.database import engine, Base, get_db, SessionLocal
import app.models.student
import app.models.topic
import app.models.flashcard

from app.logger import get_logger
from app.backend.llm_client import process_chat
from app.ingestion.chunker import ingest

log = get_logger("backend.main")

security = HTTPBearer()

def get_current_student(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    token = credentials.credentials
    from app.models.student import UserSession, Student
    session = db.query(UserSession).filter(UserSession.token == token).first()
    if not session:
        raise HTTPException(status_code=401, detail="Invalid session token")
    student = db.query(Student).filter(Student.id == session.student_id).first()
    if not student:
        raise HTTPException(status_code=401, detail="Student not found")
    return student

class RegisterRequest(BaseModel):
    username: str
    password: str
    name: str
    interests: List[str] = []

class LoginRequest(BaseModel):
    username: str
    password: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="CereBro Learning API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1", "http://localhost", "http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Auth Endpoints ───────────────────────────────────────────────────────────

@app.post("/auth/register")
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    from app.models.student import Student
    existing = db.query(Student).filter(Student.username == req.username).first()
    if existing:
        raise HTTPException(status_code=400, detail="Username is already taken")
    
    salt = bcrypt.gensalt()
    pwd_hash = bcrypt.hashpw(req.password.encode('utf-8'), salt).decode('utf-8')
    
    student = Student(
        username=req.username,
        password_hash=pwd_hash,
        name=req.name,
        interests=req.interests,
        current_subject="AI Learning"
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return {"status": "success", "username": student.username}


@app.post("/auth/login")
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    from app.models.student import Student, UserSession
    student = db.query(Student).filter(Student.username == req.username).first()
    if not student:
        raise HTTPException(status_code=400, detail="Invalid username or password")
        
    if not bcrypt.checkpw(req.password.encode('utf-8'), student.password_hash.encode('utf-8')):
        raise HTTPException(status_code=400, detail="Invalid username or password")
        
    token = str(uuid.uuid4())
    session = UserSession(token=token, student_id=student.id)
    db.add(session)
    db.commit()
    
    return {
        "status": "success",
        "token": token,
        "username": student.username,
        "name": student.name,
        "interests": student.interests,
        "current_subject": student.current_subject
    }


@app.post("/auth/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    from app.models.student import UserSession
    token = credentials.credentials
    session = db.query(UserSession).filter(UserSession.token == token).first()
    if session:
        db.delete(session)
        db.commit()
    return {"status": "success"}


class SettingsUpdate(BaseModel):
    groq_model: str = None
    tts_rate: str = None
    tts_voice: str = None

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.post("/upload")
async def upload_documents(files: List[UploadFile] = File(...)):
    """Accepts document files (PDF, TXT, MD, DOCX, CSV), saves them, and ingests them into Chroma."""
    doc_dir = "documents"
    os.makedirs(doc_dir, exist_ok=True)
    
    total_chunks = 0
    processed_files = []
    
    try:
        for file in files:
            original_name = file.filename
            file_path = os.path.join(doc_dir, original_name)
            with open(file_path, "wb") as f:
                f.write(await file.read())

            chunks_added = ingest(file_path, original_filename=original_name)

            if chunks_added == -1:
                # Scanned / image-only PDF — no text extractable without OCR
                try: os.remove(file_path) 
                except: pass
                raise HTTPException(
                    status_code=422,
                    detail=(
                        f"'{original_name}' appears to be a scanned/image-based PDF. "
                        "Text cannot be extracted without OCR. "
                        "Please use a digital (text-based) PDF, or copy-paste the text content manually."
                    )
                )

            total_chunks += chunks_added
            processed_files.append(original_name)

        return {"status": "success", "files": processed_files, "chunks_added": total_chunks}
    except HTTPException:
        raise
    except Exception as e:
        log.error("Upload failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents")
async def list_documents():
    """Returns the list of ingested, persisted documents."""
    from app.ingestion.chunker import _load_registry
    return {"documents": list(_load_registry())}

@app.delete("/documents/{filename:path}")
async def delete_document(filename: str):
    """Deletes a document from ChromaDB and the ingested registry."""
    from app.rag import vector_store
    from app.ingestion.chunker import _load_registry, _save_registry

    try:
        # Delete from ChromaDB
        vector_store._col.delete(where={"source": filename})
        log.info("Deleted chunks for '%s' from vector store", filename)

        # Remove from ingested tracking registry
        registry = _load_registry()
        if filename in registry:
            registry.remove(filename)
            _save_registry(registry)
            log.info("Removed '%s' from ingestion registry", filename)

        return {"status": "success", "deleted": filename}
    except Exception as e:
        log.error("Failed to delete document '%s': %s", filename, e)
        raise HTTPException(status_code=500, detail=str(e))

# ── Voice Assistant Endpoints (Mocks) ──────────────────────────────────────────

@app.get("/voice/status")
async def get_voice_status():
    return {"listening": False}

@app.post("/voice/start")
async def start_voice():
    return {"status": "success"}

@app.post("/voice/stop")
async def stop_voice():
    return {"status": "success"}

@app.websocket("/voice/ws")
async def voice_ws_mock(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass

# ── Educational Endpoints ────────────────────────────────────────────────────

from app.models.student import Student

class StudentProfileUpdate(BaseModel):
    name: str = None
    interests: list = None
    current_subject: str = None

@app.post("/student/profile")
async def create_student_profile(profile: StudentProfileUpdate, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    if profile.name is not None: student.name = profile.name
    if profile.interests is not None: student.interests = profile.interests
    if profile.current_subject is not None: student.current_subject = profile.current_subject
    db.commit()
    db.refresh(student)
    return {"status": "success", "student": {"name": student.name, "interests": student.interests, "current_subject": student.current_subject}}

@app.get("/student/profile")
async def get_student_profile(student: Student = Depends(get_current_student)):
    return {
        "name": student.name,
        "interests": student.interests,
        "current_subject": student.current_subject,
        "study_streak": student.study_streak
    }

@app.post("/diagnostic/start")
async def start_diagnostic(filename: str | None = None, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.diagnostic import generate_diagnostic_quiz
    from app.learning.curriculum_generator import generate_curriculum, generate_curriculum_from_document
    
    if filename:
        data = await generate_curriculum_from_document(filename)
    else:
        subject = student.current_subject
        data = await generate_curriculum(subject)
        
    quiz = await generate_diagnostic_quiz(data["subject"], data["topics"])
    return quiz

@app.post("/diagnostic/submit")
async def submit_diagnostic(request: Request, filename: str | None = None, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.diagnostic import analyze_diagnostic_results
    from app.learning.curriculum_generator import generate_curriculum, generate_curriculum_from_document
    
    if filename:
        data = await generate_curriculum_from_document(filename)
    else:
        subject = student.current_subject
        data = await generate_curriculum(subject)
        
    topics_list = [t["name"] for t in data["topics"]]
    
    try:
        req_data = await request.json()
    except:
        req_data = {}
        
    mastery = analyze_diagnostic_results(req_data.get("answers", []), topics_list)
    
    current_mastery = dict(student.mastery_scores or {})
    current_mastery.update(mastery)
    student.mastery_scores = current_mastery
    student.current_subject = data["subject"]
    db.commit()
    
    return {"status": "success", "mastery_updated": mastery}

@app.get("/learning-path")
async def get_learning_path(filename: str | None = None, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.learning_path import generate_personalized_path
    from app.learning.curriculum_generator import generate_curriculum, generate_curriculum_from_document
    
    if filename:
        data = await generate_curriculum_from_document(filename)
    else:
        subject = student.current_subject
        data = await generate_curriculum(subject)
    
    mastery = student.mastery_scores if student.mastery_scores else {}
    
    path = generate_personalized_path(data["topics"], mastery)
    return {"path": path, "subject": data["subject"]}

@app.post("/quiz/generate")
async def generate_quiz(request: Request, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.adaptive_quiz import generate_adaptive_question, AdaptiveQuizContext
    try:
        req_data = await request.json()
        topic_name = req_data.get("topic", "Units & Measurements")
    except:
        topic_name = "Units & Measurements"
        
    current_mastery = student.mastery_scores.get(topic_name, 0.0) if student.mastery_scores else 0.0
    
    context = AdaptiveQuizContext(topic_name=topic_name, current_mastery=current_mastery)
    question = await generate_adaptive_question(context)
    
    if question:
        return {"status": "success", "question": question.model_dump()}
    else:
        return {"status": "error", "message": "Failed to generate question"}

@app.post("/quiz/submit")
async def submit_quiz(request: Request, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.adaptive_quiz import update_mastery
    try:
        req_data = await request.json()
    except:
        return {"status": "error"}
        
    topic_name = req_data.get("topic")
    is_correct = req_data.get("is_correct", False)
    difficulty = req_data.get("difficulty", 0.5)
    
    if topic_name:
        current_mastery = student.mastery_scores.get(topic_name, 0.0) if student.mastery_scores else 0.0
        new_mastery = update_mastery(current_mastery, difficulty, is_correct)
        
        mastery_dict = dict(student.mastery_scores or {})
        mastery_dict[topic_name] = new_mastery
        student.mastery_scores = mastery_dict
        db.commit()
        return {"status": "success", "new_mastery": new_mastery}
        
    return {"status": "error", "message": "Topic not found"}

from datetime import datetime, timezone
from app.models.flashcard import Flashcard
from fsrs import Card as FSRSCard, State

@app.get("/flashcards/due")
async def get_due_flashcards(filename: str | None = None, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    query = db.query(Flashcard).filter(
        Flashcard.student_id == student.id,
        Flashcard.due_date <= now
    )
    if filename:
        query = query.filter(Flashcard.source_file == filename)
        
    due_cards = query.limit(20).all()
    
    cards_out = []
    for c in due_cards:
        cards_out.append({
            "id": c.id,
            "front": c.front,
            "back": c.back,
            "topic_id": c.topic_id,
            "due": c.due_date.isoformat() if c.due_date else None,
            "reps": c.reps,
            "state": c.state
        })
    return {"cards": cards_out}

@app.post("/flashcards/generate")
async def generate_file_flashcards(filename: str, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.flashcard_engine import generate_flashcards_from_text, initialize_fsrs_card
    from app.rag import vector_store
    
    log.info("Generating flashcards for document: %s", filename)
    
    results = vector_store._col.get(where={"source": filename})
    if not results or not results["documents"]:
        log.warning("Flashcard generation failed: Document '%s' not found in vector store.", filename)
        raise HTTPException(status_code=404, detail=f"Document '{filename}' not found in vector store")
        
    docs = results["documents"]
    num_chunks = len(docs)
    
    if num_chunks <= 10:
        sample_chunks = docs
    else:
        step = num_chunks // 6
        sample_chunks = docs[:2] + docs[2:-2:step] + docs[-2:]
        
    sample_text = "\n\n".join(sample_chunks)
    log.info("Extracted %d sample chunks (%d chars) for LLM", len(sample_chunks), len(sample_text))
    
    topic_name = f"Key Concepts in {filename}"
    
    try:
        cards_data = await generate_flashcards_from_text(sample_text, topic_name)
    except Exception as e:
        log.error("Flashcard LLM call failed: %s", e)
        raise HTTPException(status_code=500, detail=str(e))
        
    if not cards_data:
        log.warning("No flashcards returned from LLM for document: %s", filename)
        raise HTTPException(status_code=422, detail="The AI could not extract any meaningful flashcards from this document chunk.")
        
    try:
        new_cards = []
        for card in cards_data:
            fsrs_card = initialize_fsrs_card()
            new_card = Flashcard(
                student_id=student.id,
                source_file=filename,
                front=card.front,
                back=card.back,
                state=fsrs_card.state.value,
                difficulty=fsrs_card.difficulty or 0.0,
                stability=fsrs_card.stability or 0.0,
                due_date=fsrs_card.due,
                last_review=fsrs_card.last_review
            )
            db.add(new_card)
            new_cards.append(new_card)
            
        db.commit()
        log.info("Successfully saved %d new flashcards for '%s'", len(new_cards), filename)
        return {"status": "success", "generated_count": len(new_cards)}
    except Exception as e:
        db.rollback()
        log.error("Failed to commit flashcards to DB: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

@app.post("/flashcards/review")
async def review_flashcard_endpoint(request: Request, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.flashcard_engine import review_flashcard
    try:
        req_data = await request.json()
    except:
        return {"status": "error"}
    
    card_id = req_data.get("id")
    rating = req_data.get("rating", "good")
    
    db_card = db.query(Flashcard).filter(Flashcard.id == card_id, Flashcard.student_id == student.id).first()
    if not db_card:
        return {"status": "error", "message": "Card not found"}
        
    fsrs_card = FSRSCard()
    fsrs_card.due = db_card.due_date.replace(tzinfo=timezone.utc) if db_card.due_date else datetime.now(timezone.utc)
    fsrs_card.state = State(db_card.state)
    fsrs_card.difficulty = db_card.difficulty
    fsrs_card.stability = db_card.stability
    fsrs_card.reps = db_card.reps
    fsrs_card.lapses = db_card.lapses
    fsrs_card.last_review = db_card.last_review.replace(tzinfo=timezone.utc) if db_card.last_review else None
    
    updated_fsrs_card = review_flashcard(fsrs_card, rating)
    
    db_card.due_date = updated_fsrs_card.due
    db_card.state = updated_fsrs_card.state.value
    db_card.difficulty = updated_fsrs_card.difficulty
    db_card.stability = updated_fsrs_card.stability
    db_card.reps = updated_fsrs_card.reps
    db_card.lapses = updated_fsrs_card.lapses
    db_card.last_review = updated_fsrs_card.last_review
    
    db.commit()
    return {"status": "success", "next_due": db_card.due_date.isoformat()}

@app.get("/dashboard/progress")
async def get_dashboard_progress(filename: str | None = None, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    from app.learning.curriculum_generator import generate_curriculum_from_document
    
    mastery = student.mastery_scores or {}
    subject = student.current_subject
    
    if filename:
        data = await generate_curriculum_from_document(filename)
        subject = filename
        if data and "topics" in data:
            doc_topics = [t["name"] for t in data["topics"]]
            mastery = {k: v for k, v in mastery.items() if k in doc_topics}
        else:
            mastery = {}
            
    return {
        "mastery": mastery,
        "study_streak": student.study_streak,
        "total_study_time": student.total_study_time,
        "subject": subject
    }

@app.get("/dashboard/parent")
async def get_parent_view(student: Student = Depends(get_current_student)):
    mastered = sum(1 for m in (student.mastery_scores or {}).values() if m >= 0.8)
    in_progress = sum(1 for m in (student.mastery_scores or {}).values() if 0 < m < 0.8)
    
    return {
        "summary": f"Student is maintaining a {student.study_streak}-day streak.",
        "mastered_topics": mastered,
        "in_progress_topics": in_progress,
        "total_study_time_mins": student.total_study_time // 60 if student.total_study_time else 0
    }


# ── Chat Session Management ──────────────────────────────────────────────────

@app.get("/sessions")
async def get_sessions(student: Student = Depends(get_current_student)):
    """Returns all chat sessions metadata."""
    from app.memory.storage import list_sessions
    return {"sessions": list_sessions(student.id)}

@app.get("/sessions/{session_id}")
async def get_session(session_id: str, student: Student = Depends(get_current_student)):
    """Returns a specific chat session with its messages."""
    from app.memory.storage import load_session
    session = load_session(student.id, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return session

@app.delete("/sessions/{session_id}")
async def delete_chat_session(session_id: str, student: Student = Depends(get_current_student)):
    """Deletes a chat session."""
    from app.memory.storage import delete_session
    delete_session(student.id, session_id)
    return {"status": "success"}

@app.put("/sessions/{session_id}")
async def rename_chat_session(session_id: str, request: Request, student: Student = Depends(get_current_student)):
    """Renames a chat session."""
    data = await request.json()
    new_title = data.get("title")
    if not new_title:
        raise HTTPException(status_code=400, detail="Title is required")
    from app.memory.storage import rename_session
    rename_session(student.id, session_id, new_title)
    return {"status": "success"}


@app.post("/dashboard/mastery/increment")
async def increment_mastery(topic_id: str, amount: float = 0.2, student: Student = Depends(get_current_student), db: Session = Depends(get_db)):
    scores = student.mastery_scores or {}
    current = scores.get(topic_id, 0.0)
    scores[topic_id] = min(1.0, current + amount)
    
    student.mastery_scores = dict(scores)
    db.commit()
    
    return {"status": "success", "topic_id": topic_id, "new_score": scores[topic_id]}


@app.websocket("/chat/stream")
async def chat_stream(websocket: WebSocket, token: str = None):
    await websocket.accept()
    log.info("WebSocket connected.")
    
    if not token:
        token = websocket.query_params.get("token")
        
    if not token:
        import json
        await websocket.send_text(json.dumps({"type": "error", "content": "Unauthorized: No token provided"}))
        await websocket.close(code=1008)
        return
        
    db = SessionLocal()
    try:
        from app.models.student import UserSession, Student
        session = db.query(UserSession).filter(UserSession.token == token).first()
        if not session:
            await websocket.send_text(json.dumps({"type": "error", "content": "Unauthorized: Invalid token"}))
            await websocket.close(code=1008)
            return
        student = db.query(Student).filter(Student.id == session.student_id).first()
        if not student:
            await websocket.send_text(json.dumps({"type": "error", "content": "Unauthorized: Student not found"}))
            await websocket.close(code=1008)
            return
    except Exception as e:
        import json
        await websocket.send_text(json.dumps({"type": "error", "content": f"Auth error: {str(e)}"}))
        await websocket.close(code=1008)
        return
    finally:
        db.close()
        
    try:
        while True:
            data = await websocket.receive_json()
            question = data.get("question", "")
            history = data.get("history", [])
            session_id = data.get("session_id")
            attached_documents = data.get("attached_documents") or []
            if not attached_documents:
                legacy = data.get("attached_document")
                if legacy:
                    attached_documents = [legacy]
            
            if not question:
                continue
                
            log.info("Received query: %s for session: %s (docs: %s)", question, session_id, attached_documents)
            
            async def send_chunk(chunk_str: str):
                await websocket.send_text(chunk_str)
                
            source_filter = attached_documents if attached_documents else None
            response_text, _ = await process_chat(question, history, send_chunk, source_filter=source_filter)
            
            try:
                from app.memory.storage import save_session, new_session_id, _make_title
                from app.memory.models import Message
                
                if not session_id:
                    session_id = new_session_id()
                    title = _make_title(question)
                else:
                    from app.memory.storage import load_session
                    existing = load_session(student.id, session_id)
                    title = existing.get("title", _make_title(question)) if existing else _make_title(question)

                full_messages = [Message(role=m["role"], content=m["content"]) for m in history]
                full_messages.append(Message(role="user", content=question))
                full_messages.append(Message(role="assistant", content=response_text))
                
                save_session(student.id, session_id, title, full_messages)
                
                import json
                await websocket.send_text(json.dumps({"type": "session_meta", "session_id": session_id}))
            except Exception as e:
                log.error("Failed to save session: %s", e)
            
            import json
            await websocket.send_text(json.dumps({"type": "done"}))
            
    except WebSocketDisconnect:
        log.info("WebSocket disconnected.")
    except Exception as e:
        log.error("WebSocket error: %s", e)
        import json
        await websocket.send_text(json.dumps({"type": "error", "content": str(e)}))

