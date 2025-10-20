
document.addEventListener('DOMContentLoaded', function() {
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('send-button');
    const chatHistory = document.getElementById('chat-history');
    const consoleToggle = document.getElementById('console-toggle');
    const consoleContent = document.getElementById('console-content');
    const planOutput = document.getElementById('plan-output');
    const codeOutput = document.getElementById('code-output');

    sendButton.addEventListener('click', sendMessage);
    userInput.addEventListener('keydown', function(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    consoleToggle.addEventListener('click', () => {
        consoleContent.style.display = consoleContent.style.display === 'none' ? 'block' : 'none';
        consoleToggle.textContent = consoleContent.style.display === 'none' ? '+' : '-';
    });

    function sendMessage() {
        const message = userInput.value.trim();
        if (message) {
            appendMessage('user', message);
            userInput.value = '';
            eel.handle_user_message(message);
        }
    }

    function appendMessage(sender, text) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', sender + '-message');
        messageDiv.textContent = text;
        chatHistory.appendChild(messageDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    eel.expose(addBotMessage);
    function addBotMessage(text) {
        appendMessage('bot', text);
    }

    eel.expose(updatePlan);
    function updatePlan(plan) {
        planOutput.textContent = plan;
    }

    eel.expose(updateCode);
    function updateCode(code) {
        codeOutput.textContent = code;
    }
});
