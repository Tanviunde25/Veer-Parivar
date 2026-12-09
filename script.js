// Store chat conversation history in browser memory
let chatHistory = [];

// Load initial data when webpage opens
document.addEventListener("DOMContentLoaded", () => {
    loadDashboardCounts();
    loadSchemes();
    loadEmergencyData();
    loadScholarships();
    loadWellness();
});

// Helper: Escape HTML so user/database text displays safely
function escapeHtml(text) {
    if (!text) return "";
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

// Helper: Format simple **bold** markdown from Gemini responses nicely
function formatSimpleMarkdown(text) {
    let safe = escapeHtml(text);
    safe = safe.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");
    return safe;
}

// ---------------------------------------------------------
// 1. NAVIGATION & MOBILE SIDEBAR
// ---------------------------------------------------------
function showSection(sectionName) {
    document.querySelectorAll(".page-section").forEach((sec) => {
        sec.classList.remove("active");
    });
    document.querySelectorAll(".nav-btn").forEach((btn) => {
        btn.classList.remove("active");
    });

    const targetSection = document.getElementById(`section-${sectionName}`);
    const targetBtn = document.querySelector(`.nav-btn[data-section="${sectionName}"]`);
    if (targetSection) targetSection.classList.add("active");
    if (targetBtn) targetBtn.classList.add("active");

    // Close sidebar on mobile after clicking
    document.getElementById("sidebar").classList.remove("open");
}

function toggleSidebar() {
    document.getElementById("sidebar").classList.toggle("open");
}

// ---------------------------------------------------------
// 2. HOME DASHBOARD COUNTS
// ---------------------------------------------------------
async function loadDashboardCounts() {
    try {
        const res = await fetch("/api/dashboard");
        const data = await res.json();
        document.getElementById("stat-schemes").textContent = data.schemes;
        document.getElementById("stat-scholarships").textContent = data.scholarships;
        document.getElementById("stat-contacts").textContent = data.contacts;
        document.getElementById("stat-wellness").textContent = data.wellness;
    } catch (err) {
        console.error("Failed to load dashboard counts:", err);
    }
}

// ---------------------------------------------------------
// 3. AI CHATBOT
// ---------------------------------------------------------
function addChatBubble(role, text) {
    const chatBox = document.getElementById("chat-box");
    const msgDiv = document.createElement("div");
    msgDiv.className = `chat-msg ${role}`;

    const label = role === "user" ? "You" : "Veer Parivar AI";
    msgDiv.innerHTML = `<strong>${label}:</strong> ${formatSimpleMarkdown(text)}`;
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
    return msgDiv;
}

function sendSampleQuestion(questionText) {
    document.getElementById("chat-input").value = questionText;
    sendChatMessage(new Event("submit"));
}

async function sendChatMessage(event) {
    event.preventDefault();
    const input = document.getElementById("chat-input");
    const sendBtn = document.getElementById("chat-send-btn");
    const language = document.getElementById("chat-language").value;
    const question = input.value.trim();

    if (!question) return;

    addChatBubble("user", question);
    chatHistory.push({ role: "user", content: question });
    input.value = "";
    sendBtn.disabled = true;
    sendBtn.textContent = "Thinking...";

    const loadingBubble = addChatBubble("assistant", "Thinking...");

    try {
        const res = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                question: question,
                language: language,
                history: chatHistory,
            }),
        });
        const data = await res.json();
        const reply = data.reply || data.error || "Something went wrong.";

        loadingBubble.innerHTML = `<strong>Veer Parivar AI:</strong> ${formatSimpleMarkdown(reply)}`;
        chatHistory.push({ role: "assistant", content: reply });
    } catch (err) {
        loadingBubble.innerHTML = "<strong>Veer Parivar AI:</strong> Could not reach the server. Please check if Python Flask is running.";
    } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Send";
    }
}

function clearChat() {
    chatHistory = [];
    document.getElementById("chat-box").innerHTML = `
        <div class="chat-msg assistant">
            <strong>Veer Parivar AI:</strong> Chat cleared! Ask any question in English, Hindi, or Marathi.
        </div>
    `;
}

