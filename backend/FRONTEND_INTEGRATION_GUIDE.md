# Municipal E-Governance API - Frontend Integration Guide

Welcome to the backend integration guide! This document outlines the two primary API endpoints provided by the Municipal E-Governance Platform, designed to help frontend developers quickly implement the citizen reporting and virtual assistant interfaces.

### 🌐 Base Configuration
- **Base URL (Local)**: `http://127.0.0.1:8000`
- **Interactive Swagger Docs**: `http://127.0.0.1:8000/docs`

---

## 1. Baladiya-Bot (RAG Virtual Assistant)
**Endpoint**: `POST /api/v1/bot/ask`

This endpoint connects to the strict, zero-hallucination Baladiya-Bot. It is used to build the chat interface where citizens ask questions about municipal procedures.

### Request Payload (`application/json`)
You must send a raw JSON body containing the citizen's question. 

```json
{
  "user_question": "Chneya l'awra9 mta3 el madhmoun?"
}
```

### Response (`application/json`)
The Bot returns a strict JSON structure containing the final response to the user in their detected dialect, alongside hallucination validation checks.

```json
{
  "internal_verification": "1. User is asking about... 2. Context says... 3. Yes.",
  "source_documents_used": [
    "Guide_Services_2021.pdf Page 14"
  ],
  "hallucination_check_passed": true,
  "citizen_response": "Bonjour ! Pour obtenir un extrait de naissance, vous devez présenter votre carte d'identité nationale (CIN).",
  "response_language": "FR"
}
```

**Frontend Tip**: Display `citizen_response` directly to the user in the Chat UI. You can hide the internal reasoning metrics or use them for debugging.

---

## 2. Multimodal Classification Engine  (Issue Reporting)
**Endpoint**: `POST /api/v1/reports/classify`

This endpoint is dedicated to the Citizen Report Form (e.g., reporting a pothole, broken streetlight). It features a **Multimodal Vision AI** that can consume photos, text, or both simultaneously to route the issue to the correct department.

### Request Payload (`multipart/form-data`)
> [!IMPORTANT]
> Because this endpoint accepts physical image files, you **cannot** send a standard JSON payload. You must construct a native `FormData` object in your Javascript/Typescript.

| Field | Type | Required? | Description |
|---|---|---|---|
| `localisation` | Text String | **YES** | GPS Coordinates or manually typed address (e.g., "Tunis Medina"). |
| `user_input` | Text String | Optional* | The citizen's written complaint. |
| `image_file` | File / Blob | Optional* | A photo of the municipal issue (JPEG, PNG). |

*\*Note: You must submit AT LEAST `user_input` OR `image_file`. Sending a completely empty request besides the localisation will return a 400 Bad Request error.*

#### 💻 Javascript Fetch Example:
```javascript
const formData = new FormData();
formData.append("localisation", "La Marsa, Rue 14 Janvier");
formData.append("user_input", "The streetlight is completely shattered.");
// Assuming 'fileInput' is a reference to an HTML <input type="file">
if (fileInput.files[0]) {
    formData.append("image_file", fileInput.files[0]);
}

const response = await fetch("http://127.0.0.1:8000/api/v1/reports/classify", {
    method: "POST",
    body: formData // Note: DO NOT set 'Content-Type' header! Let the browser set it automatically with the boundary hash.
});
```

### Response (`application/json`)
The AI evaluates both the Text and the Photo simultaneously, verifies the location, and returns an exact bureaucratic routing decision.

```json
{
  "user_provided_localisation": "La Marsa, Rue 14 Janvier",
  "ai_validated_localisation": "La Marsa, Rue 14 Janvier - Lampadaire identifié depuis l'image.",
  "reasoning_engine": "The citizen states the streetlight is broken and the image confirms a shattered bulb, engaging the electrical service.",
  "category": "ECLAIRAGE_PUBLIC",
  "routing_destination": "SERVICE_ELECTRIQUE",
  "urgency_level": "MEDIUM",
  "actionability_score": 9,
  "citizen_sentiment": "FRUSTRATED",
  "extracted_locations": [
    "La Marsa",
    "Rue 14 Janvier"
  ],
  "redacted_summary": "Un lampadaire est signalé comme étant complètement brisé sur la voie publique. Intervention nécessaire pour le remplacement.",
  "requires_immediate_attention": false,
  "detected_languages": [
    "English"
  ]
}
```

**Frontend Tip**: After receiving this payload, direct the user to a Success Screen and display the `redacted_summary` back to them as confirmation of the report logging.
