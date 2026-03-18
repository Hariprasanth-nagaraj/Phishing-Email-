"""
Flask Web Application for Phishing Email Detection
with Adaptive Micro-Learning

This application provides a web interface for testing the phishing
detection system and observing real-time model adaptation.
"""

from flask import Flask, render_template, request, jsonify
import pickle
import sys
import time
from datetime import datetime

app = Flask(__name__)

# Global variables for model, vectorizer, and session history
model = None
vectorizer = None
session_history = []


def load_model():
    """Load model and vectorizer on app startup"""
    global model, vectorizer

    try:
        with open('models/phishing_detector.pkl', 'rb') as f:
            model = pickle.load(f)
        print("✓ Model loaded successfully")

        with open('data/preprocessed_data.pkl', 'rb') as f:
            _, _, vectorizer = pickle.load(f)
        print("✓ Vectorizer loaded successfully")

    except FileNotFoundError as e:
        print(f"✗ Error: {e} — model files missing.")
        model = None
        vectorizer = None
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        model = None
        vectorizer = None


# Load on module import (works with gunicorn)
load_model()


@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')


@app.route('/predict', methods=['POST'])
def predict():
    """
    Classify email and return prediction with confidence
    
    Request JSON:
    {
        "email_text": str
    }
    
    Response JSON:
    {
        "success": bool,
        "prediction": int,
        "prediction_label": str,
        "confidence": {
            "legitimate": float,
            "phishing": float
        },
        "timestamp": str
    }
    """
    try:
        # Get email text from request
        data = request.get_json()
        email_text = data.get('email_text', '').strip()

        if model is None or vectorizer is None:
            return jsonify({'success': False, 'error': 'Model not loaded. Please check server logs.'}), 503
        
        # Validate email text is not empty
        if not email_text:
            return jsonify({
                'success': False,
                'error': 'Email text cannot be empty'
            }), 400
        
        # Validate email text length
        if len(email_text) > 5000:
            return jsonify({
                'success': False,
                'error': 'Email text too long (max 5000 characters)'
            }), 400
        
        # Transform email text using vectorizer
        X = vectorizer.transform([email_text])
        
        # Make prediction
        prediction = model.predict(X)[0]
        
        # Get confidence scores
        probabilities = model.predict_proba(X)[0]
        
        # Create response
        response_data = {
            'success': True,
            'prediction': int(prediction),
            'prediction_label': 'Phishing' if prediction == 1 else 'Legitimate',
            'confidence': {
                'legitimate': round(probabilities[0] * 100, 1),
                'phishing': round(probabilities[1] * 100, 1)
            },
            'timestamp': datetime.now().isoformat()
        }
        
        # Add to session history
        session_history.append({
            'email_text': email_text,
            'email_snippet': email_text[:100] + ('...' if len(email_text) > 100 else ''),
            'prediction': int(prediction),
            'prediction_label': response_data['prediction_label'],
            'confidence': max(probabilities[0], probabilities[1]) * 100,
            'feedback': 'pending',
            'timestamp': response_data['timestamp']
        })
        
        return jsonify(response_data)
    
    except Exception as e:
        app.logger.error(f"Prediction error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Prediction failed. Please try again.'
        }), 500


@app.route('/feedback', methods=['POST'])
def feedback():
    """
    Process user feedback and update model if incorrect
    
    Request JSON:
    {
        "email_text": str,
        "prediction": int,
        "is_correct": bool
    }
    
    Response JSON:
    {
        "success": bool,
        "message": str,
        "updated": bool,
        "update_time": float,
        "corrected_label": str
    }
    """
    try:
        # Get feedback data from request
        data = request.get_json()
        email_text = data.get('email_text')
        prediction = data.get('prediction')
        is_correct = data.get('is_correct')
        
        # If prediction is correct, just confirm
        if is_correct:
            # Update session history
            for item in reversed(session_history):
                if item['email_text'] == email_text:
                    item['feedback'] = 'correct'
                    break
            
            return jsonify({
                'success': True,
                'message': 'Thank you for confirming! The model appreciates your feedback.',
                'updated': False
            })
        
        # Prediction is incorrect - update the model
        corrected_label = 0 if prediction == 1 else 1
        
        # Measure update time
        start_time = time.time()
        
        # Import and call update function
        from src.update_model import update_model_with_feedback
        update_model_with_feedback(email_text, corrected_label)
        
        update_time = time.time() - start_time
        
        # Update session history
        for item in reversed(session_history):
            if item['email_text'] == email_text:
                item['feedback'] = 'corrected'
                item['corrected_label'] = 'Legitimate' if corrected_label == 0 else 'Phishing'
                break
        
        return jsonify({
            'success': True,
            'message': 'Model updated successfully! It learned from this mistake.',
            'updated': True,
            'update_time': round(update_time, 4),
            'corrected_label': 'Legitimate' if corrected_label == 0 else 'Phishing'
        })
    
    except Exception as e:
        app.logger.error(f"Feedback error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to update model. Please check logs.'
        }), 500


@app.route('/history', methods=['GET'])
def get_history():
    """
    Get session prediction history
    
    Response JSON:
    {
        "history": [
            {
                "email_snippet": str,
                "prediction": str,
                "confidence": float,
                "feedback": str,
                "timestamp": str
            }
        ]
    }
    """
    try:
        # Return last 10 items in reverse order (most recent first)
        history_items = []
        for item in reversed(session_history[-10:]):
            history_items.append({
                'email_snippet': item['email_snippet'],
                'prediction': item['prediction_label'],
                'confidence': round(item['confidence'], 1),
                'feedback': item['feedback'],
                'timestamp': item['timestamp'],
                'corrected_label': item.get('corrected_label', '')
            })
        
        return jsonify({
            'success': True,
            'history': history_items
        })
    
    except Exception as e:
        app.logger.error(f"History error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to retrieve history.'
        }), 500


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template('error.html',
        message="Page not found. The requested page does not exist.",
        instructions=None
    ), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return render_template('error.html',
        message="Internal server error. Please check that the model files exist.",
        instructions="Run the preprocessing and training scripts to create the required model files."
    ), 500


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Phishing Email Detection - Web Interface")
    print("="*60)
    print("✓ Access at: http://localhost:5000\n")
    app.run(host='0.0.0.0', port=5000, debug=False)
