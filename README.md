# E-Commerce Customer Support Chatbot (Python)

A modular, intent-driven e-commerce customer support chatbot built in Python, featuring context-aware escalation handling, multi-turn conversation management, and business-aligned response logic.

This project simulates a real-world customer support system capable of handling urgent order issues while still answering unrelated customer inquiries intelligently.

## Table of Contents
- [Key Features](#key-features)
- [Technologies Used](#technologies-used)
- [Project Structure](#project-structure)
- [Prerequisites](#prerequisites)
- [How to Run Locally](#how-to-run-locally)
- [Example Conversation Flow](#example-conversation-flow)
- [Commands Available in CLI](#commands-available-in-cli)
- [Design Philosophy](#design-philosophy)
- [Future Improvements](#future-improvements)
- [Author](#author)
- [License](#license)

## Key Features

### Intent Classification
The chatbot identifies and routes user messages into structured intents such as:
* `order_status`
* `returns`
* `general_inquiry`
* `technical`

This allows responses to be consistent, scalable, and business-aligned.

### Issue-Scoped Escalation Logic (Core Design Decision)
Urgent cases (e.g., severely delayed orders) are escalated per issue, not per session.

**What this means:**
* A delayed order can be escalated to a human agent
* The chatbot can still answer unrelated questions (e.g., return policy)
* The user is not "locked out" of assistance

This mirrors real customer support workflows used in professional ticketing systems.

### Context-Aware Follow-Ups
The chatbot:
* Acknowledges what the customer has already tried
* Avoids restarting explanations
* Adjusts tone and response depth based on urgency and repetition

This improves conversational depth and human-likeness.

### CLI Interface with Streaming Responses
The chatbot runs in a terminal interface with:
* Streaming output
* Real-time intent display
* Escalation indicators
* Feedback and monitoring commands

## Technologies Used
- **Python 3.8+**
- **Ollama** - Local LLM integration
- **SQLite** - Product database
- **Flask** - Web interface (optional)
- **JSON** - Data storage and logging

## Project Structure

```
Ecommerce__Chatbot/
│
├── app.py                     # Flask web interface
├── cli.py                     # Command-line interface
├── ollama_service.py          # LLM integration with Ollama
├── product_service.py         # Product database queries
├── prompts.py                 # Prompt templates and logic
├── config.py                  # Configuration settings
├── feedback.py                # User feedback handling
├── monitor.py                 # Performance tracking
├── init_database.py           # Database initialization
├── test_chatbot.py            # Unit tests
├── data/                      # Data storage
│   ├── customer_queries.json
│   └── feedback_data.json
├── logs/                      # Conversation logs
│   └── chatbot_logs.json
├── products.db                # SQLite product database
├── requirements.txt           # Python dependencies
└── README.md
```

## Escalation Rules (Simplified)

An issue is escalated when:
* Order delay exceeds a defined threshold
* The user expresses urgency or emotional distress
* Business rules require human intervention

**Escalation behavior:**
* A reference ID is generated
* The user is informed clearly
* The chatbot continues to answer non-escalated intents

## Prerequisites

Before running this project, ensure you have:
- **Python 3.8 or higher** installed
- **Ollama** installed and running locally ([Installation Guide](https://ollama.ai))
- **SQLite** (included with Python)
- A terminal/command prompt

## How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/AshleyMamakoko/ecommerce-chatbot.git
cd ecommerce-chatbot
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize the database
```bash
python init_database.py
```

### 5. Start Ollama (if not already running)
```bash
ollama serve
```

### 6. Run the chatbot

**CLI Interface:**
```bash
python cli.py
```

**Web Interface (Flask):**
```bash
python app.py
```
Then open `http://localhost:5000` in your browser.

## Example Conversation Flow

```
User: My order is 10 days late and this is urgent
Bot: [ESCALATED] A specialist will contact you shortly. Ref ID:

User: Explain your return policy for electronics
Bot: While your urgent order issue is escalated, here is our return policy...
```

## Commands Available in CLI

* `feedback` — Rate the last response
* `stats` — View conversation statistics
* `clear` — Reset the conversation
* `help` — Show available commands
* `quit` — Exit the chatbot

## Design Philosophy

This project prioritizes:
* **Business logic over prompt tricks**
* **Issue-scoped state management**
* **Human-like conversational flow**
* **Extensibility for real production systems**

It is intentionally designed to reflect how real customer support systems behave, not just how chatbots respond.

## Future Improvements

- [ ] Persistent conversation memory across sessions
- [ ] Integration with real order databases and APIs
- [ ] Sentiment scoring for dynamic escalation thresholds
- [ ] Web dashboard for conversation analytics
- [ ] Human handoff simulation with agent interface
- [ ] Multi-language support
- [ ] Voice interface integration

## Author

**Ashley Mamakoko**  
Computer Science Graduate | Systems Thinker | AI & Software Engineering Enthusiast

- GitHub: [@AshleyMamakoko](https://github.com/AshleyMamakoko)
- LinkedIn: [Connect with me](www.linkedin.com/in/ashley-mapale-652b9236b)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

⭐ If you find this project useful, please consider giving it a star on GitHub!
