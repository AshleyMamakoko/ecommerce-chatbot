import json
import os
from datetime import datetime
from config import LOG_FILE, LOG_LEVEL

# ============================================================================
# LOGGING SETUP
# ============================================================================

def ensure_log_directory():
    """Create logs directory if it doesn't exist."""
    log_dir = os.path.dirname(LOG_FILE)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"✓ Created logs directory: {log_dir}")

def log_event(event_type, status, details=None):
    """
    Log an event to the chatbot logs file.
    
    Args:
        event_type (str): Type of event ('chat', 'ollama_query', 'health_check', etc)
        status (str): Status of the event ('success', 'error', 'timeout', etc)
        details (dict): Additional details about the event
    """
    ensure_log_directory()
    
    # Create log entry
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'event_type': event_type,
        'status': status,
        'details': details or {}
    }
    
    # Write to log file
    try:
        with open(LOG_FILE, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    except Exception as e:
        print(f"✗ Error writing to log file: {e}")

def get_logs(event_type=None, limit=100):
    """
    Retrieve logs from the log file.
    
    Args:
        event_type (str, optional): Filter by event type
        limit (int): Maximum number of logs to return
        
    Returns:
        list: List of log entries
    """
    logs = []
    
    if not os.path.exists(LOG_FILE):
        return logs
    
    try:
        with open(LOG_FILE, 'r') as f:
            for line in f:
                try:
                    entry = json.loads(line)
                    if event_type is None or entry.get('event_type') == event_type:
                        logs.append(entry)
                except json.JSONDecodeError:
                    continue
    except Exception as e:
        print(f"✗ Error reading logs: {e}")
    
    # Return last 'limit' entries
    return logs[-limit:]

def get_chat_metrics():
    """
    Calculate metrics from chat logs.
    
    Returns:
        dict: Metrics including total chats, success rate, avg response time
    """
    chat_logs = get_logs('chat')
    
    if not chat_logs:
        return {
            'total_chats': 0,
            'successful_chats': 0,
            'failed_chats': 0,
            'success_rate': 0
        }
    
    successful = sum(1 for log in chat_logs if log.get('status') == 'success')
    failed = sum(1 for log in chat_logs if log.get('status') == 'error')
    
    return {
        'total_chats': len(chat_logs),
        'successful_chats': successful,
        'failed_chats': failed,
        'success_rate': (successful / len(chat_logs)) * 100 if chat_logs else 0
    }

def clear_logs():
    """Clear all logs (use with caution!)."""
    try:
        if os.path.exists(LOG_FILE):
            os.remove(LOG_FILE)
            print("✓ Logs cleared")
    except Exception as e:
        print(f"✗ Error clearing logs: {e}")

# Print initialization message
print("✓ Monitoring module loaded")