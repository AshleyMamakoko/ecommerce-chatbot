import requests
import json
import sys
from datetime import datetime
from feedback import submit_feedback, get_feedback_stats

# ============================================================================
# CLI CONFIGURATION
# ============================================================================

API_URL = "http://localhost:5000"
current_session_id = None  # Persist across conversation

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def print_header():
    """Print welcome header."""
    print("\n" + "="*70)
    print("  E-COMMERCE CUSTOMER SUPPORT CHATBOT (STREAMING ENABLED)")
    print("="*70)
    print("Type your question and press Enter to chat.")
    print("Commands: 'feedback', 'stats', 'clear', 'help', 'quit'")
    print("="*70 + "\n")

def print_help():
    """Print help information."""
    print("\n" + "-"*70)
    print("AVAILABLE COMMANDS:")
    print("-"*70)
    print("  feedback    - Rate the last response (1-5 stars)")
    print("  stats       - Show feedback statistics")
    print("  clear       - Start a new conversation")
    print("  help        - Show this help message")
    print("  quit/exit   - Exit the chatbot")
    print("-"*70 + "\n")

def send_message(message):
    """Send a message to the chatbot API and handle streaming response."""
    global current_session_id
    
    try:
        request_data = {'message': message}
        if current_session_id:
            request_data['session_id'] = current_session_id
        
        # Open the request as a stream
        response = requests.post(
            f"{API_URL}/chat", 
            json=request_data, 
            timeout=120, 
            stream=True
        )
        
        # --- CASE 1: JSON Response (Errors, Fast Escalations, or Static Greetings) ---
        if response.headers.get('Content-Type') == 'application/json':
            result = response.json()
            if result.get('success'):
                current_session_id = result.get('session_id')
                intent = result.get('intent', 'unknown')
                escalated = result.get('escalated', False)
                
                print("\n" + "="*70)
                status = " [ESCALATED]" if escalated else ""
                print(f" CHATBOT RESPONSE (Intent: {intent}){status}")
                print("="*70)
                print(f"\n{result.get('response')}\n")
                print("="*70)
                return result
            else:
                print(f"\n Error: {result.get('error', 'Unknown error')}\n")
                return None

        # --- CASE 2: Streaming Response (Normal LLM Chat) ---
        print("\n" + "="*70)
        print(f" CHATBOT RESPONSE (Streaming...)")
        print("="*70 + "\n")
        
        full_response = ""
        first_chunk = True
        
        # Iterate over the stream chunk by chunk
        for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
            if chunk:
                # The first chunk contains metadata separated by |||
                if "|||" in chunk and first_chunk:
                    try:
                        meta_part, text_part = chunk.split("|||", 1)
                        meta = json.loads(meta_part)
                        current_session_id = meta.get('session_id')
                        chunk = text_part # The rest is the actual message
                    except:
                        pass # If split fails, just treat as text
                    first_chunk = False
                
                # Print each word/character immediately
                sys.stdout.write(chunk)
                sys.stdout.flush()
                full_response += chunk
        
        print("\n\n" + "="*70)
        print("Tip: Type 'feedback' to rate this response")
        print("="*70 + "\n")
        
        return {'success': True, 'response': full_response}
            
    except requests.exceptions.Timeout:
        print("\n⏱  Request timeout - the model is taking too long to start.\n")
    except requests.exceptions.ConnectionError:
        print("\n Error: Cannot connect to chatbot. Is app.py running?\n")
    except Exception as e:
        print(f"\n Error: {str(e)}\n")
    return None

def collect_feedback():
    """Collect feedback for the last response."""
    global current_session_id
    if not current_session_id:
        print("\n No active conversation. Send a message first.\n")
        return
    
    try:
        while True:
            try:
                rating_input = input("Rate (1-5 stars): ").strip()
                rating = round(float(rating_input))
                if 1 <= rating <= 5: break
                print("Enter a number between 1 and 5.")
            except ValueError:
                print("Invalid input.")
        
        comment = input("Comments? (Enter to skip): ").strip()
        result = submit_feedback(session_id=current_session_id, rating=rating, comment=comment)
        
        if result.get('success'):
            print(f"\n {result.get('message')}\n")
            current_session_id = result.get('session_id', current_session_id)
    except KeyboardInterrupt:
        print("\n Feedback cancelled.\n")

def show_stats():
    """Display feedback statistics."""
    try:
        stats = get_feedback_stats()
        print("\n" + "="*70 + "\n FEEDBACK STATISTICS\n" + "="*70)
        if stats['total_feedback'] == 0:
            print("No feedback collected yet.")
        else:
            print(f"Total: {stats['total_feedback']} | Avg: {stats['average_rating']}/5.0")
            for r in range(5, 0, -1):
                count = stats['rating_distribution'].get(r, 0)
                print(f" {r}★: {'█' * count} ({count})")
        print("="*70 + "\n")
    except Exception as e:
        print(f"Error loading stats: {e}")

def main():
    """Main chatbot loop."""
    print_header()
    while True:
        try:
            user_input = input("You: ").strip()
            if not user_input: continue
            
            cmd = user_input.lower()
            if cmd in ['quit', 'exit', 'bye']:
                print("\n Goodbye!\n"); break
            elif cmd in ['help', 'h', '?']:
                print_help()
            elif cmd in ['feedback', 'rate']:
                collect_feedback()
            elif cmd in ['stats']:
                show_stats()
            elif cmd in ['clear', 'reset']:
                global current_session_id
                current_session_id = None
                print("\n Conversation reset.\n")
            else:
                send_message(user_input)
                
        except KeyboardInterrupt:
            print("\n Goodbye!"); break
        except Exception as e:
            print(f"\n Unexpected error: {e}")

if __name__ == "__main__":
    main()