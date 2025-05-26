// Simple chatbot functionality
document.addEventListener('DOMContentLoaded', function() {
    // Get chatbot elements
    const chatbotWidget = document.getElementById('chatbot-widget');
    const openChatbotBtn = document.getElementById('open-chatbot');
    const closeChatbotBtn = document.getElementById('close-chatbot');
    const chatMessages = document.getElementById('chat-messages');
    const chatInput = document.getElementById('chat-input');
    const sendChatBtn = document.getElementById('send-chat');
    
    // Check if chatbot elements exist
    if (!chatbotWidget || !openChatbotBtn || !closeChatbotBtn || !chatMessages || !chatInput || !sendChatBtn) {
        return;
    }
    
    // Toggle chatbot visibility
    openChatbotBtn.addEventListener('click', function() {
        chatbotWidget.style.display = 'block';
        openChatbotBtn.style.display = 'none';
        chatInput.focus();
    });
    
    closeChatbotBtn.addEventListener('click', function() {
        chatbotWidget.style.display = 'none';
        openChatbotBtn.style.display = 'block';
    });
    
    // Send message function
    function sendMessage() {
        const message = chatInput.value.trim();
        if (!message) return;
        
        // Add user message to chat
        addMessage(message, 'user');
        
        // Clear input
        chatInput.value = '';
        
        // Show typing indicator
        const typingIndicator = document.createElement('div');
        typingIndicator.className = 'message bot typing';
        typingIndicator.innerHTML = '<p><span class="typing-indicator">Typing<span>.</span><span>.</span><span>.</span></span></p>';
        chatMessages.appendChild(typingIndicator);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        // Send message to server
        fetch('/api/chatbot', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ message })
        })
        .then(response => response.json())
        .then(data => {
            // Remove typing indicator
            if (typingIndicator) {
                chatMessages.removeChild(typingIndicator);
            }
            
            // Add bot response
            addMessage(data.response, 'bot');
        })
        .catch(error => {
            // Remove typing indicator
            if (typingIndicator) {
                chatMessages.removeChild(typingIndicator);
            }
            
            // Add error message
            addMessage('Sorry, I encountered an error. Please try again.', 'bot');
            console.error('Chatbot error:', error);
        });
    }
    
    // Add message to chat
    function addMessage(text, sender) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        messageDiv.innerHTML = `<p>${text}</p>`;
        chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
    
    // Send button click event
    sendChatBtn.addEventListener('click', sendMessage);
    
    // Enter key to send message
    chatInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
            sendMessage();
        }
    });
    
    // Add some initial quick response options
    setTimeout(() => {
        const quickResponses = [
            'How do I apply for a learning license?',
            'What documents are required?',
            'How much are the fees?',
            'How do I check my application status?'
        ];
        
        const quickResponsesDiv = document.createElement('div');
        quickResponsesDiv.className = 'quick-responses';
        quickResponsesDiv.innerHTML = '<p>You can ask me questions like:</p>';
        
        const buttonContainer = document.createElement('div');
        buttonContainer.className = 'd-flex flex-wrap gap-2 mt-2';
        
        quickResponses.forEach(response => {
            const button = document.createElement('button');
            button.className = 'btn btn-sm btn-outline-primary';
            button.textContent = response;
            button.addEventListener('click', function() {
                chatInput.value = response;
                sendMessage();
            });
            buttonContainer.appendChild(button);
        });
        
        quickResponsesDiv.appendChild(buttonContainer);
        chatMessages.appendChild(quickResponsesDiv);
    }, 1000);
});
