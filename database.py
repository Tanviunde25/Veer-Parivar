import os
import sqlite3
from datetime import datetime

# Path to the SQLite database file inside the project folder
DB_PATH = os.path.join(os.path.dirname(__file__), "sainik_sambal.db")


def get_connection():
    """Open a connection to the SQLite database and return rows like dictionaries."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create database tables if they do not exist, and add starter data once."""
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Government Schemes table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS schemes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            eligibility TEXT NOT NULL,
            documents TEXT NOT NULL,
            how_to_apply TEXT NOT NULL,
            official_link TEXT NOT NULL
        )
        """
    )

    # 2. Education & Scholarships table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS scholarships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            provider TEXT NOT NULL,
            amount TEXT NOT NULL,
            eligibility TEXT NOT NULL,
            documents TEXT NOT NULL,
            apply_steps TEXT NOT NULL
        )
        """
    )

    # 3. Emergency Contacts table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS emergency_contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_name TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            category TEXT NOT NULL,
            availability TEXT NOT NULL,
            notes TEXT NOT NULL
        )
        """
    )

    # 4. SOS Logs table (stores demo SOS alerts triggered by the user)
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS sos_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_name TEXT NOT NULL,
            location TEXT NOT NULL,
            emergency_type TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )

    # 5. Family & Wellness Resources table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS wellness_resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            organization TEXT NOT NULL,
            support_type TEXT NOT NULL,
            details TEXT NOT NULL,
            contact_info TEXT NOT NULL
        )
        """
    )

    conn.commit()
    seed_sample_data(conn)
    conn.close()


