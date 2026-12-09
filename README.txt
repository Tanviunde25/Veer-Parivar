============================================================
VEER PARIVAR - AI-POWERED SUPPORT FOR MILITARY FAMILIES
============================================================

1. ABOUT THE PROJECT
--------------------
Veer Parivar is a beginner-friendly web application built to help
Indian military families (serving personnel families, ex-servicemen,
and Veer Naris) find important support and information in one place.


2. MAIN FEATURES
----------------
1) Home Dashboard
   - Clean overview with live counts from the SQLite database
   - Quick navigation buttons to every service

2) Multilingual AI Chatbot (English, Hindi, Marathi)
   - Powered by Google Gemini API (gemini-3.5-flash-lite)
   - Answers questions in simple, easy-to-understand language
   - Includes one-click sample questions for quick testing

3) Government Schemes
   - Shows welfare schemes such as ECHS, SPARSH, KSB Financial
     Assistance, AWHO, and CSD Smart Card
   - Displays eligibility, required documents, application steps,
     and official links
   - Search by keyword, filter by category, and add new schemes
     directly into the SQLite database

4) Emergency Support & SOS
   - Emergency SOS form that logs alerts with date/time in SQLite
   - Important 24x7 helpline numbers (112, 108/102, 181/1091,
     Tele-MANAS 14416, 1098, SPARSH, ECHS)
   - Quick emergency guidance tabs (Medical, Safety, Documents Lost)

5) Education & Scholarships
   - Details for scholarships like PMSS, KSB Education Grant, AWES,
     and Sainik School / RMS fee concessions
   - Free study portals (ePathshala, SWAYAM, NSP, DIKSHA) and career
     guidance for defence wards

6) AI Document Assistant
   - Upload any text-based PDF circular, notice, or form
   - Extracts text using pypdf and explains it simply in English,
     Hindi, or Marathi

7) Family & Wellness Support
   - Contact details for AWWA, NWWA, AFWWA, Tele-MANAS, and Zila
     Sainik Welfare Offices
   - Emotional wellness tips for families during deployments


3. TECHNOLOGIES USED
--------------------
- Frontend : HTML, CSS, JavaScript
- Backend  : Python (Flask)
- Database : SQLite (sqlite3)
- AI       : Google Gemini API (google-genai)
- PDF Read : pypdf
- Env File : python-dotenv


4. PROJECT FILES
----------------
- app.py                 : Flask server & API routes
- database.py            : SQLite database creation & helper queries
- ai_helper.py           : Gemini AI chatbot & PDF summarizer
- templates/index.html   : Main webpage structure
- static/style.css       : Olive Green & Warm Gold styling + mobile view
- static/script.js       : Frontend JavaScript (fetch calls & UI updates)
- .env                   : Stores GEMINI_API_KEY (keep private!)
- .env.example           : Sample environment file
- requirements.txt       : Python libraries needed
- sainik_sambal.db       : SQLite database file (auto-created)


5. HOW TO INSTALL AND RUN
-------------------------
Step 1: Open a terminal inside this project folder.

Step 2: Install required libraries (if running on a new PC):
    pip install -r requirements.txt

Step 3: Make sure a .env file exists in this folder with your key:
    GEMINI_API_KEY=your_api_key_here

Step 4: Start the server:
    python app.py

Step 5: Open your browser (Chrome / Edge) and visit:
    http://127.0.0.1:5000

To stop the server, press Ctrl + C in the terminal.


6. IMPORTANT SECURITY NOTE
--------------------------
Never upload your .env file or share your GEMINI_API_KEY publicly on
GitHub or in presentation screenshots.
