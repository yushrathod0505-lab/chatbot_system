# API Examples - Quick Reference

## Quick Start Example

```bash
# 1. Start a conversation
curl -X POST http://localhost:5000/api/start \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_001"}'

# Response:
# {
#   "success": true,
#   "session_id": "abc123...",
#   "user_id": "user_001",
#   ...
# }

# 2. Send a message (replace abc123 with your session_id)
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc123",
    "message": "What are your business hours?"
  }'

# Response:
# {
#   "success": true,
#   "bot_response": "We're available 24/7...",
#   "intent": "hours",
#   "confidence": 0.95,
#   ...
# }

# 3. Get conversation history
curl -X GET http://localhost:5000/api/chat/abc123

# 4. End conversation
curl -X POST http://localhost:5000/api/end/abc123
```

---

## Complete Workflow Examples

### Example 1: Customer Service FAQ

```bash
# Start session for customer
curl -X POST http://localhost:5000/api/start \
  -H "Content-Type: application/json" \
  -d '{"user_id": "customer_12345"}'

# Save session_id from response: e.g., "session_abc123"

# Ask about pricing
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session_abc123",
    "message": "How much do your services cost?"
  }'

# Ask about contact
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session_abc123",
    "message": "Can you give me your phone number?"
  }'

# Ask about features
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "session_abc123",
    "message": "What features does your product have?"
  }'

# End session
curl -X POST http://localhost:5000/api/end/session_abc123
```

**Expected Bot Intent Matches:**
- Pricing query → "pricing" intent
- Contact query → "contact" intent
- Features query → "product" intent

---

### Example 2: Multi-turn Conversation

```bash
# Start session
SESSION=$(curl -s -X POST http://localhost:5000/api/start \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user_test"}' | jq -r '.session_id')

echo "Session: $SESSION"

# Greeting
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION\", \"message\": \"Hello!\"}"

# Follow-up question
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION\", \"message\": \"Can you help me with something?\"}"

# Specific request
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION\", \"message\": \"I need help with my account\"}"

# View conversation
curl -X GET http://localhost:5000/api/chat/$SESSION | jq '.'
```

---

### Example 3: Batch Processing

```bash
# Send multiple messages at once
curl -X POST http://localhost:5000/api/batch \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "abc123",
    "messages": [
      "What products do you offer?",
      "Do you ship internationally?",
      "What is your return policy?",
      "How do I track my order?",
      "Can I change my order?"
    ]
  }'
```

**Benefits:**
- Process multiple queries in one request
- Maintain conversation context
- Get batch statistics

---

## Python Examples

### Basic Usage

```python
import requests
import json

BASE_URL = "http://localhost:5000/api"

# Start conversation
response = requests.post(f"{BASE_URL}/start", json={"user_id": "user_123"})
session_id = response.json()["session_id"]
print(f"Started conversation: {session_id}")

# Send message
response = requests.post(f"{BASE_URL}/message", json={
    "session_id": session_id,
    "message": "What are your support hours?"
})

result = response.json()
print(f"Bot: {result['bot_response']}")
print(f"Intent: {result['intent']}")
print(f"Processing Time: {result['processing_time_ms']}ms")

# End conversation
requests.post(f"{BASE_URL}/end/{session_id}")
```

### With Error Handling