def seed_sample_data(conn):
    """Insert initial helpful data only if the tables are currently empty."""
    cursor = conn.cursor()

    # Seed Government Schemes
    cursor.execute("SELECT COUNT(*) FROM schemes")
    if cursor.fetchone()[0] == 0:
        schemes_data = [
            (
                "Ex-Servicemen Contributory Health Scheme (ECHS)",
                "Healthcare",
                "Provides cashless medical treatment to ex-servicemen pensioners and their eligible dependents through ECHS Polyclinics and empanelled hospitals.",
                "Ex-servicemen drawing pension and their dependents (spouse, eligible children, and dependent parents).",
                "Discharge Book, PPO (Pension Payment Order), Aadhaar Card, PAN Card, Passport-size photos, Bank details.",
                "1. Visit the official ECHS portal (echs.gov.in).\n2. Register online and fill out the ECHS Smart Card application.\n3. Upload documents and pay the one-time contribution.\n4. Track card printing and collect from your regional Station Headquarters.",
                "https://echs.gov.in",
            ),
            (
                "SPARSH (System for Pension Administration Raksha)",
                "Pension",
                "Digital portal for defence pensioners to view pension slips, update life certificate (Jeevan Pramaan), and track pension grievances.",
                "Defence pensioners and family pensioners of Army, Navy, and Air Force.",
                "PPO number, Aadhaar Card, Registered Mobile Number, Bank Account details.",
                "1. Open sparsh.defencepension.gov.in.\n2. Log in using your SPARSH username and password.\n3. Complete Digital Life Certificate (DLC) annually via Jeevan Pramaan or SPARSH.\n4. Use 'Grievance' tab for any pension correction.",
                "https://sparsh.defencepension.gov.in",
            ),
            (
                "Kendriya Sainik Board (KSB) Financial Assistance",
                "Financial Aid",
                "Offers financial grants for penury, daughter's marriage, medical treatment, orphan children, and house repair under the Armed Forces Flag Day Fund (AFFDF).",
                "Ex-Servicemen (usually Havildar/equivalent and below for some grants), widows, and dependents registered with Zila Sainik Board.",
                "ESM Identity Card, Discharge Book, Bank Passbook, Aadhaar Card, Income/Dependency proof, Zila Sainik Welfare Officer recommendation.",
                "1. Register as an ESM/Widow on ksb.gov.in.\n2. Select the required welfare scheme.\n3. Fill the online form and upload scanned documents.\n4. Visit your local Zila Sainik Board for verification.",
                "https://ksb.gov.in",
            ),
            (
                "Army Welfare Housing Organisation (AWHO)",
                "Housing & Welfare",
                "Provides affordable housing units across India on a no-profit no-loss basis for serving and retired Army personnel and widows.",
                "Serving Army personnel, retired Army personnel, and widows of Army personnel.",
                "Service Certificate / Discharge Book, Aadhaar Card, PAN Card, Affidavit of eligibility.",
                "1. Visit awhosena.in to check open housing projects.\n2. Download or apply online for the scheme brochure.\n3. Submit the registration form with booking amount.\n4. Track allotment updates through the AWHO portal.",
                "https://awhosena.in",
            ),
            (
                "Canteen Stores Department (CSD) Smart Card",
                "Housing & Welfare",
                "Allows serving personnel, ex-servicemen, and widows to purchase household goods and groceries at subsidized rates.",
                "Serving armed forces personnel, ex-servicemen, and defence widows.",
                "Discharge Book / Service ID, PPO, Aadhaar Card, PAN Card, Passport photo.",
                "1. Collect CSD Card application form from your nearest Unit Run Canteen (URC) or Zila Sainik Board.\n2. Attach required ID and PPO copies.\n3. Submit at the URC for biometric verification and card issue.",
                "https://csdindia.gov.in",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO schemes (name, category, description, eligibility, documents, how_to_apply, official_link)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            schemes_data,
        )

    # Seed Scholarships
    cursor.execute("SELECT COUNT(*) FROM scholarships")
    if cursor.fetchone()[0] == 0:
        scholarships_data = [
            (
                "Prime Minister's Scholarship Scheme (PMSS)",
                "Kendriya Sainik Board (KSB)",
                "Rs. 2,500/month (Boys) | Rs. 3,000/month (Girls)",
                "Dependent wards and widows of Ex-Servicemen / Ex-Coast Guard personnel pursuing professional degree courses (Engineering, Medical, MBA, BBA, BCA, etc.) with minimum 60% marks in 12th/Diploma.",
                "ESM/Widow I-Card, Bonafide Student Certificate, 12th/Graduation Marksheet, Bank Passbook linked with Aadhaar, PPO/Discharge Book.",
                "1. Register at ksb.gov.in under the PMSS section.\n2. Fill student and bank details carefully.\n3. Upload Bonafide Certificate signed by college.\n4. Submit before the annual deadline and verify through Rajya/Zila Sainik Board.",
            ),
            (
                "KSB Education Grant for Wards of ESM/Widows",
                "Kendriya Sainik Board (AFFDF)",
                "Rs. 1,000/month per child (up to 2 children)",
                "Children of Ex-Servicemen (up to Havildar rank / equivalent) and widows studying from Class 1 to Graduation.",
                "ESM Identity Card, Discharge Book, School/College Fee Receipt & Progress Report, Bank Passbook, Non-receipt certificate.",
                "1. Log in to ksb.gov.in.\n2. Choose 'Financial Assistance for Education of Children'.\n3. Upload school marksheet and ESM documents.\n4. Get verification done via Zila Sainik Board.",
            ),
            (
                "AWES Education Scholarship Scheme",
                "Army Welfare Education Society (AWES)",
                "Varies by course & merit (Merit-cum-Means)",
                "Wards of serving and retired Army personnel studying in Army Public Schools or AWES professional colleges.",
                "Serving/Retired Certificate, Student ID, Previous Year Marksheet, Fee Receipt.",
                "1. Check annual circular at your Army Public School or awesindia.com.\n2. Submit application form to the school/college office.\n3. Attach marksheets and parent service proof.",
            ),
            (
                "Sainik School & Rashtriya Military School Fee Concession",
                "Ministry of Defence / State Governments",
                "Partial to full tuition fee subsidy based on family income & category",
                "Wards of Defence personnel (serving and ex-servicemen) admitted through AISSEE / RMS entrance exams.",
                "AISSEE Scorecard, Service/Discharge Certificate, Income Certificate, Domicile Certificate.",
                "1. Apply for Sainik School admission through exams.nta.ac.in/AISSEE.\n2. After admission, submit Defence Category & Income certificates to the school office for scholarship adjustment.",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO scholarships (title, provider, amount, eligibility, documents, apply_steps)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            scholarships_data,
        )

    # Seed Emergency Contacts
    cursor.execute("SELECT COUNT(*) FROM emergency_contacts")
    if cursor.fetchone()[0] == 0:
        contacts_data = [
            ("National Emergency Number (Police / Fire / Ambulance)", "112", "General Emergency", "24x7", "Works across all states in India even without mobile balance."),
            ("Medical Ambulance Helpline", "108 / 102", "Medical", "24x7", "Emergency ambulance and maternity/medical transport service."),
            ("Women Helpline", "181 / 1091", "Safety & Family", "24x7", "Immediate support for women in distress across India."),
            ("Tele-MANAS Mental Health Helpline", "14416 / 1800-891-4416", "Counselling", "24x7", "Free confidential mental health & emotional counselling by Govt. of India."),
            ("Child Helpline", "1098", "Safety & Family", "24x7", "Emergency assistance and protection for children."),
            ("SPARSH / Defence Pension Toll-Free Helpline", "1800-180-5325", "Defence Support", "Working Hours", "For defence pension queries and SPARSH portal assistance."),
            ("ECHS Central Helpline", "1800-114-115", "Medical", "Working Hours", "For ECHS medical card and empanelled hospital support."),
        ]
        cursor.executemany(
            """
            INSERT INTO emergency_contacts (service_name, phone_number, category, availability, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            contacts_data,
        )

    # Seed Family & Wellness Resources
    cursor.execute("SELECT COUNT(*) FROM wellness_resources")
    if cursor.fetchone()[0] == 0:
        wellness_data = [
            (
                "AWWA (Army Wives Welfare Association)",
                "Indian Army",
                "Family & Vocational Support",
                "Provides emotional support networks, vocational training, Asha schools for differently-abled children, and Veer Nari assistance at Army stations.",
                "Contact your nearest Station Headquarters / Army Family Welfare Centre (awa.org.in / indianarmy.nic.in).",
            ),
            (
                "NWWA (Naval Wives Welfare Association)",
                "Indian Navy",
                "Family & Community Support",
                "Supports naval families during ship deployments with community events, skill workshops, healthcare camps, and counselling.",
                "Contact nearest Naval Command Welfare Centre (nwwa.in).",
            ),
            (
                "AFWWA (Air Force Wives Welfare Association)",
                "Indian Air Force",
                "Family & Education Support",
                "Runs welfare centres, Sangini groups, education aid, and family counselling at Air Force Stations.",
                "Contact nearest Air Force Station Welfare Office (afwwa.org.in).",
            ),
            (
                "Tele-MANAS (National Tele Mental Health Programme)",
                "Ministry of Health & Family Welfare",
                "24x7 Free Counselling",
                "Confidential phone counselling in 20+ Indian languages for stress, anxiety, loneliness during deployment, or grief.",
                "Call 14416 or 1800-891-4416 anytime (24x7).",
            ),
            (
                "Zila Sainik Welfare Office (ZSWO)",
                "Department of Ex-Servicemen Welfare",
                "Local District Helpdesk",
                "Your closest district-level government office for ESM registration, widow pension help, and local welfare grants.",
                "Find your district office via ksb.gov.in.",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO wellness_resources (title, organization, support_type, details, contact_info)
            VALUES (?, ?, ?, ?, ?)
            """,
            wellness_data,
        )

    conn.commit()


# ---------------------------------------------------------
# SIMPLE QUERY FUNCTIONS USED BY THE WEBSITE
# ---------------------------------------------------------
def get_all_schemes(category="All", search_text=""):
    """Fetch schemes filtered by category and search keyword."""
    conn = get_connection()
    query = "SELECT * FROM schemes WHERE 1=1"
    params = []

    if category != "All":
        query += " AND category = ?"
        params.append(category)

    if search_text.strip():
        query += " AND (name LIKE ? OR description LIKE ? OR eligibility LIKE ?)"
        like_term = f"%{search_text.strip()}%"
        params.extend([like_term, like_term, like_term])

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def add_scheme(name, category, description, eligibility, documents, how_to_apply, official_link):
    """Save a new scheme into the SQLite database."""
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO schemes (name, category, description, eligibility, documents, how_to_apply, official_link)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (name, category, description, eligibility, documents, how_to_apply, official_link),
    )
    conn.commit()
    conn.close()


def get_all_scholarships():
    """Fetch all scholarships from SQLite."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM scholarships").fetchall()
    conn.close()
    return rows


def get_emergency_contacts():
    """Fetch all emergency contacts from SQLite."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM emergency_contacts").fetchall()
    conn.close()
    return rows


def log_sos_alert(user_name, location, emergency_type):
    """Record an SOS alert in SQLite with the current date and time."""
    conn = get_connection()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute(
        """
        INSERT INTO sos_logs (user_name, location, emergency_type, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (user_name, location, emergency_type, timestamp),
    )
    conn.commit()
    conn.close()
    return timestamp


def get_sos_logs(limit=5):
    """Return the most recent SOS alert logs."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM sos_logs ORDER BY id DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return rows


def get_wellness_resources():
    """Fetch all family & wellness resources from SQLite."""
    conn = get_connection()
    rows = conn.execute("SELECT * FROM wellness_resources").fetchall()
    conn.close()
    return rows


def get_dashboard_counts():
    """Return simple counts for the Home Dashboard summary cards."""
    conn = get_connection()
    counts = {
        "schemes": conn.execute("SELECT COUNT(*) FROM schemes").fetchone()[0],
        "scholarships": conn.execute("SELECT COUNT(*) FROM scholarships").fetchone()[0],
        "contacts": conn.execute("SELECT COUNT(*) FROM emergency_contacts").fetchone()[0],
        "wellness": conn.execute("SELECT COUNT(*) FROM wellness_resources").fetchone()[0],
    }
    conn.close()
    return counts
