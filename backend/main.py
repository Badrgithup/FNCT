from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from typing import Optional
from schemas import ClassificationRequest, ClassificationResponse, RAGRequest, RAGResponse
from nlp_service import classify_report, generate_rag_response
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Municipal E-Governance Platform API",
    description="Dual Engine: NLP Routing for Citizen Reports & Baladiya-Bot RAG Assistant",
    version="3.0.0"
)

# ==========================================
# 1. NLP CLASSIFICATION ENDPOINT
# ==========================================
@app.post("/api/v1/reports/classify", response_model=ClassificationResponse, tags=["Classification Engine"])
def classify_report_endpoint(
    localisation: str = Form(..., description="The user's GPS coordinates or typed location"),
    user_input: Optional[str] = Form(None, description="Optional written report from the citizen"),
    image_file: Optional[UploadFile] = File(None, description="Optional photo of the issue")
):
    if not user_input and not image_file:
        raise HTTPException(status_code=400, detail="You must provide either a text description or a photo.")
        
    try:
        image_bytes = image_file.file.read() if image_file else None
        result = classify_report(user_input, localisation, image_bytes)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# 2. BALADIYA-BOT RAG ENDPOINT
# ==========================================
@app.post("/api/v1/bot/ask", response_model=RAGResponse, tags=["Baladiya-Bot RAG"])
def ask_bot_endpoint(request: RAGRequest):
    try:
        result = generate_rag_response(request.user_question)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
