const wrapper = document.getElementById("chatWrapper");
const chatBox = document.getElementById("chatBox");
const messageInput = document.getElementById("messageInput");
const title = document.getElementById("title");
const inputArea = document.getElementById("inputArea");
const fileInput = document.getElementById("fileInput");
const sendBtn = document.getElementById("sendBtn");

let firstMessage = true;

// ENTER envia mensagem
messageInput.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
    
});

// Clique no botão enviar
sendBtn.addEventListener("click", sendMessage);

// Quando escolher um PDF
fileInput.addEventListener("change", async function () {
    const file = fileInput.files[0];

    if (!file) return;

    // Verifica se é PDF
    if (file.type !== "application/pdf") {
        addMessage("Por favor, selecione apenas arquivos PDF.", "bot-message");
        fileInput.value = "";
        return;
    }

    activateChatLayout();

    // Mostra que o usuário anexou
    addMessage(`📎 PDF anexado: ${file.name}`, "user-message");

    const formData = new FormData();
    formData.append("file", file);

    // Mensagem temporária
    const loadingMsg = addMessage("Processando PDF... ⏳", "bot-message");

    try {
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        // Remove a mensagem de loading
        loadingMsg.remove();

        if (!response.ok) {
            addMessage(data.status || "Erro ao processar o PDF.", "bot-message");
            return;
        }

        addMessage(data.status, "bot-message");

    } catch (error) {
        loadingMsg.remove();
        addMessage("Erro ao enviar o PDF para o servidor.", "bot-message");
        console.error("Erro no upload:", error);
    }

    // Permite selecionar o mesmo arquivo novamente depois
    fileInput.value = "";
});

// Enviar pergunta
async function sendMessage() {
    const text = messageInput.value.trim();
    if (!text) return;

    activateChatLayout();

    // Mostra a mensagem do usuário
    addMessage(text, "user-message");
    messageInput.value = "";

    // Mensagem temporária do bot
    const loadingMsg = addMessage("Pensando... 🤖", "bot-message");

    try {
        const response = await fetch("/question", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                question: text
            })
        });

        const data = await response.json();

        // Remove a mensagem temporária
        loadingMsg.remove();

        if (!response.ok) {
            addMessage(data.resposta || "Erro ao processar a pergunta.", "bot-message");
            return;
        }

        addMessage(data.resposta, "bot-message");

    } catch (error) {
        loadingMsg.remove();
        addMessage("Erro ao conectar com o servidor.", "bot-message");
        console.error("Erro ao enviar pergunta:", error);
    }
}

// Ativa layout do chat após primeira interação
function activateChatLayout() {
    if (firstMessage) {
        wrapper.classList.add("active");
        inputArea.classList.remove("centered");
        inputArea.classList.add("bottom");
        title.style.display = "none";
        firstMessage = false;
    }
}

// Adiciona mensagem no chat
function addMessage(text, type) {
    const msg = document.createElement("div");
    msg.classList.add("message", type);
    msg.innerText = text;
    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight;
    return msg;
}
