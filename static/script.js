/**
 * Chatbot Frontend JavaScript
 * Handles UI interactions and API communication
 */

// ========== Configuration ==========
const API_BASE = '/api';
const AUTO_SCROLL = true;
let currentSessionId = null;
let messageCount = 0;
let startTime = null;

// ========== Settings ==========
const settings = {
    autoScroll: true,
    showTimestamps: true,
    showIntents: true,
    autoRefresh: 0
};

// ========== Element References ==========
const elements = {
    chatDisplay: document.getElementById('chatDisplay'),
    userInput: document.getElementById('userInput'),
    sendBtn: document.getElementById('sendBtn'),
    clearBtn: document.getElementById('clearBtn'),
    endBtn: document.getElementById('endBtn'),
    startBtn: document.getElementById('startBtn'),
    charCount: document.getElementById('charCount'),
    sessionId: document.getElementById('sessionId'),
    messageCount: document.getElementById('messageCount'),
    processingTime: document.getElementById('processingTime'),
    status: document.getElementById('status'),
    notification: document.getElementById('notification'),
    loadingSpinner: document.getElementById('loadingSpinner'),
    historyBtn: document.getElementById('historyBtn'),
    settingsBtn: document.getElementById('settingsBtn'),
    copySessionBtn: document.getElementById('copySessionBtn'),
    historyModal: document.getElementById('historyModal'),
    settingsModal: document.getElementById('settingsModal'),
    autoScroll: document.getElementById('autoScroll'),
    showTimestamps: document.getElementById('showTimestamps'),
    showIntents: document.getElementById('showIntents'),
    autoRefresh: document.getElementById('autoRefresh')
};

// ========== Initialization ==========
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    checkHealth();
    loadSettings();
});

function setupEventListeners() {
    // Message input
    elements.userInput.addEventListener('keyup', updateCharCount);
    elements.userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Buttons
    elements.sendBtn.addEventListener('click', sendMessage);
    elements.clearBtn.addEventListener('click', clearChat);
    elements.endBtn.addEventListener('click', endConversation);
    elements.startBtn.addEventListener('click', startConversation);
    elements.historyBtn.addEventListener('click', showHistory);
    elements.settingsBtn.addEventListener('click', showSettings);
    elements.copySessionBtn.addEventListener('click', copySessionId);

    // Modal close buttons
    document.querySelectorAll('.close').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal').classList.remove('show');
        });
    });

    document.querySelectorAll('.close-modal').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.target.closest('.modal').classList.remove('show');
        });
    });

    // Modal close on outside click
    window.addEventListener('click', (event) => {
        if (event.target.classList.contains('modal')) {
            event.target.classList.remove('show');
        }
    });
}

