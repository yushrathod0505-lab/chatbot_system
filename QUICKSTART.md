# Chatbot System - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Step 1: Install Dependencies (2 min)
```bash
pip install -r requirements.txt
```
This installs PyTorch, Transformers, Flask, and other required packages.

**First time?** The Transformers library will download the DialoGPT model (~1.5GB) automatically when you first run the system.

---

### Step 2: Run Tests (1 min - optional but recommended)
```bash
python test_local.py
```

This validates:
- ✓ Chatbot functionality
- ✓ Database operations
- ✓ Text preprocessing
- ✓ Intent classification

---

### Step 3: Start the Server (1 min)
```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Initializing conversational model...
 * Model loaded successfully
```

**Note:** First startup takes 10-30 seconds to load the model.

---

### Step 4: Open in Browser (1 min)
Navigate to: **http://localhost:5000**

You'll see the chatbot interface. Click **"Start New Conversation"** to begin!

---

## 🎯 Quick Usage

### Via Web Interface
1. Click "Start New Conversation"
2. Type your message
3. Press Send or Enter
4. Chat naturally with the AI

**Features:**
- 💬 Natural conversations
- 🧠 Context awareness
- 📊 See conversation stats
- 💾 View chat history
- ⚙️ Customize settings

---

### Via API (cURL)

**Start conversation:**
```bash
curl -X POST http://localhost:5000/api/start \
  -H "Content-Type: application/json" \
  -d '{"user_id":"user_123"}'
```

Copy the `session_id` from response.

**Send message (replace SESSION_ID):**
```bash
curl -X POST http://localhost:5000/api/message \
  -H "Content-Type: application/json" \
  -d '{"session_id":"SESSION_ID","message":"Hello!"}'
```

**Get history:**
```bash
curl http://localhost:5000/api/chat/SESSION_ID
```

**End chat:**
```bash
curl -X POST http://localhost:5000/api/end/SESSION_ID
```

---

### Via Python

```python
from chatbot import chatbot

# Start conversation
session = chatbot.start_conversation("my_user_id")

# Send message
response = chatbot.process_message("Hello!", session)
print(response['bot_response'])

# End conversation
chatbot.end_conversation(session)
```

---

## 📊 Test Scenarios

### Scenario 1: FAQ Testing
Ask the bot these to test intent detection:

```
- "Hello!" → greeting intent
- "What are your hours?" → hours intent  
- "How much does it cost?" → pricing intent
- "Can you help me?" → help intent
- "How do I contact you?" → contact intent
```

Each should get matched FAQ responses.

---

### Scenario 2: General Conversation
Test multi-turn context awareness:

```
"Hi, I'm looking for help"
"What can you do for me?"
"Can you answer technical questions?"
"Perfect, my system is slow"
```

Bot should maintain context across messages.

---

### Scenario 3: Batch Testing
```bash
curl -X POST http://localhost:5000/api/batch \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "SESSION_ID",
    "messages": [
      "What do you offer?",
      "What is the cost?",
      "How can I purchase?"
    ]
  }'
```

---

## 🔧 Customization

### Change the Model
Edit `config.py`:
```python
MODEL_NAME = "microsoft/DialoGPT-small"  # Faster but less capable
# or
MODEL_NAME = "microsoft/DialoGPT-large"  # Slower but better quality
```

### Adjust Response Generation
```python
TEMPERATURE = 0.5  # More deterministic (0-1)
MAX_RESPONSE_LENGTH = 150  # Longer responses
```

### Add Custom FAQ
Edit `config.py`:
```python
FAQ_KEYWORDS = {
    "my_intent": ["keyword1", "keyword2", "keyword3"]
}

FAQ_RESPONSES = {
    "my_intent": "Your custom response here"
}
```

### Change Server Settings
```python
FLASK_PORT = 8000  # Use different port
FLASK_HOST = "0.0.0.0"  # Accept external connections
DEBUG_MODE = False  # Production mode
```

---

## 📁 File Guide

| File | Purpose |
|------|---------|
| `app.py` | Flask server & API endpoints |
| `chatbot.py` | Main chatbot logic |
| `model.py` | NLP models (DialoGPT, Intent classifier) |
| `database.py` | SQLite operations |
| `preprocessing.py` | Text cleaning & tokenization |
| `config.py` | Configuration settings |
| `templates/index.html` | Web interface |
| `static/style.css` | Styling |
| `static/script.js` | Frontend logic |
| `test_local.py` | Local tests |
| `README.md` | Full documentation |
| `API_EXAMPLES.md` | API examples & code samples |

---

## ⚠️ Common Issues & Fixes

### Issue: "ModuleNotFoundError: No module named 'torch'"
**Fix:**
```bash
pip install -r requirements.txt
```

### Issue: "Port 5000 already in use"
**Fix:** Change port in `config.py`:
```python
FLASK_PORT = 5001
```

### Issue: "Model loading takes forever"
**Fix:** Use smaller model:
```python
MODEL_NAME = "microsoft/DialoGPT-small"
```

### Issue: "Out of memory"
**Fix:** Reduce batch size in `config.py`:
```python
MAX_RESPONSE_LENGTH = 50
CONTEXT_MEMORY_SIZE = 3
```

### Issue: "No module named 'flask_cors'"
**Fix:**
```bash
pip install flask-cors
```

### Issue: "Database is locked"
**Fix:** Usually resolves automatically. If persistent, delete `chat_history.db` and restart.

---

## 📈 Performance Tips

1. **First run slower?** Yes, models download on first use (~1.5GB)
2. **Want faster responses?** Use `DialoGPT-small` instead of `medium`
3. **Many users?** Run with production server (gunicorn)
4. **GPU available?** PyTorch automatically uses CUDA for speed

---

## 🧪 Testing Endpoints

### Health Check
```bash
curl http://localhost:5000/api/health
```

### API Info
```bash
curl http://localhost:5000/api/info
```

### Load Web UI
Open: http://localhost:5000

---

## 📚 Next Steps

1. **Read full documentation:** See `README.md`
2. **Explore API examples:** See `API_EXAMPLES.md`
3. **Customize responses:** Edit `config.py`
4. **Deploy to production:** Use gunicorn + nginx
5. **Add authentication:** Implement API key system
6. **Integrate with your app:** Use Python SDK or REST API

---

## 🆘 Need Help?

1. **Check errors in console** - Usually self-explanatory
2. **Review README.md** - Comprehensive documentation
3. **Look at API_EXAMPLES.md** - Code samples
4. **Run test_local.py** - Verify system works
5. **Check log files** - `chatbot.log` for detailed logs

---

## 🎉 You're All Set!

Your AI chatbot system is ready. Start with:
```bash
python app.py
```

Then visit: **http://localhost:5000**

Happy chatting! 🤖

---

**Need specific guidance?**
- **For Web UI issues:** Check `templates/index.html` and `static/`
- **For API issues:** See `API_EXAMPLES.md`
- **For model issues:** Edit `config.py`
- **For database issues:** Check `database.py`

**Want to deploy?** Read deployment section in `README.md`
