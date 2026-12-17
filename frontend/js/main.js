import { authRequest, createSession, sendChatMessage, getChatHistory } from "./api.js";
import { addMessageToChat, clearChatWindow, setBotTyping } from "./ui.js";

const authSection = document.getElementById("authSection");
const chatSection = document.getElementById("chatSection");
const authForm = document.getElementById("authForm");
const authError = document.getElementById("authError");

const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatError = document.getElementById("chatError");
const clearBtn = document.getElementById("clearBtn");
const logoutBtn = document.getElementById("logoutBtn");
const quickPrompts = document.getElementById("quickPrompts");

let isWaiting = false;

// Вспомогательная функция для ключа сессии конкретного пользователя
function getUserSessionKey() {
    const username = localStorage.getItem("username") || "default";
    return `session_id_${username}`;
}

async function startSessionAndLoadHistory() {
    const token = localStorage.getItem("token");
    if (!token) return;

    authSection.classList.add("hidden");
    chatSection.classList.remove("hidden");
    logoutBtn.classList.remove("hidden");
    clearChatWindow();

    const sessionKey = getUserSessionKey();

    try {
        let sessionId = localStorage.getItem(sessionKey);
        if (!sessionId) {
            const session = await createSession(token);
            sessionId = session.id;
            localStorage.setItem(sessionKey, sessionId);
        }

        const history = await getChatHistory(token, sessionId);
        if (history.length === 0) {
            addMessageToChat("bot", "Привет! Я бот кофейни «CoffeeSupport». Спросите меня о меню, адресе или акциях!");
        } else {
            history.forEach((m) => addMessageToChat(m.sender, m.text));
        }
    } catch (err) {
        localStorage.removeItem(sessionKey);
        const session = await createSession(token);
        localStorage.setItem(sessionKey, session.id);
        addMessageToChat("bot", "Привет! Я бот кофейни «CoffeeSupport». Чем помочь?");
    }
}

authForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    authError.textContent = "";
    const mode = e.submitter?.dataset.mode || "login";
    const username = document.getElementById("usernameInput").value.trim();
    const password = document.getElementById("passwordInput").value.trim();

    try {
        const data = await authRequest(mode, username, password);
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("username", username);
        await startSessionAndLoadHistory();
    } catch (err) {
        authError.textContent = err.message;
    }
});

async function handleSendText(text) {
    if (isWaiting) return;
    chatError.textContent = "";

    const trimmed = text.trim();
    if (!trimmed) {
        chatError.textContent = "Введите сообщение!";
        return;
    }

    const token = localStorage.getItem("token");
    const sessionId = localStorage.getItem(getUserSessionKey());

    addMessageToChat("user", trimmed);
    messageInput.value = "";
    isWaiting = true;
    setBotTyping(true);

    try {
        const res = await sendChatMessage(token, sessionId, trimmed);
        setTimeout(() => {
            addMessageToChat("bot", res.bot_message.text);
            setBotTyping(false);
            isWaiting = false;
        }, 700);
    } catch (err) {
        setBotTyping(false);
        isWaiting = false;
        chatError.textContent = err.message;
    }
}

chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    handleSendText(messageInput.value);
});

quickPrompts.addEventListener("click", (e) => {
    if (e.target.classList.contains("chip")) {
        handleSendText(e.target.textContent);
    }
});

clearBtn.addEventListener("click", async () => {
    const token = localStorage.getItem("token");
    if (!token || isWaiting) return;
    try {
        const newSession = await createSession(token);
        localStorage.setItem(getUserSessionKey(), newSession.id);
        clearChatWindow();
        addMessageToChat("bot", "История очищена! Начнём новый диалог.");
    } catch (err) {
        chatError.textContent = err.message;
    }
});

logoutBtn.addEventListener("click", () => {
    // Удаляем только токен и текущий логин, а ID сессии остаётся привязанным к логину
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    chatSection.classList.add("hidden");
    logoutBtn.classList.add("hidden");
    authSection.classList.remove("hidden");
    authForm.reset();
});

if (localStorage.getItem("token")) {
    startSessionAndLoadHistory();
}
