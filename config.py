import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# OLLAMA MODEL CONFIGURATION
# ============================================================================
OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.2') # Default model name
OLLAMA_TIMEOUT = int(os.getenv('OLLAMA_TIMEOUT', '200'))  # Timeout in seconds

# ============================================================================
# CHATBOT BEHAVIOR
# ============================================================================
TEMPERATURE = float(os.getenv('TEMPERATURE', '0.7'))  # Lower = more deterministic, Higher = more creative
MAX_TOKENS = int(os.getenv('MAX_TOKENS', '500'))  # Max response length
CONTEXT_WINDOW = int(os.getenv('CONTEXT_WINDOW', '5'))  # Number of previous messages to remember

# ============================================================================
# FLASK API CONFIGURATION
# ============================================================================
FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
LOG_FILE = os.getenv('LOG_FILE', 'logs/chatbot_logs.json')
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# ============================================================================
# FEEDBACK CONFIGURATION
# ============================================================================
FEEDBACK_FILE = os.getenv('FEEDBACK_FILE', 'data/feedback_data.json')
MIN_RATING = int(os.getenv('MIN_RATING', '1'))
MAX_RATING = int(os.getenv('MAX_RATING', '5'))

# ============================================================================
# DATA FILES
# ============================================================================
CUSTOMER_QUERIES_FILE = os.getenv('CUSTOMER_QUERIES_FILE', 'data/customer_queries.json')

# ============================================================================
# BUSINESS RULES
# ============================================================================
# Common e-commerce queries the chatbot should handle
SUPPORTED_TOPICS = [
    'order_status',
    'returns',
    'shipping',
    'payment',
    'product_info',
    'account',
    'technical_issues',
    'general_inquiry'
]

# Response rate limiting (to prevent abuse)
MAX_REQUESTS_PER_MINUTE = int(os.getenv('MAX_REQUESTS_PER_MINUTE', '30'))

print("✓ Configuration loaded successfully")