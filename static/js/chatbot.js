const chatForm = document.getElementById("chatForm");

const messageInput = document.getElementById("messageInput");

const chatMessages = document.getElementById("chatMessages");

const typingIndicator = document.getElementById("typingIndicator");

const sendButton = document.getElementById("sendButton");

const clearButton = document.getElementById("clearChat");

let isSending = false;


function addMessage(message, sender) {

    const messageDiv = document.createElement("div");

    messageDiv.className = `message ${sender}-message`;

    const bubble = document.createElement("div");

    bubble.className = "bubble";

    bubble.textContent = message;

    messageDiv.appendChild(bubble);

    chatMessages.appendChild(messageDiv);

    chatMessages.scrollTop = chatMessages.scrollHeight;

}


async function sendMessage(message) {

    message = message.trim();

    if (!message || isSending || message.length > 500) {

        return;

    }

    isSending = true;

    addMessage(message, "user");

    messageInput.value = "";

    typingIndicator.hidden = false;

    sendButton.disabled = true;

    clearButton.disabled = true;

    try {

        const response = await fetch(

            chatForm.dataset.api,

            {

                method: "POST",

                headers: {

                    "Content-Type": "application/json"

                },

                body: JSON.stringify({

                    message: message

                })

            }

        );

        if (response.redirected) {

            window.location.href = response.url;

            return;

        }

        if (!response.ok) {

            throw new Error("Server error");

        }

        const data = await response.json();

        addMessage(data.reply, "bot");

    } catch (error) {

        addMessage(

            "Unable to connect to the assistant. Please check whether the Flask server is running.",

            "bot"

        );

    } finally {

        typingIndicator.hidden = true;

        sendButton.disabled = false;

        clearButton.disabled = false;

        isSending = false;

        messageInput.focus();

    }

}


chatForm.addEventListener("submit", function (event) {

    event.preventDefault();

    sendMessage(messageInput.value);

});


document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", function () {

        sendMessage(button.textContent);

    });

});


clearButton.addEventListener("click", function () {

    if (isSending) {

        return;

    }

    chatMessages.replaceChildren();

    addMessage(

        "Hello! I am your LifeLink AI Assistant. How can I help you today?",

        "bot"

    );

});