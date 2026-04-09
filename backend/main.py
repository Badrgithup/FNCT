from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from typing import Optional
from schemas import ClassificationRequest, ClassificationResponse, RAGRequest, RAGResponse
from nlp_service import classify_report, generate_rag_response
import os
from dotenv import load_dotenv

load_dotenv()

from fastapi.middleware.cors import CORSMiddleware
from geo_service import generate_mock_services_geojson

app = FastAPI(
    title="Municipal E-Governance Platform API",
    description="Dual Engine: NLP Routing for Citizen Reports & Baladiya-Bot RAG Assistant",
    version="3.0.0"
)

# Enable CORS for the Frontend Geographic Dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for local testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# 0. GEO-SPATIAL MAP ENDPOINT
# ==========================================
@app.get("/api/services", tags=["Geospatial Map"])
def geo_services_endpoint():
    # In production, this queries PostGIS database using ST_AsGeoJSON
    # For now, generate the 500+ services requested in the prompt dynamically
    return generate_mock_services_geojson(1000)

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

# ==========================================
# 3. ADMINISTRATIVE REPORT GENERATOR ENDPOINTS
# ==========================================
from schemas import ReportGenerationRequest, ReportGenerationResponse
from nlp_service import generate_administrative_report
from pdf_service import generate_arabic_pdf
from fastapi.responses import FileResponse
import uuid

@app.post("/api/v1/admin/generate-report", response_model=ReportGenerationResponse, tags=["Report Generator"])
def generate_report_text(request: ReportGenerationRequest):
    try:
        result = generate_administrative_report(request.report_metadata)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/admin/download-pdf", tags=["Report Generator"])
def download_pdf(request: ReportGenerationRequest):
    try:
        # 1. Generate the Arabic Text via AI
        result = generate_administrative_report(request.report_metadata)
        
        # 2. Build the PDF Document
        filename = f"Rapport_Intervention_{uuid.uuid4().hex[:6]}.pdf"
        file_path = os.path.join(os.getcwd(), filename)
        generate_arabic_pdf(result.arabic_report_content, file_path)
        
        # Return as PDF file download
        return FileResponse(path=file_path, filename=filename, media_type="application/pdf")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
