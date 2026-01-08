from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import json
from datetime import datetime
import uuid
import re

# Import our modules
from config import FLASK_HOST, FLASK_PORT, FLASK_DEBUG, CONTEXT_WINDOW
from ollama_service import ollama
from product_service import product_service
from prompts import get_system_prompt, FALLBACK_RESPONSES, INTENT_KEYWORDS
from monitor import log_event

# ============================================================================
# FLASK APP SETUP
# ============================================================================

app = Flask(__name__)
CORS(app)

# Store conversation history in memory
conversation_history = {}

# ============================================================================
# CONVERSATION STATE TRACKING (INTENT-SPECIFIC ESCALATION)
# ============================================================================

class ConversationState:
    """Track conversation state with intent-specific escalation."""
    
    def __init__(self, session_id):
        self.session_id = session_id
        self.turn_count = 0
        self.escalated_intents = set()  # Track which INTENTS are escalated
        self.previous_intents = []
    
    def check_escalation_triggers(self, message, intent):
        """Check if THIS SPECIFIC INTENT should be escalated."""
        self.turn_count += 1
        self.previous_intents.append(intent)
        
        # If this intent is already escalated, don't escalate again
        if intent in self.escalated_intents:
            return False
        
        is_urgent = False
        days_late = 0
        issue_repeated = False
        
        # TRIGGER 1: Urgency keywords
        urgency_keywords = ['urgent', 'need.*today', 'asap', 'immediately', 'emergency', 'today']
        message_lower = message.lower()
        for keyword in urgency_keywords:
            if re.search(keyword, message_lower):
                is_urgent = True
                break
        
        # TRIGGER 2: Days Late (only for order_status)
        if intent == 'order_status':
            day_patterns = re.findall(r'(\d+)\s*(?:days?|day\'s)', message_lower)
            if day_patterns:
                days_late = max(int(d) for d in day_patterns)
        
        # TRIGGER 3: Repeated Issue (same intent twice)
        if len(self.previous_intents) >= 2 and intent != 'general_inquiry':
            if self.previous_intents[-2] == intent:
                issue_repeated = True
        
        # Should escalate if ANY trigger fires
        should_escalate = (is_urgent or days_late >= 7 or issue_repeated)
        
        if should_escalate:
            self.escalated_intents.add(intent)
            return True
        
        return False
    
    def is_intent_escalated(self, intent):
        """Check if a specific intent is escalated."""
        return intent in self.escalated_intents
    
    def get_state_summary(self):
        return {
            'turn_count': self.turn_count,
            'escalated_intents': list(self.escalated_intents)
        }

conversation_states = {}

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def generate_session_id():
    return str(uuid.uuid4())

def get_or_create_state(session_id):
    if session_id not in conversation_states:
        conversation_states[session_id] = ConversationState(session_id)
    return conversation_states[session_id]

def get_conversation_context(session_id, max_messages=CONTEXT_WINDOW):
    if session_id not in conversation_history:
        return ""
    messages = conversation_history[session_id][-max_messages:]
    context = ""
    for msg in messages:
        context += f"\n{msg['role'].capitalize()}: {msg['content']}"
    return context

def detect_intent(user_message):
    message_lower = user_message.lower()
    for intent, keywords in INTENT_KEYWORDS.items():
        if any(keyword in message_lower for keyword in keywords):
            return intent
    return 'general_inquiry'

def save_conversation(session_id, user_message, bot_response, intent):
    if session_id not in conversation_history:
        conversation_history[session_id] = []
    
    conversation_history[session_id].append({
        'timestamp': datetime.now().isoformat(),
        'role': 'user',
        'content': user_message,
        'intent': intent
    })
    conversation_history[session_id].append({
        'timestamp': datetime.now().isoformat(),
        'role': 'assistant',
        'content': bot_response
    })

def generate_escalation_response(state, intent):
    """Generate escalation response for specific intent - professional and personal."""
    intent_name = intent.replace('_', ' ').title()
    ref_id = state.session_id[:8].upper()
    
    return f"""I'm escalating your {intent_name} issue to our specialist team right away.

For immediate assistance, please contact our agent Ashley:
📞 Phone: 0728082468
📧 Email: ashley.mamakoko@geeks4learning.com

Please mention your Reference ID: {ref_id}

Ashley will have your full case details and can resolve this quickly. We appreciate your patience!"""

# ============================================================================
# ROUTES
# ============================================================================

