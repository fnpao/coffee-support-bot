const messagesList = document.getElementById("chatMessages");
const typingStatus = document.getElementById("typingStatus");
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");

export function addMessageToChat(sender, text) {
    const msgDiv = document.createElement("div");
    msgDiv.classList.add("message", sender);
    msgDiv.textContent = text;
    messagesList.appendChild(msgDiv);
    messagesList.scrollTop = messagesList.scrollHeight;
}

export function clearChatWindow() {
    messagesList.innerHTML = "";
}

export function setBotTyping(isTyping) {
    messageInput.disabled = isTyping;
    sendBtn.disabled = isTyping;
    if (isTyping) {
        typingStatus.classList.remove("hidden");
    } else {
        typingStatus.classList.add("hidden");
        messageInput.focus();
    }
}
