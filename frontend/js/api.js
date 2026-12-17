const API_URL = "http://127.0.0.1:8000";

export async function authRequest(mode, username, password) {
    const endpoint = mode === "register" ? "/auth/register" : "/auth/login";
    const response = await fetch(`${API_URL}${endpoint}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username, password }),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.detail || "Ошибка авторизации");
    }
    return data;
}

export async function createSession(token) {
    const response = await fetch(`${API_URL}/chat/session`, {
        method: "POST",
        headers: { "Authorization": `Bearer ${token}` },
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.detail || "Не удалось создать сессию");
    }
    return data;
}

export async function sendChatMessage(token, sessionId, text) {
    const response = await fetch(`${API_URL}/chat/message`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
            "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({ session_id: Number(sessionId), text }),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.detail || "Ошибка при отправке сообщения");
    }
    return data;
}

export async function getChatHistory(token, sessionId) {
    const response = await fetch(`${API_URL}/chat/history/${sessionId}`, {
        headers: { "Authorization": `Bearer ${token}` },
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.detail || "Не удалось загрузить историю");
    }
    return data;
}
