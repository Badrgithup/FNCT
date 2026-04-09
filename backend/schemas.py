from typing import Literal, List
from pydantic import BaseModel, Field

# --- CLASSIFICATION API SCHEMAS ---

class ClassificationRequest(BaseModel):
    user_input: str = Field(..., description="The unstructured citizen report")

class ClassificationResponse(BaseModel):
    user_provided_localisation: str = Field(description="The exact localization string provided by the user.")
    ai_validated_localisation: str = Field(description="The AI's verification or extraction of the location combining user text, GPS logic, and image.")
    reasoning_engine: str = Field(description="1-sentence internal logic explaining category and urgency")
    category: Literal[
        "VOIRIE_ET_INFRASTRUCTURE", 
        "PROPRETE_ET_DECHETS", 
        "ECLAIRAGE_PUBLIC", 
        "EAU_ET_ASSAINISSEMENT", 
        "ESPACES_VERTS", 
        "POLICE_MUNICIPALE_ET_URBANISME", 
        "HYGIENE_ET_SANTE", 
        "ADMINISTRATIF"
    ] = Field(description="The exact category name")
    routing_destination: Literal[
        "DIRECTION_TECHNIQUE", 
        "SERVICE_PROPRETE", 
        "SERVICE_ELECTRIQUE", 
        "EXTERNAL_ONAS_SONEDE", 
        "SERVICE_PARCS", 
        "POLICE_MUNICIPALE", 
        "SERVICE_HYGIENE", 
        "BUREAU_DES_CITOYENS"
    ] = Field(description="The exact routing ID")
    urgency_level: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"] = Field(description="The urgency level")
    actionability_score: int = Field(ge=1, le=10, description="1 to 10 scale indicating how clear and actionable the report is")
    citizen_sentiment: Literal["FRUSTRATED", "NEUTRAL", "PANICKED", "INQUIRING"] = Field(description="The sentiment of the citizen")
    extracted_locations: List[str] = Field(description="Any mentioned street names, landmarks, or cities")
    redacted_summary: str = Field(description="A professional, actionable 2-sentence summary of the issue with PII removed, written in French")
    requires_immediate_attention: bool = Field(...)
    detected_languages: List[str] = Field(description="Languages detected in the input report")

# --- RAG BOT API SCHEMAS ---

class RAGRequest(BaseModel):
    user_question: str = Field(..., description="The question asked by the citizen")

class RAGResponse(BaseModel):
    internal_verification: str = Field(
        description="Chain of thought: 1. What is the user asking? 2. What does the context say? 3. Is the answer fully in the context?"
    )
    source_documents_used: List[str] = Field(
        description="List any specific page numbers, articles, or decree numbers mentioned in the context"
    )
    hallucination_check_passed: bool = Field(
        description="True ONLY if the answer is 100% found in the context"
    )
    citizen_response: str = Field(
        description="The final, polite response to the user. Format any required documents as clear bullet points."
    )
    response_language: Literal["FR", "AR", "TN_DERJA"] = Field(
        description="The language of the response"
    )

# --- REPORT GENERATOR API SCHEMAS ---

class ReportGenerationRequest(BaseModel):
    report_metadata: str = Field(..., description="The raw classification data (category, location, summary, etc.) to base the report on.")

class ReportGenerationResponse(BaseModel):
    arabic_report_content: str = Field(description="The formal administrative report written exclusively in Arabic.")
