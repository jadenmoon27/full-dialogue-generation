import os
from urllib.parse import urlsplit

import pandas as pd
import PyPDF2
import requests
from flask import request, jsonify, send_file, Blueprint

# Create a Flask Blueprint for the generate route
generate_bp = Blueprint("generate", __name__)

def colab_endpoint():
    """Accept only an explicitly configured HTTPS inference URL."""
    url = os.environ.get("COLAB_BACKEND_URL", "").strip()
    try:
        endpoint = urlsplit(url)
    except ValueError:
        return None
    if (endpoint.scheme == "https" and endpoint.hostname
            and endpoint.username is None and endpoint.path == "/generate"
            and not endpoint.query and not endpoint.fragment):
        return url
    return None

def parse_pdf(file_stream):
    # Extract all text from the uploaded PDF file
    reader = PyPDF2.PdfReader(file_stream)
    return "\n".join([page.extract_text() for page in reader.pages])

def parse_csv(file_stream):
    # Read CSV and combine patient and therapist lines into a formatted string
    df = pd.read_csv(file_stream)
    return "\n".join([f"{row['Patient']}\n{row['Therapist']}" for _, row in df.iterrows()])

def build_prompt(book_text, starter_dialogue):
    # Construct the full prompt to send to the LLM
    return f"""
You are a professional therapist. Based on the following therapy guide and ongoing dialogue, continue the conversation empathetically and realistically.

--- Therapy Guide ---
{book_text}

--- Conversation so far ---
{starter_dialogue}

--- Continue the conversation starting as Therapist. Respond with realistic alternating lines between Patient and Therapist until a natural stopping point. ---
"""

@generate_bp.route("/generate", methods=["POST"])
def generate_dialogue():
    endpoint = colab_endpoint()
    if not endpoint:
        return jsonify({
            "response": "Set COLAB_BACKEND_URL to your notebook's HTTPS /generate URL and restart the app."
        }), 503
    try:
        # Receive uploaded files from the client
        files = {
            "pdf": request.files["pdf"],
            "csv": request.files["csv"]
        }

        # Send the files to the LLM backend running in Colab
        response = requests.post(
            endpoint, files=files, timeout=(10, 300), allow_redirects=False
        )

        if response.status_code == 200:
            # Save the model's response as a downloadable CSV
            output_path = "generated_dialogue.csv"
            with open(output_path, "wb") as f:
                f.write(response.content)
            return send_file(output_path, as_attachment=True)
        else:
            # If Colab returns an error, send it back to the client
            return jsonify({"response": f"Colab Error: {response.text}"}), 500

    except requests.Timeout:
        return jsonify({"response": "Colab timed out. Check that the notebook is running."}), 504
    except requests.RequestException:
        return jsonify({"response": "Could not contact the configured Colab server."}), 502
    except Exception as e:
        # Catch any other error and return a JSON error message
        return jsonify({"response": f"Proxy Error: {str(e)}"}), 500
