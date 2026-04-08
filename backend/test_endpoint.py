import requests
import json

url = "http://127.0.0.1:8000/api/v1/bot/ask"
payload = {
    "user_question": "Chneya lawra9 lasma l madhmoun wlada?",
    "retrieved_vector_context": "- Article 4: L'obtention d'un extrait de naissance (Madhmoun) nécessite la présentation de la carte d'identité nationale (CIN) du demandeur ou le livret de famille."
}
headers = {
    "Content-Type": "application/json"
}

print("Sending request to:", url)
print("Payload:", json.dumps(payload, indent=2))

try:
    response = requests.post(url, json=payload, headers=headers)
    print("\n--- Response ---")
    print(f"Status Code: {response.status_code}")
    print("Response Body:")
    print(json.dumps(response.json(), indent=2))
except requests.exceptions.ConnectionError:
    print("\nError: Could not connect to the API. Is Uvicorn running on port 8000?")