// ---------------------------------------------------------
// 4. GOVERNMENT SCHEMES
// ---------------------------------------------------------
async function loadSchemes() {
    const search = document.getElementById("scheme-search").value;
    const category = document.getElementById("scheme-category").value;
    const container = document.getElementById("schemes-list");

    const url = `/api/schemes?category=${encodeURIComponent(category)}&search=${encodeURIComponent(search)}`;
    const res = await fetch(url);
    const schemes = await res.json();

    if (schemes.length === 0) {
        container.innerHTML = `<p class="notice-banner">No matching schemes found. Try clearing your search filter.</p>`;
        return;
    }

    container.innerHTML = schemes
        .map(
            (s) => `
            <div class="info-card">
                <h3>📌 ${escapeHtml(s.name)} <small style="color:#D97706;">[${escapeHtml(s.category)}]</small></h3>
                <p>${escapeHtml(s.description)}</p>
                <p><strong>✅ Eligibility:</strong> ${escapeHtml(s.eligibility)}</p>
                <p><strong>📄 Required Documents:</strong> ${escapeHtml(s.documents)}</p>
                <div class="scheme-steps"><strong>📝 How to Apply:</strong>\n${escapeHtml(s.how_to_apply)}</div>
                <p>🔗 <strong>Official Portal:</strong> <a href="${escapeHtml(s.official_link)}" target="_blank">${escapeHtml(s.official_link)}</a></p>
            </div>
        `
        )
        .join("");
}

async function submitNewScheme(event) {
    event.preventDefault();
    const statusEl = document.getElementById("add-scheme-status");

    const payload = {
        name: document.getElementById("new-scheme-name").value,
        category: document.getElementById("new-scheme-category").value,
        description: document.getElementById("new-scheme-desc").value,
        eligibility: document.getElementById("new-scheme-elig").value,
        documents: document.getElementById("new-scheme-docs").value,
        how_to_apply: document.getElementById("new-scheme-steps").value,
        official_link: document.getElementById("new-scheme-link").value,
    };

    const res = await fetch("/api/schemes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (res.ok) {
        statusEl.textContent = data.message;
        document.getElementById("add-scheme-form").reset();
        loadSchemes();
        loadDashboardCounts();
    } else {
        statusEl.textContent = data.error;
    }
}

// ---------------------------------------------------------
// 5. EMERGENCY SUPPORT & SOS
// ---------------------------------------------------------
async function loadEmergencyData() {
    const res = await fetch("/api/emergency");
    const data = await res.json();

    const contactsGrid = document.getElementById("emergency-contacts-grid");
    contactsGrid.innerHTML = data.contacts
        .map(
            (c) => `
            <div class="sos-card">
                <strong>${escapeHtml(c.service_name)}</strong>
                <div class="sos-number">📞 ${escapeHtml(c.phone_number)}</div>
                <small><b>Category:</b> ${escapeHtml(c.category)} | <b>Hours:</b> ${escapeHtml(c.availability)}</small><br />
                <small>${escapeHtml(c.notes)}</small>
            </div>
        `
        )
        .join("");

    const logsBox = document.getElementById("sos-logs-list");
    if (data.logs.length === 0) {
        logsBox.innerHTML = "<p class='small-label'>No SOS alerts logged yet.</p>";
    } else {
        logsBox.innerHTML = data.logs
            .map(
                (log) =>
                    `<p class="small-label">🕒 ${escapeHtml(log.created_at)} | <strong>${escapeHtml(log.user_name)}</strong> (${escapeHtml(log.location)}) — ${escapeHtml(log.emergency_type)}</p>`
            )
            .join("");
    }
}