@app.route('/search', methods=['POST'])
def search_products():
    """Search for products based on criteria."""
    try:
        data = request.get_json()
        search_type = data.get('type', 'laptop')  # laptop, phone, etc
        min_ram = data.get('min_ram')
        max_weight = data.get('max_weight')
        touchscreen = data.get('touchscreen')
        max_price = data.get('max_price')
        sort_by = data.get('sort_by', 'rating')
        
        if search_type == 'laptop':
            results = product_service.search_laptops(
                min_ram=min_ram,
                max_weight=max_weight,
                touchscreen=touchscreen,
                max_price=max_price,
                sort_by=sort_by
            )
            formatted = product_service.format_laptop_results(results)
        elif search_type == 'phone':
            results = product_service.search_phones(
                min_ram=min_ram,
                max_price=max_price
            )
            formatted = product_service.format_phone_results(results)
        else:
            return jsonify({'error': 'Unknown product type', 'success': False}), 400
        
        log_event('product_search', 'success', {
            'type': search_type,
            'results_count': len(results)
        })
        
        return jsonify({
            'results': results,
            'formatted': formatted,
            'count': len(results),
            'success': True
        }), 200
    
    except Exception as e:
        log_event('product_search', 'error', {'error': str(e)})
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Missing message', 'success': False}), 400
        
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id', generate_session_id())
        
        if len(user_message) == 0 or len(user_message) > 5000:
            return jsonify({'error': 'Message 1-5000 chars', 'success': False}), 400
        
        state = get_or_create_state(session_id)
        intent = detect_intent(user_message)
        should_escalate = state.check_escalation_triggers(user_message, intent)
        
        # ===== CASE 1: Intent already escalated =====
        if state.is_intent_escalated(intent) and not should_escalate:
            resp_text = f"Your {intent.replace('_', ' ')} issue is with our specialist team. Ref: {session_id[:8].upper()}"
            save_conversation(session_id, user_message, resp_text, intent)
            return jsonify({
                'response': resp_text,
                'session_id': session_id,
                'intent': intent,
                'success': True,
                'escalated': True
            }), 200
        
        # ===== CASE 2: Trigger escalation NOW =====
        if should_escalate:
            resp_text = generate_escalation_response(state, intent)
            save_conversation(session_id, user_message, resp_text, intent)
            log_event('chat', 'escalation_triggered', {
                'session_id': session_id,
                'intent': intent
            })
            return jsonify({
                'response': resp_text,
                'session_id': session_id,
                'intent': intent,
                'success': True,
                'escalated': True
            }), 200
        
        # ===== CASE 3: Normal streaming response =====
        context = get_conversation_context(session_id)
        system_prompt = get_system_prompt('customer_support')
        
        # CRITICAL: Include context in the prompt for follow-ups
        if context:
            full_system_prompt = system_prompt + f"\n\nCONVERSATION HISTORY:\n{context}"
        else:
            full_system_prompt = system_prompt
        
        def generate():
            full_bot_response = ""
            
            # Send metadata first
            meta_data = json.dumps({'session_id': session_id, 'intent': intent, 'streaming': True})
            yield meta_data + "|||"
            
            # Stream from Ollama with full context
            for chunk in ollama.generate(user_message, full_system_prompt, stream=True):
                if chunk['success']:
                    text = chunk['text']
                    full_bot_response += text
                    yield text
            
            # Save after streaming complete
            save_conversation(session_id, user_message, full_bot_response, intent)
        
        return Response(stream_with_context(generate()), mimetype='text/event-stream')
        
    except Exception as e:
        log_event('chat', 'error', {'error': str(e)})
        return jsonify({'error': str(e), 'success': False}), 500

@app.route('/health', methods=['GET'])
def health_check():
    ollama_status = ollama.check_connection()
    return jsonify({
        'status': 'healthy' if ollama_status else 'degraded',
        'ollama_connected': ollama_status,
        'model': ollama.model
    }), 200 if ollama_status else 503

@app.route('/session/<session_id>', methods=['GET'])
def get_session_history(session_id):
    if session_id not in conversation_history:
        return jsonify({'error': 'Session not found', 'success': False}), 404
    
    messages = conversation_history[session_id]
    state = conversation_states.get(session_id)
    
    return jsonify({
        'session_id': session_id,
        'message_count': len(messages),
        'messages': messages,
        'state': state.get_state_summary() if state else None,
        'success': True
    }), 200

if __name__ == '__main__':
    if ollama.check_connection():
        print("✓ Streaming Chatbot Ready on http://localhost:5000")
        print(f"✓ Model: {ollama.model}")
        app.run(host=FLASK_HOST, port=FLASK_PORT, debug=FLASK_DEBUG)
    else:
        print("✗ Ollama not running. Execute: ollama serve")