```python
import requests
import json
from time import sleep

BASE_URL = "http://localhost:5000/api"

def chat_with_bot(user_id, messages):
    """
    Complete conversation workflow with error handling
    """
    try:
        # Start
        start_resp = requests.post(f"{BASE_URL}/start", 
                                   json={"user_id": user_id},
                                   timeout=5)
        if not start_resp.ok:
            print(f"Failed to start: {start_resp.status_code}")
            return
        
        session_id = start_resp.json()["session_id"]
        print(f"✓ Conversation started: {session_id}")
        
        # Send messages
        for message in messages:
            msg_resp = requests.post(f"{BASE_URL}/message",
                                    json={
                                        "session_id": session_id,
                                        "message": message
                                    },
                                    timeout=30)
            
            if not msg_resp.ok:
                print(f"✗ Message failed: {msg_resp.status_code}")
                continue
            
            result = msg_resp.json()
            print(f"\nUser: {message}")
            print(f"Bot: {result['bot_response']}")
            print(f"Intent: {result['intent']} (confidence: {result['confidence']})")
            print(f"Response time: {result['processing_time_ms']}ms")
            
            sleep(0.5)  # Rate limiting
        
        # Get history
        hist_resp = requests.get(f"{BASE_URL}/chat/{session_id}")
        stats = hist_resp.json()["statistics"]
        print(f"\n=== Session Statistics ===")
        print(f"Total messages: {stats['message_count']}")
        print(f"Average response time: {stats['average_response_time']}s")
        
        # End
        requests.post(f"{BASE_URL}/end/{session_id}")
        print(f"✓ Conversation ended")
        
    except requests.exceptions.Timeout:
        print("Request timeout - server may be busy")
    except requests.exceptions.ConnectionError:
        print("Connection error - check if server is running")
    except Exception as e:
        print(f"Error: {e}")

# Usage
chat_with_bot("customer_001", [
    "Hello!",
    "What is your pricing?",
    "Do you offer support?"
])
```

### Advanced: Custom Client Library

```python
class ChatbotClient:
    def __init__(self, base_url="http://localhost:5000/api"):
        self.base_url = base_url
        self.session_id = None
    
    def start_conversation(self, user_id="anonymous"):
        """Start new conversation"""
        resp = requests.post(f"{self.base_url}/start", 
                            json={"user_id": user_id})
        self.session_id = resp.json()["session_id"]
        return self.session_id
    
    def send_message(self, message):
        """Send message and get response"""
        if not self.session_id:
            raise RuntimeError("No active session. Call start_conversation first.")
        
        resp = requests.post(f"{self.base_url}/message",
                            json={
                                "session_id": self.session_id,
                                "message": message
                            })
        return resp.json()
    
    def get_history(self):
        """Get conversation history"""
        resp = requests.get(f"{self.base_url}/chat/{self.session_id}")
        return resp.json()
    
    def end_conversation(self):
        """End current conversation"""
        if self.session_id:
            requests.post(f"{self.base_url}/end/{self.session_id}")
            self.session_id = None

# Usage
client = ChatbotClient()
client.start_conversation("user_123")

response = client.send_message("What are your hours?")
print(response["bot_response"])

history = client.get_history()
print(f"Total messages: {len(history['conversation_history'])}")

client.end_conversation()
```

---

## JavaScript/Frontend Examples

### Basic Fetch API

```javascript
const BASE_URL = "http://localhost:5000/api";
let sessionId = null;

// Start conversation
async function startChat() {
    const response = await fetch(`${BASE_URL}/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ user_id: `user_${Date.now()}` })
    });
    const data = await response.json();
    sessionId = data.session_id;
    console.log("Chat started:", sessionId);
}

// Send message
async function sendMessage(text) {
    const response = await fetch(`${BASE_URL}/message`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            session_id: sessionId,
            message: text
        })
    });
    const data = await response.json();
    return {
        response: data.bot_response,
        intent: data.intent,
        time: data.processing_time_ms
    };
}

// Example
async function main() {
    await startChat();
    
    const result = await sendMessage("What is your pricing?");
    console.log(result);
}
```

---

## Response Format Examples

### Success Response
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message_id": 5,
  "user_input": "What are your support hours?",
  "bot_response": "We're available 24/7 through this chatbot...",
  "intent": "hours",
  "confidence": 0.95,
  "processing_time_ms": 245.5,
  "timestamp": "2024-03-26T15:30:00.000Z"
}
```

