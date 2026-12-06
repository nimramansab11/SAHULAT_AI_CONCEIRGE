
let sessionId = localStorage.getItem("sahulat_session_id");

if (!sessionId) {
    sessionId = crypto.randomUUID();
    localStorage.setItem("sahulat_session_id", sessionId);
}


// PAGE NAVIGATION

function showPage(pageName) {
    document.querySelectorAll(".page-section").forEach(page => {
        page.classList.remove("active");
    });

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
    });

    const target = document.getElementById(pageName);

    if (target) {
        target.classList.add("active");
    }

    const activeLink = document.querySelector(
        `.nav-link[data-page="${pageName}"]`
    );

    if (activeLink) {
        activeLink.classList.add("active");
    }

    const titles = {
        overview: "Good day! Welcome to Sahulat.",
        assistant: "Your AI Concierge",
        services: "Explore our Services",
        bookings: "My Bookings",
        wallet: "Smart Wallet",
        activity: "Agent Activity",
        support: "Help & Support"
    };

    document.getElementById("page-heading").innerHTML =
        titles[pageName] || "Welcome to Sahulat.";

    if (pageName === "assistant") {
        setTimeout(() => {
            document.getElementById("chat-input").focus();
        }, 100);
    }

    if (pageName === "activity") {
        loadActivity();
    }
}


// SIDEBAR NAVIGATION

document.querySelectorAll(".nav-link").forEach(link => {
    link.addEventListener("click", event => {
        event.preventDefault();
        showPage(link.dataset.page);
    });
});


function openAssistant() {
    showPage("assistant");
}


function askService(message) {
    showPage("assistant");

    setTimeout(() => {
        sendMessage(message);
    }, 150);
}


// CHAT ELEMENTS

const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const chatMessages = document.getElementById("chat-messages");


// ADD CHAT MESSAGE

function addMessage(message, sender) {
    const messageDiv = document.createElement("div");

    messageDiv.className =
        sender === "user"
            ? "message user-message"
            : "message assistant-message";

    const safeMessage = document.createElement("div");
    safeMessage.className = "message-bubble";
    safeMessage.textContent = message;

    if (sender === "user") {
        const content = document.createElement("div");
        content.className = "message-content";

        const author = document.createElement("span");
        author.className = "message-author";
        author.textContent = "You";

        content.appendChild(author);
        content.appendChild(safeMessage);
        messageDiv.appendChild(content);

    } else {
        const avatar = document.createElement("div");
        avatar.className = "message-avatar";
        avatar.textContent = "✿";

        const content = document.createElement("div");
        content.className = "message-content";

        const author = document.createElement("span");
        author.className = "message-author";
        author.textContent = "Sahulat Assistant";

        content.appendChild(author);
        content.appendChild(safeMessage);

        messageDiv.appendChild(avatar);
        messageDiv.appendChild(content);
    }

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}


// FORMAT AGENT RESPONSE

function formatResponse(response) {
    if (!response) {
        return "I could not find a response. Please try again.";
    }

    if (typeof response === "string") {
        return response;
    }

    if (response.message) {
        let output = response.message;

        if (response.providers && response.providers.length > 0) {
            output += "\n\nMatching providers:\n";

            response.providers.forEach(item => {
                const provider = item.provider || {};

                output +=
                    `\n• ${provider.provider_name || "Provider"}\n` +
                    `  Service: ${provider.service_name || "N/A"}\n` +
                    `  Rating: ${provider.rating_avg || "N/A"}\n` +
                    `  Verified: ${provider.verified}\n` +
                    `  Price: PKR ${provider.min_price_pkr || 0} - ${provider.max_price_pkr || 0}\n`;

                if (item.available_slots && item.available_slots.length) {
                    output += "  Available slots:\n";

                    item.available_slots.forEach(slot => {
                        output += `  - ${slot.date} at ${slot.slot}\n`;
                    });
                }
            });
        }

        return output;
    }

    return JSON.stringify(response, null, 2);
}


// SEND MESSAGE TO LANGGRAPH BACKEND

async function sendMessage(message) {
    if (!message || !message.trim()) return;

    addMessage(message, "user");

    chatInput.value = "";
    chatInput.disabled = true;

    const loading = document.createElement("div");
    loading.className = "message assistant-message";
    loading.id = "typing-indicator";

    loading.innerHTML = `
        <div class="message-avatar">✿</div>
        <div class="message-content">
            <span class="message-author">Sahulat Assistant</span>
            <div class="message-bubble">Thinking... ✨</div>
        </div>
    `;

    chatMessages.appendChild(loading);
    chatMessages.scrollTop = chatMessages.scrollHeight;

    try {
        const response = await fetch("/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error("Server request failed.");
        }

        const result = data.response || {};

        document.getElementById("typing-indicator")?.remove();

        const answer = data.success
            ? formatResponse(result)
            : (result.message || "Something went wrong. Please try again.");

        addMessage(answer, "assistant");

    } catch (error) {
        document.getElementById("typing-indicator")?.remove();

        addMessage(
            "Unable to connect to Sahulat right now. Please check the backend server and try again.",
            "assistant"
        );

        console.error("Chat error:", error);

    } finally {
        chatInput.disabled = false;
        chatInput.focus();
    }
}


// CHAT FORM SUBMISSION

chatForm.addEventListener("submit", event => {
    event.preventDefault();

    const message = chatInput.value.trim();

    if (message) {
        sendMessage(message);
    }
});


// NEW CHAT

function newChat() {
    sessionId = crypto.randomUUID();

    localStorage.setItem("sahulat_session_id", sessionId);

    chatMessages.innerHTML = "";

    addMessage(
        "Hello! Welcome back to Sahulat. 🌿 How can I help you today?",
        "assistant"
    );
}


// LOAD AGENT ACTIVITY

async function loadActivity() {
    const activityPage = document.getElementById("activity");

    try {
        const response = await fetch("/activity");

        if (!response.ok) {
            throw new Error("Activity endpoint unavailable.");
        }

        const data = await response.json();

        activityPage.innerHTML = `
            <div class="section-heading">
                <div>
                    <span class="eyebrow">SYSTEM TRANSPARENCY</span>
                    <h2>Agent Activity</h2>
                </div>
            </div>

            <div class="activity-list">
                ${data.logs.map(log => `
                    <div class="activity-row">
                        <strong>${escapeHTML(log.component || "System")}</strong>
                        <span>${escapeHTML(log.event || "")}</span>
                        <small>${escapeHTML(log.status || "")}</small>
                        <p>${escapeHTML(log.created_at || "")}</p>
                    </div>
                `).join("")}
            </div>
        `;

    } catch (error) {
        console.log("Activity loading:", error);
    }
}


function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}


// INITIALIZE ICONS

if (window.lucide) {
    lucide.createIcons();
}
