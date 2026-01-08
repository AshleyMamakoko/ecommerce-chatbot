import json
import os
from datetime import datetime
from config import FEEDBACK_FILE, MIN_RATING, MAX_RATING
from monitor import log_event

# ============================================================================
# FEEDBACK MANAGEMENT
# ============================================================================

def ensure_feedback_directory():
    """Create data directory if it doesn't exist."""
    feedback_dir = os.path.dirname(FEEDBACK_FILE)
    if feedback_dir and not os.path.exists(feedback_dir):
        os.makedirs(feedback_dir)

def load_feedback_data():
    """Load all feedback from file."""
    ensure_feedback_directory()
    
    if not os.path.exists(FEEDBACK_FILE):
        return []
    
    try:
        with open(FEEDBACK_FILE, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"✗ Error loading feedback: {e}")
        return []

def save_feedback_data(feedback_list):
    """Save feedback to file."""
    ensure_feedback_directory()
    
    try:
        with open(FEEDBACK_FILE, 'w') as f:
            json.dump(feedback_list, f, indent=2)
        return True
    except Exception as e:
        print(f"✗ Error saving feedback: {e}")
        return False

def submit_feedback(session_id, rating, comment="", intent=""):
    """
    Submit feedback for a chatbot interaction.
    
    CRITICAL: Does NOT reset conversation - preserves session for follow-ups
    
    Args:
        session_id (str): Customer session ID
        rating (int): Rating from 1-5
        comment (str): Optional feedback comment
        intent (str): The query type
        
    Returns:
        dict: Feedback entry with success status (includes session_id)
    """
    
    # Validate rating
    if not isinstance(rating, int) or rating < MIN_RATING or rating > MAX_RATING:
        return {
            'success': False,
            'error': f'Rating must be between {MIN_RATING} and {MAX_RATING}',
            'session_id': session_id  # ← PRESERVE session even on error
        }
    
    # Create feedback entry
    feedback_entry = {
        'timestamp': datetime.now().isoformat(),
        'session_id': session_id,
        'rating': rating,
        'comment': comment.strip() if comment else "",
        'intent': intent
    }
    
    # Load existing feedback
    feedback_list = load_feedback_data()
    
    # Add new feedback
    feedback_list.append(feedback_entry)
    
    # Save updated feedback
    if save_feedback_data(feedback_list):
        log_event('feedback_submitted', 'success', {
            'session_id': session_id,
            'rating': rating
        })
        return {
            'success': True,
            'message': 'Feedback received, thank you!',
            'feedback_id': len(feedback_list) - 1,
            'session_id': session_id  # ← PRESERVE session ID in response
        }
    else:
        log_event('feedback_submitted', 'error', {
            'session_id': session_id,
            'error': 'Failed to save feedback'
        })
        return {
            'success': False,
            'error': 'Failed to save feedback',
            'session_id': session_id  # ← PRESERVE session ID in response
        }

def get_feedback_stats():
    """
    Calculate feedback statistics.
    
    Returns:
        dict: Statistics including average rating, satisfaction rate, etc
    """
    feedback_list = load_feedback_data()
    
    if not feedback_list:
        return {
            'total_feedback': 0,
            'average_rating': 0,
            'satisfaction_rate': 0,
            'rating_distribution': {},
            'message': 'No feedback collected yet'
        }
    
    ratings = [f['rating'] for f in feedback_list]
    
    # Count ratings distribution
    rating_dist = {}
    for i in range(MIN_RATING, MAX_RATING + 1):
        rating_dist[i] = ratings.count(i)
    
    # Calculate average
    avg_rating = sum(ratings) / len(ratings) if ratings else 0
    
    # Calculate satisfaction (4-5 stars)
    satisfied = sum(1 for r in ratings if r >= 4)
    satisfaction_rate = (satisfied / len(ratings)) * 100 if ratings else 0
    
    return {
        'total_feedback': len(feedback_list),
        'average_rating': round(avg_rating, 2),
        'satisfaction_rate': round(satisfaction_rate, 2),
        'rating_distribution': rating_dist,
        'positive_feedback': satisfied,
        'needs_improvement': len(ratings) - satisfied
    }

def get_feedback_by_session(session_id):
    """Get feedback for a specific session."""
    feedback_list = load_feedback_data()
    
    session_feedback = [f for f in feedback_list if f['session_id'] == session_id]
    
    return {
        'session_id': session_id,
        'feedback_count': len(session_feedback),
        'feedback': session_feedback
    }

def get_low_rated_interactions():
    """Get all interactions with low ratings (1-2 stars) for improvement."""
    feedback_list = load_feedback_data()
    
    low_rated = [f for f in feedback_list if f['rating'] <= 2]
    
    return {
        'total_low_rated': len(low_rated),
        'interactions': low_rated,
        'message': 'These interactions need improvement'
    }

def export_feedback_report():
    """Export a detailed feedback report."""
    feedback_list = load_feedback_data()
    stats = get_feedback_stats()
    
    report = {
        'report_date': datetime.now().isoformat(),
        'summary': stats,
        'all_feedback': feedback_list,
        'low_rated_interactions': get_low_rated_interactions()['interactions']
    }
    
    # Save report
    report_file = 'data/feedback_report.json'
    try:
        os.makedirs('data', exist_ok=True)
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2)
        log_event('feedback_report_exported', 'success', {'file': report_file})
        return {'success': True, 'file': report_file}
    except Exception as e:
        log_event('feedback_report_exported', 'error', {'error': str(e)})
        return {'success': False, 'error': str(e)}

# Print initialization
print("✓ Feedback module loaded")