### Error Response
```json
{
  "success": false,
  "error": "Input exceeds maximum length of 1000 characters",
  "timestamp": "2024-03-26T15:30:00.000Z"
}
```

### Conversation History Response
```json
{
  "success": true,
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "conversation_history": [
    {
      "id": 1,
      "user_input": "Hello",
      "bot_response": "Hello! How can I help?",
      "timestamp": "2024-03-26T15:30:00.000Z",
      "intent": "greeting",
      "confidence": 0.98
    },
    {
      "id": 2,
      "user_input": "What are your hours?",
      "bot_response": "We're available 24/7...",
      "timestamp": "2024-03-26T15:30:05.000Z",
      "intent": "hours",
      "confidence": 0.95
    }
  ],
  "statistics": {
    "conversation_id": 1,
    "message_count": 2,
    "average_response_time": 0.215,
    "intent_distribution": {
      "greeting": 1,
      "hours": 1
    }
  },
  "timestamp": "2024-03-26T15:30:00.000Z"
}
```

---

## Testing with Postman

### 1. Create New Request
- **Method:** POST
- **URL:** `http://localhost:5000/api/start`
- **Body (JSON):** `{"user_id": "test_user"}`

### 2. Save session_id from response

### 3. Send Message
- **Method:** POST
- **URL:** `http://localhost:5000/api/message`
- **Body (JSON):**
```json
{
  "session_id": "YOUR_SESSION_ID",
  "message": "What is your pricing?"
}
```

### 4. Pre-request Script (for automation)
```javascript
// In Postman pre-request script tab
if (pm.environment.get("sessionId")) {
    // Use existing session
} else {
    // Start new session
    pm.sendRequest({
        url: "http://localhost:5000/api/start",
        method: "POST",
        header: {
            "Content-Type": "application/json"
        },
        body: {
            mode: "raw",
            raw: JSON.stringify({ user_id: "postman_test" })
        }
    }, function(err, response) {
        const sessionId = response.json().session_id;
        pm.environment.set("sessionId", sessionId);
    });
}
```

---

## Common Intents & Keywords

```
greeting:
  - hello, hi, hey, good morning, good afternoon, greetings

help:
  - help, support, assist, need help, can you help

pricing:
  - price, pricing, cost, how much, expensive, fee

hours:
  - hours, when, open, closed, availability, schedule

contact:
  - contact, phone, email, reach, call, address

product:
  - product, feature, service, what do you offer, capabilities
```

---

## Performance Tips

1. **Cache frequently used sessions** to avoid repeated lookups
2. **Use batch endpoints** for multiple messages
3. **Implement request timeout** of 30-60 seconds
4. **Rate limit** to 10 requests/second per user
5. **Compress** request/response bodies
6. **Connection pooling** for high-traffic scenarios

---

## Error Handling

```python
import requests
from requests.exceptions import Timeout, ConnectionError

def safe_api_call(method, endpoint, data=None, timeout=30):
    try:
        url = f"http://localhost:5000/api{endpoint}"
        if method.lower() == "post":
            response = requests.post(url, json=data, timeout=timeout)
        else:
            response = requests.get(url, timeout=timeout)
        
        response.raise_for_status()
        return response.json()
    
    except Timeout:
        return {"error": "Request timeout"}
    except ConnectionError:
        return {"error": "Connection failed"}
    except requests.HTTPError as e:
        return {"error": f"HTTP {e.response.status_code}"}
    except Exception as e:
        return {"error": str(e)}
```

---

## Testing Checklist

- [ ] Health check endpoint returns 200
- [ ] Can start new conversation
- [ ] Can send messages and get responses
- [ ] Intent classification works correctly
- [ ] Conversation history is logged
- [ ] Statistics are accurate
- [ ] Can end conversation
- [ ] Database has records
- [ ] Frontend loads properly
- [ ] All buttons are functional
- [ ] Error handling works

---

**Last Updated: March 2024**
