from flask import Flask, request
import requests
import os

app = Flask(__name__)

ZAMMAD_URL = os.getenv("ZAMMAD_URL", "http://zammad-nginx:8080")
ZAMMAD_TOKEN = os.getenv("ZAMMAD_TOKEN", "")
HEADERS = {"Authorization": f"Token token={ZAMMAD_TOKEN}"}

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    ticket_id = data.get('ticket', {}).get('id')
    owner_id = data.get('ticket', {}).get('owner_id')

    if not ticket_id or not owner_id or owner_id == 1:
        return "OK", 200

    user_res = requests.get(f"{ZAMMAD_URL}/api/v1/users/{owner_id}", headers=HEADERS)
    if user_res.status_code != 200:
        return "OK", 200

    user_data = user_res.json()
    disponible = user_data.get('disponibilidad_actual', True)

    if not disponible:
        requests.put(f"{ZAMMAD_URL}/api/v1/tickets/{ticket_id}", json={"owner_id": 1}, headers=HEADERS)

        note_data = {
            "ticket_id": ticket_id,
            "subject": "Asignación Rechazada",
            "body": "❌ Asignación denegada por el sistema: El ingeniero seleccionado se encuentra actualmente OCUPADO.",
            "type": "note",
            "internal": True
        }
        requests.post(f"{ZAMMAD_URL}/api/v1/ticket_articles", json=note_data, headers=HEADERS)

    return "OK", 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)