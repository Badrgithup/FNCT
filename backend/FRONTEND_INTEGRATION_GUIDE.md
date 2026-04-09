# Municipal E-Governance API - Frontend Integration Guide

Welcome to the backend integration guide! This document outlines the primary API endpoints provided by the Municipal E-Governance Platform.

### 🌐 Base Configuration
- **Base URL (Local)**: `http://127.0.0.1:8000`
- **Interactive Swagger Docs**: `http://127.0.0.1:8000/docs`

---

## 1. Baladiya-Bot (RAG Virtual Assistant)
**Endpoint**: `POST /api/v1/bot/ask`

This endpoint connects to the strict, zero-hallucination Baladiya-Bot.

### Request Payload (`application/json`)
```json
{
  "user_question": "Chneya l'awra9 mta3 el madhmoun?"
}
```

### Response (`application/json`)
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

---

## 2. Multimodal Classification Engine  (Issue Reporting)
**Endpoint**: `POST /api/v1/reports/classify`

This endpoint is dedicated to the Citizen Report Form. It features a **Multimodal Vision AI** that consumes photos, text, or both simultaneously to route the issue.

### Request Payload (`multipart/form-data`)
> [!IMPORTANT]
> You must construct a native `FormData` object.

| Field | Type | Required? | Description |
|---|---|---|---|
| `localisation` | Text String | **YES** | GPS Coordinates or manually typed address. |
| `user_input` | Text String | Optional* | The citizen's written complaint. |
| `image_file` | File / Blob | Optional* | A photo of the municipal issue (JPEG, PNG). |

#### 💻 Javascript Fetch Example:
```javascript
const formData = new FormData();
formData.append("localisation", "La Marsa, Rue 14 Janvier");
formData.append("user_input", "The streetlight is completely shattered.");
if (fileInput.files[0]) {
    formData.append("image_file", fileInput.files[0]);
}

const response = await fetch("http://127.0.0.1:8000/api/v1/reports/classify", {
    method: "POST",
    body: formData
});
```

---

## 3. Administrative Report Generator
This feature allows your frontend to instantly generate official, natively formatted Arabic administrative reports based on incident data (useful for printing or saving to the municipality's database).

### A. Generate Text Only
**Endpoint**: `POST /api/v1/admin/generate-report`

This returns the Arabic text for the report so you can display it natively in the frontend UI.
#### Request Payload (`application/json`):
```json
{
  "report_metadata": "Classification: ECLAIRAGE_PUBLIC. Urgency: MEDIUM. Location: La Marsa. Condition: Broken Streetlamp."
}
```
#### Response (`application/json`):
```json
{
  "arabic_report_content": "الجمهورية التونسية\nالبلدية...\nتقرير أمني وتدخلي بخصوص العطب في الإضاءة العامة..."
}
```

### B. Generate & Download PDF
**Endpoint**: `POST /api/v1/admin/download-pdf`

This returns an actual `.pdf` file download. The PDF automatically enforces Right-to-Left (RTL) Arabic shaping so it behaves perfectly on all devices!

#### Request Payload (`application/json`):
```json
{
  "report_metadata": "Classification: ECLAIRAGE_PUBLIC. Urgency: MEDIUM. Location: La Marsa."
}
```
**Frontend Tip**: Use `window.open()` or configure your fetch to handle `blob` downloads to prompt the browser to save the generated PDF file.