async function sendSOS(event) {
    event.preventDefault();
    const payload = {
        user_name: document.getElementById("sos-name").value,
        location: document.getElementById("sos-location").value,
        emergency_type: document.getElementById("sos-type").value,
    };

    const res = await fetch("/api/sos", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    const data = await res.json();

    const resultDiv = document.getElementById("sos-result");
    if (res.ok) {
        resultDiv.innerHTML = `
            <div class="sos-alert-box">
                <strong>🚨 SOS ALERT RECORDED (${escapeHtml(data.timestamp)})</strong><br />
                Name: ${escapeHtml(data.user_name)} | Location: ${escapeHtml(data.location)}<br />
                Type: ${escapeHtml(data.emergency_type)}<br />
                <strong>Please dial 112 or 108 immediately!</strong>
            </div>
        `;
        document.getElementById("sos-form").reset();
        loadEmergencyData();
    } else {
        resultDiv.innerHTML = `<p class="error-msg">${escapeHtml(data.error)}</p>`;
    }
}

function showGuideTab(tabName, buttonEl) {
    document.querySelectorAll(".guide-tab").forEach((t) => t.classList.remove("active"));
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.getElementById(`guide-${tabName}`).classList.add("active");
    buttonEl.classList.add("active");
}

// ---------------------------------------------------------
// 6. EDUCATION & SCHOLARSHIPS
// ---------------------------------------------------------
async function loadScholarships() {
    const res = await fetch("/api/scholarships");
    const items = await res.json();

    document.getElementById("scholarships-list").innerHTML = items
        .map(
            (item) => `
            <div class="info-card">
                <h3>🎓 ${escapeHtml(item.title)} <small style="color:#D97706;">(${escapeHtml(item.amount)})</small></h3>
                <p><strong>🏢 Provider:</strong> ${escapeHtml(item.provider)}</p>
                <p><strong>✅ Eligibility:</strong> ${escapeHtml(item.eligibility)}</p>
                <p><strong>📄 Required Documents:</strong> ${escapeHtml(item.documents)}</p>
                <div class="scheme-steps"><strong>📝 How to Apply:</strong>\n${escapeHtml(item.apply_steps)}</div>
            </div>
        `
        )
        .join("");
}

// ---------------------------------------------------------
// 7. PDF DOCUMENT ASSISTANT
// ---------------------------------------------------------
async function summarizePDF(event) {
    event.preventDefault();
    const fileInput = document.getElementById("pdf-file");
    const language = document.getElementById("pdf-language").value;
    const submitBtn = document.getElementById("pdf-submit-btn");
    const resultArea = document.getElementById("pdf-result-area");
    const errorEl = document.getElementById("pdf-error-msg");

    errorEl.textContent = "";
    resultArea.classList.add("hidden");

    if (!fileInput.files.length) {
        errorEl.textContent = "Please select a PDF file first.";
        return;
    }

    const formData = new FormData();
    formData.append("pdf", fileInput.files[0]);
    formData.append("language", language);

    submitBtn.disabled = true;
    submitBtn.textContent = "Summarizing...";

    try {
        const res = await fetch("/api/summarize", {
            method: "POST",
            body: formData,
        });
        const data = await res.json();

        if (!res.ok) {
            errorEl.textContent = data.error || "Failed to summarize PDF.";
            return;
        }

        document.getElementById("pdf-preview-text").textContent = data.preview;
        document.getElementById("pdf-summary-output").innerHTML = formatSimpleMarkdown(data.summary);
        resultArea.classList.remove("hidden");
    } catch (err) {
        errorEl.textContent = "Could not connect to server.";
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "✨ Summarize & Explain Simply";
    }
}

// ---------------------------------------------------------
// 8. FAMILY & WELLNESS
// ---------------------------------------------------------
async function loadWellness() {
    const res = await fetch("/api/wellness");
    const items = await res.json();

    document.getElementById("wellness-list").innerHTML = items
        .map(
            (w) => `
            <div class="info-card">
                <h3>${escapeHtml(w.title)} <small style="color:#475569;">— ${escapeHtml(w.organization)}</small></h3>
                <p><strong>Support Type:</strong> ${escapeHtml(w.support_type)}</p>
                <p>${escapeHtml(w.details)}</p>
                <p><strong>📞 Contact / Access:</strong> ${escapeHtml(w.contact_info)}</p>
            </div>
        `
        )
        .join("");
}
