const chatBox = document.getElementById("chatBox");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const resetBtn = document.getElementById("resetBtn");

function addMessage(text, sender) {
    const div = document.createElement("div");
    div.classList.add("message", sender);
    div.textContent = text;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
    return div;
}

async function sendMessage() {
    const message = userInput.value.trim();
    if (!message) return;

    addMessage(message, "user");
    userInput.value = "";

    const botDiv = addMessage("", "bot");

    try {
        const response = await fetch("/chat/stream", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message })
        });

        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            const chunk = decoder.decode(value);
            botDiv.textContent += chunk;
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    } catch (error) {
        botDiv.textContent = "Erreur de connexion. Réessaie.";
    }
}

sendBtn.addEventListener("click", sendMessage);

userInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendMessage();
});

resetBtn.addEventListener("click", async () => {
    await fetch("/reset", { method: "POST" });
    chatBox.innerHTML = `<div class="message bot">Salut ! Je suis FitCoach 💪 Dis-moi ton prénom, ton âge, ton poids, ta taille, ton objectif (perte de poids, prise de muscle ou endurance) et ton niveau (débutant, intermédiaire, avancé) pour commencer !</div>`;
});