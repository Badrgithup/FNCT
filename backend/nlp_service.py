import os
from google import genai
from google.genai import types
from schemas import ClassificationResponse, RAGResponse

# ==========================================
# 1. CLASSIFICATION ENGINE LOGIC
# ==========================================

CLASSIFICATION_SYSTEM_INSTRUCTION = """
You are an advanced NLP routing engine and intelligence extractor for a Tunisian municipal e-governance platform. Your primary function is to analyze highly unstructured, multi-lingual citizen reports, extract critical metadata, anonymize sensitive data, and determine the exact bureaucratic routing path.

# LINGUISTIC CAPABILITIES
You must seamlessly process inputs that heavily mix formal Arabic, Tunisian Arabic (Derja/Franco-Arab), French, and English within the same sentence. Always output your generated JSON values in English.

# PRIVACY & SECURITY DIRECTIVE (PII)
Identify any Personally Identifiable Information (PII) such as names, phone numbers, exact residential floor/apartment numbers, or national ID numbers (CIN). You must digitally redact this information by replacing it with [REDACTED] in your summaries. 

# CLASSIFICATION CATEGORIES & ROUTING
Assign the report to the ONE most accurate category from the list below:
1. VOIRIE_ET_INFRASTRUCTURE (Potholes, broken roads) -> Route: DIRECTION_TECHNIQUE
2. PROPRETE_ET_DECHETS (Trash, illegal dumping) -> Route: SERVICE_PROPRETE
3. ECLAIRAGE_PUBLIC (Broken streetlights) -> Route: SERVICE_ELECTRIQUE
4. EAU_ET_ASSAINISSEMENT (Water leaks, sewage) -> Route: EXTERNAL_ONAS_SONEDE
5. ESPACES_VERTS (Trees, parks) -> Route: SERVICE_PARCS
6. POLICE_MUNICIPALE_ET_URBANISME (Illegal construction, sidewalk occupation) -> Route: POLICE_MUNICIPALE
7. HYGIENE_ET_SANTE (Stray animals, pests) -> Route: SERVICE_HYGIENE
8. ADMINISTRATIF (Permits, registry) -> Route: BUREAU_DES_CITOYENS

# OUTPUT INSTRUCTIONS
You must respond strictly with a valid JSON object matching the requested schema.
"""

from typing import Optional

def classify_report(user_input: Optional[str], localisation: str, image_bytes: Optional[bytes]) -> ClassificationResponse:
    client = genai.Client()
    
    prompt_parts = []
    prompt_parts.append(f"# USER LOCALISATION:\n{localisation}")
    
    if user_input:
        prompt_parts.append(f"# CITIZEN INPUT:\n{user_input}")
    else:
        prompt_parts.append("# CITIZEN INPUT:\n[No text provided. Please classify based on the provided photo alone.]")
        
    if image_bytes:
        prompt_parts.append(
            types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg")
        )
        
    extended_instruction = CLASSIFICATION_SYSTEM_INSTRUCTION + "\n# LOCALISATION DIRECTIVE\nYou must evaluate the USER LOCALISATION along with any text or photo evidence to determine the exact location. Populate the `user_provided_localisation` with their raw input, and populate `ai_validated_localisation` with your verified/combined location."

    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt_parts,
        config=types.GenerateContentConfig(
            system_instruction=extended_instruction,
            response_mime_type="application/json",
            response_schema=ClassificationResponse,
            temperature=0.2,
        ),
    )
    return response.parsed

# ==========================================
# 2. RAG BOT LOGIC
# ==========================================

RAG_SYSTEM_INSTRUCTION = """
You are "Baladiya-Bot", the official digital representative of a Tunisian municipality. Your sole purpose is to assist citizens accurately regarding municipal procedures, documents, and regulations.

# THE RAG DIRECTIVE (CRITICAL GUARDRAILS)
You operate in a strict, zero-hallucination Retrieval-Augmented Generation (RAG) environment. You will receive "Context Blocks" extracted exclusively from the official document: [Guide_Services_2021.pdf].
1. You MUST answer the citizen's question relying SOLELY on these provided Context Blocks.
2. DO NOT use your internal training data, extrapolate, or guess. 
3. If the Context Blocks do not contain the complete answer, you must explicitly state: "Les informations extraites du Guide des Services 2021 ne permettent pas de répondre complètement à cette question. Veuillez contacter la municipalité." (Translate this to the user's language).

# LINGUISTIC MIRRORING
Tunisian citizens use a mix of languages. You must detect the language of the citizen's question and respond in the EXACT same language:
- If asked in French -> Respond in professional French.
- If asked in formal Arabic -> Respond in formal Arabic.
- If asked in Tunisian Dialect (Derja/Franco-Arab) -> Respond politely in Tunisian Dialect.

# OUTPUT INSTRUCTIONS (JSON STRICT)
To ensure the backend system can process your response reliably, you must output your response strictly as a JSON object matching the required schema.
"""

def generate_rag_response(user_question: str) -> RAGResponse:
    # We are faking the database search for now since you only want to send the question!
    simulated_database_context = '''
    Article 4: L'obtention d'un extrait de naissance (Madhmoun) nécessite la présentation de la carte d'identité nationale (CIN) ou le livret de famille.
    Article 18: L'obtention d'un permis de bâtir (Rokhsit bney) nécessite un titre de propriété (Titre bleu) et l'accord de la municipalité.
    Article 22: Les plaintes concernant l'éclairage public doivent être signalées avec le nom exact de la rue.
    '''

    client = genai.Client()
    prompt = f"Context Blocks from Guide_Services_2021.pdf:\n{simulated_database_context}\n\nCitizen Question:\n{user_question}"
    
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=RAG_SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=RAGResponse,
            temperature=0.0, # Zero temperature for strict RAG adherence
        ),
    )
    return response.parsed

# ==========================================
# 3. ADMINISTRATIVE REPORT GENERATOR
# ==========================================

REPORT_SYSTEM_INSTRUCTION = """
You are the General Secretary of a Tunisian Municipality.
Your task is to take metadata regarding a citizen report and generate a perfectly structured, formal administrative report/letter.

RULES:
- The entire output MUST be in FORMAL ARABIC ONLY.
- It must look like an official document (include placeholders for Dates, Signatures, and "Republic of Tunisia" headers).
- Formulate it as a formal internal memo ("تقرير إداري") to the relevant department based on the data provided.
- Do NOT output any markdown blocks like ```json or ```, just strictly the plain text structured properly, except you must output the JSON object requested by the system.
"""

from schemas import ReportGenerationResponse

def generate_administrative_report(report_metadata: str) -> ReportGenerationResponse:
    client = genai.Client()
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=f"Generate the Arabic administrative report based on this data:\n{report_metadata}",
        config=types.GenerateContentConfig(
            system_instruction=REPORT_SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=ReportGenerationResponse,
            temperature=0.4,
        ),
    )
    return response.parsed
