import os
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

# Load variables from .env file if it exists
load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"


def get_api_key():
    """Return the Gemini API key stored in the .env file."""
    return os.getenv("GEMINI_API_KEY", "").strip()


def call_gemini(prompt, api_key=None):
    """Send a prompt to Gemini API and return the text response."""
    key = (api_key or get_api_key()).strip()
    if not key:
        return "Gemini API key is missing in .env. Please add GEMINI_API_KEY to your .env file."

    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
        )
        return response.text or "No response was generated. Please try again."
    except Exception as error:
        return f"Could not connect to Gemini AI. Error details: {error}"


def ask_sainik_chatbot(question, language, chat_history, api_key=None):
    """Answer military-family questions simply in English, Hindi, or Marathi."""
    # Include the last few messages so the chatbot remembers context
    recent_history = ""
    for msg in chat_history[-4:]:
        role = "User" if msg["role"] == "user" else "Assistant"
        recent_history += f"{role}: {msg['content']}\n"

    prompt = f"""
You are 'Veer Parivar', a warm, respectful, and helpful AI assistant for Indian military families
(serving soldiers' families, ex-servicemen, and Veer Naris).

Instructions:
1. Reply ONLY in {language}. (If Hindi or Marathi, use simple everyday words in Devanagari script.)
2. Keep the answer short, clear, and easy to understand for someone who may not know technical or legal terms.
3. Help with topics like government welfare schemes (ECHS, SPARSH, KSB, CSD), scholarships (PMSS, AWES), emergency helplines, and family support.
4. Use bullet points or numbered steps when explaining procedures.
5. Remind the user to verify official dates and rules on official portals (such as ksb.gov.in, echs.gov.in, or sparsh.defencepension.gov.in) when needed.

Recent conversation:
{recent_history}

User's current question:
{question}
"""
    return call_gemini(prompt, api_key)


def extract_text_from_pdf(uploaded_file):
    """Read and combine text from all pages of an uploaded PDF file."""
    try:
        reader = PdfReader(uploaded_file)
        pages_text = []
        for index, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages_text.append(f"--- Page {index} ---\n{text.strip()}")
        return "\n\n".join(pages_text)
    except Exception as error:
        return f"ERROR_READING_PDF: {error}"


def summarize_document(document_text, language, api_key=None):
    """Summarize an official PDF and explain difficult words in simple language."""
    # Keep text within a safe length for fast responses
    trimmed_text = document_text[:15000]

    prompt = f"""
You are 'Veer Parivar Document Assistant', helping an Indian military family understand an official PDF document.

Reply ONLY in {language} using simple, friendly, easy-to-understand language.

Organize your answer under these 3 clear headings:
1. **Simple Summary** (3 to 5 easy bullet points explaining what this document is about)
2. **Key Details & Action Steps** (eligibility, deadlines, required documents, or what the family should do next — write "Not mentioned in document" if missing)
3. **Difficult Terms Explained Simply** (pick any complex, legal, or military/government terms in the text and explain them in 1 simple sentence each)

Document text:
{trimmed_text}
"""
    return call_gemini(prompt, api_key)