// ========== API Functions ==========
async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            }
        };

        if (data) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(`${API_BASE}${endpoint}`, options);
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || `HTTP ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        showNotification(`Error: ${error.message}`, 'error');
        throw error;
    }
}

async function checkHealth() {
    try {
        const health = await apiCall('/health', 'GET');
        console.log('Chatbot health:', health);
    } catch (error) {
        console.warn('Could not connect to chatbot API');
    }
}

async function startConversation() {
    try {
        showLoading(true);
        const result = await apiCall('/start', 'POST', {
            user_id: `user_${Date.now()}`
        });

        currentSessionId = result.session_id;
        updateSessionInfo();
        messageCount = 0;
        updateMessageCount();
        startTime = Date.now();

        // Clear chat
        elements.chatDisplay.innerHTML = '';
        addWelcomeMessage();

        // Enable buttons
        elements.sendBtn.disabled = false;
        elements.endBtn.disabled = false;
        elements.copySessionBtn.disabled = false;

        updateStatus('active');
        showNotification('Conversation started successfully!', 'success');
        showLoading(false);
    } catch (error) {
        showLoading(false);
    }
}

async function sendMessage() {
    const message = elements.userInput.value.trim();

    if (!message) {
        showNotification('Please enter a message', 'warning');
        return;
    }

    if (!currentSessionId) {
        showNotification('Please start a conversation first', 'warning');
        return;
    }

    try {
        showLoading(true);
        elements.sendBtn.disabled = true;

        // Add user message to display
        addMessage(message, 'user');
        elements.userInput.value = '';
        updateCharCount();

        // Send to API
        const startTime = Date.now();
        const result = await apiCall('/message', 'POST', {
            session_id: currentSessionId,
            message: message
        });

        if (result.success) {
            const processingTime = result.processing_time_ms;
            
            // Add bot response
            addMessage(
                result.bot_response,
                'bot',
                {
                    timestamp: result.timestamp,
                    intent: result.intent,
                    confidence: result.confidence
                }
            );

            messageCount++;
            updateMessageCount();
            updateProcessingTime(processingTime);
        } else {
            showNotification(`Error: ${result.error}`, 'error');
        }

        showLoading(false);
        elements.sendBtn.disabled = false;
        elements.userInput.focus();
    } catch (error) {
        showLoading(false);
        elements.sendBtn.disabled = false;
    }
}

async function endConversation() {
    if (!currentSessionId) return;

    if (!confirm('Are you sure you want to end this conversation?')) {
        return;
    }

    try {
        showLoading(true);
        const result = await apiCall(`/end/${currentSessionId}`, 'POST');

        if (result.success) {
            currentSessionId = null;
            resetChat();
            showNotification('Conversation ended', 'info');
        }

        showLoading(false);
    } catch (error) {
        showLoading(false);
    }
}

async function getConversationHistory() {
    if (!currentSessionId) return null;

    try {
        const result = await apiCall(`/chat/${currentSessionId}`, 'GET');
        return result;
    } catch (error) {
        return null;
    }
}

// ========== UI Functions ==========
function addMessage(content, type = 'bot', metadata = {}) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;

    const contentDiv = document.createElement('div');
    contentDiv.className = 'message-content';
    contentDiv.textContent = content;

    let metaHTML = '';
    if (metadata.timestamp && settings.showTimestamps) {
        const time = new Date(metadata.timestamp).toLocaleTimeString();
        metaHTML += `<div class="message-meta">📅 ${time}</div>`;
    }

    if (metadata.intent && settings.showIntents && type === 'bot') {
        metaHTML += `
            <div class="message-meta">
                Intent: <span class="message-intent">${metadata.intent}</span>
                (${(metadata.confidence * 100).toFixed(0)}%)
            </div>
        `;
    }

    messageDiv.appendChild(contentDiv);
    if (metaHTML) {
        messageDiv.innerHTML += metaHTML;
    }

    elements.chatDisplay.appendChild(messageDiv);

    if (settings.autoScroll) {
        elements.chatDisplay.scrollTop = elements.chatDisplay.scrollHeight;
    }
}

function addWelcomeMessage() {
    elements.chatDisplay.innerHTML = `
        <div class="welcome-message">
            <h2>Welcome to AI Customer Support</h2>
            <p>Conversation started. Ask me anything!</p>
            <div class="welcome-features">
                <div class="feature">
                    <span class="icon">💬</span>
                    <span>Natural Conversation</span>
                </div>
                <div class="feature">
                    <span class="icon">🧠</span>
                    <span>Context Aware</span>
                </div>
                <div class="feature">
                    <span class="icon">⚡</span>
                    <span>Instant Response</span>
                </div>
                <div class="feature">
                    <span class="icon">💾</span>
                    <span>Chat History</span>
                </div>
            </div>
        </div>
    `;
}

function clearChat() {
    if (confirm('Clear chat history?')) {
        elements.chatDisplay.innerHTML = '';
        addWelcomeMessage();
        messageCount = 0;
        updateMessageCount();
        showNotification('Chat cleared', 'info');
    }
}

function resetChat() {
    elements.chatDisplay.innerHTML = '';
    addWelcomeMessage();
    elements.sendBtn.disabled = true;
    elements.endBtn.disabled = true;
    elements.copySessionBtn.disabled = true;
    elements.userInput.value = '';
    messageCount = 0;
    updateSessionInfo();
    updateMessageCount();
    updateStatus('inactive');
}

async function showHistory() {
    const historyContent = document.getElementById('historyContent');

    if (!currentSessionId) {
        historyContent.innerHTML = '<p>No conversation started yet</p>';
        elements.historyModal.classList.add('show');
        return;
    }

    try {
        showLoading(true);
        const data = await getConversationHistory();

        if (data && data.conversation_history) {
            let html = '';
            data.conversation_history.forEach((msg, index) => {
                html += `
                    <div class="history-item">
                        <div class="history-item-label">${index % 2 === 0 ? '👤 User' : '🤖 Bot'}</div>
                        <div class="history-item-content">${escapeHtml(msg.user_input || msg.bot_response)}</div>
                    </div>
                `;
            });

            if (data.statistics) {
                html += `
                    <div style="border-top: 2px solid #e2e8f0; padding-top: 12px; margin-top: 12px;">
                        <strong>Statistics:</strong>
                        <p>Messages: ${data.statistics.message_count || 0}</p>
                        <p>Avg Response Time: ${(data.statistics.average_response_time || 0).toFixed(3)}s</p>
                    </div>
                `;
            }

            historyContent.innerHTML = html;
        } else {
            historyContent.innerHTML = '<p>No history available</p>';
        }

        showLoading(false);
    } catch (error) {
        historyContent.innerHTML = '<p>Error loading history</p>';
        showLoading(false);
    }

    elements.historyModal.classList.add('show');
}

function showSettings() {
    elements.autoScroll.checked = settings.autoScroll;
    elements.showTimestamps.checked = settings.showTimestamps;
    elements.showIntents.checked = settings.showIntents;
    elements.autoRefresh.value = settings.autoRefresh;

    elements.settingsModal.classList.add('show');

    // Save settings button
    const saveBtn = elements.settingsModal.querySelector('.btn-primary');
    saveBtn.onclick = saveSettings;
}

function saveSettings() {
    settings.autoScroll = elements.autoScroll.checked;
    settings.showTimestamps = elements.showTimestamps.checked;
    settings.showIntents = elements.showIntents.checked;
    settings.autoRefresh = parseInt(elements.autoRefresh.value);

    localStorage.setItem('chatbotSettings', JSON.stringify(settings));
    elements.settingsModal.classList.remove('show');
    showNotification('Settings saved!', 'success');
}

function loadSettings() {
    const saved = localStorage.getItem('chatbotSettings');
    if (saved) {
        Object.assign(settings, JSON.parse(saved));
    }
}

function copySessionId() {
    if (!currentSessionId) return;

    navigator.clipboard.writeText(currentSessionId);
    showNotification('Session ID copied!', 'success');
}

// ========== Update Functions ==========
function updateCharCount() {
    const count = elements.userInput.value.length;
    elements.charCount.textContent = `${count}/1000`;
}

function updateSessionInfo() {
    if (currentSessionId) {
        elements.sessionId.textContent = currentSessionId.substring(0, 12) + '...';
    } else {
        elements.sessionId.textContent = 'Not started';
    }
}

function updateMessageCount() {
    elements.messageCount.textContent = messageCount;
}

function updateProcessingTime(time) {
    elements.processingTime.textContent = `${time}ms`;
}

function updateStatus(status) {
    elements.status.textContent = status.toUpperCase();
    elements.status.className = `stat-value status-${status}`;
}

// ========== Notification ==========
function showNotification(message, type = 'info') {
    elements.notification.textContent = message;
    elements.notification.className = `notification ${type} show`;

    setTimeout(() => {
        elements.notification.classList.remove('show');
    }, 4000);
}

// ========== Loading Spinner ==========
function showLoading(show) {
    if (show) {
        elements.loadingSpinner.classList.remove('hidden');
    } else {
        elements.loadingSpinner.classList.add('hidden');
    }
}

// ========== Utility Functions ==========
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// ========== Error Handling ==========
window.addEventListener('error', (event) => {
    console.error('Global error:', event.error);
});

// ========== Cleanup ==========
window.addEventListener('beforeunload', () => {
    if (currentSessionId) {
        // Optional: send end message without waiting
        navigator.sendBeacon(`${API_BASE}/end/${currentSessionId}`, '');
    }
});
