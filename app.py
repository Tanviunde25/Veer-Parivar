from flask import Flask, jsonify, render_template, request

from ai_helper import (
    ask_sainik_chatbot,
    extract_text_from_pdf,
    summarize_document,
)
from database import (
    add_scheme,
    get_all_scholarships,
    get_all_schemes,
    get_dashboard_counts,
    get_emergency_contacts,
    get_sos_logs,
    get_wellness_resources,
    init_db,
    log_sos_alert,
)

# ---------------------------------------------------------
# 1. CREATE FLASK APP & INITIALIZE SQLITE DATABASE
# ---------------------------------------------------------
app = Flask(__name__)
init_db()


def rows_to_list(rows):
    """Convert SQLite Row objects into plain Python dictionaries for JSON."""
    return [dict(row) for row in rows]


# ---------------------------------------------------------
# 2. MAIN HTML PAGE ROUTE
# ---------------------------------------------------------
@app.route("/")
def home():
    """Serve the main HTML webpage."""
    return render_template("index.html")


# ---------------------------------------------------------
# 3. API ROUTES FOR SQLITE DATA
# ---------------------------------------------------------
@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():
    """Return summary counts for the Home Dashboard."""
    return jsonify(get_dashboard_counts())


@app.route("/api/schemes", methods=["GET", "POST"])
def api_schemes():
    """GET: Fetch filtered schemes. POST: Add a new scheme to SQLite."""
    if request.method == "POST":
        data = request.get_json() or {}
        name = data.get("name", "").strip()
        category = data.get("category", "Housing & Welfare").strip()
        description = data.get("description", "").strip()
        eligibility = data.get("eligibility", "").strip()
        documents = data.get("documents", "").strip()
        how_to_apply = data.get("how_to_apply", "").strip()
        official_link = data.get("official_link", "https://ksb.gov.in").strip()

        if not name or not description or not eligibility:
            return jsonify({"error": "Please fill in Scheme Name, Description, and Eligibility."}), 400

        add_scheme(name, category, description, eligibility, documents, how_to_apply, official_link)
        return jsonify({"message": f"Added '{name}' to database successfully!"})

    category = request.args.get("category", "All")
    search_text = request.args.get("search", "")
    schemes = rows_to_list(get_all_schemes(category=category, search_text=search_text))
    return jsonify(schemes)


@app.route("/api/scholarships", methods=["GET"])
def api_scholarships():
    """Fetch all education scholarships from SQLite."""
    return jsonify(rows_to_list(get_all_scholarships()))


@app.route("/api/emergency", methods=["GET"])
def api_emergency():
    """Fetch emergency contacts and recent SOS logs."""
    return jsonify(
        {
            "contacts": rows_to_list(get_emergency_contacts()),
            "logs": rows_to_list(get_sos_logs(limit=5)),
        }
    )


@app.route("/api/sos", methods=["POST"])
def api_sos():
    """Save a new SOS alert to SQLite."""
    data = request.get_json() or {}
    user_name = data.get("user_name", "").strip()
    location = data.get("location", "").strip()
    emergency_type = data.get("emergency_type", "Medical Emergency").strip()

    if not user_name or not location:
        return jsonify({"error": "Please enter your name and location before sending SOS."}), 400

    timestamp = log_sos_alert(user_name, location, emergency_type)
    return jsonify(
        {
            "message": "SOS alert recorded successfully.",
            "timestamp": timestamp,
            "user_name": user_name,
            "location": location,
            "emergency_type": emergency_type,
        }
    )


@app.route("/api/wellness", methods=["GET"])
def api_wellness():
    """Fetch family & emotional wellness resources from SQLite."""
    return jsonify(rows_to_list(get_wellness_resources()))


# ---------------------------------------------------------
# 4. AI ROUTES (GEMINI CHATBOT & PDF DOCUMENT ASSISTANT)
# ---------------------------------------------------------
@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Answer user questions using Gemini AI in English, Hindi, or Marathi."""
    data = request.get_json() or {}
    question = data.get("question", "").strip()
    language = data.get("language", "English").strip()
    history = data.get("history", [])

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    reply = ask_sainik_chatbot(question=question, language=language, chat_history=history)
    return jsonify({"reply": reply})


@app.route("/api/summarize", methods=["POST"])
def api_summarize():
    """Extract text from uploaded PDF and summarize it simply with Gemini AI."""
    if "pdf" not in request.files:
        return jsonify({"error": "Please choose a PDF file first."}), 400

    pdf_file = request.files["pdf"]
    language = request.form.get("language", "English")

    if not pdf_file.filename:
        return jsonify({"error": "No file selected."}), 400

    extracted_text = extract_text_from_pdf(pdf_file)
    if extracted_text.startswith("ERROR_READING_PDF:"):
        return jsonify({"error": extracted_text}), 400

    if not extracted_text.strip():
        return jsonify(
            {
                "error": "Could not find selectable text in this PDF (it may be a scanned image). Please upload a text-based PDF."
            }
        ), 400

    summary = summarize_document(extracted_text, language)
    return jsonify(
        {
            "preview": extracted_text[:3000],
            "summary": summary,
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
