# Design Document: Web UI for Phishing Detection System

## Overview

This design document outlines the implementation of a web-based user interface for the Phishing Email Detection system with Adaptive Micro-Learning capability. The solution provides an intuitive, browser-based interface that allows users to test email classification, provide feedback, and observe real-time model adaptation without command-line interaction.

The design uses Flask as the web framework, integrates with the existing adaptive learning components (`update_model.py`, trained model), and provides a responsive, modern interface for local demonstration and testing.

**Key Design Principles:**
- Simple, intuitive user experience
- Real-time feedback and model updates
- Responsive design for various screen sizes
- Minimal dependencies (Flask, existing ML components)
- Local-first architecture (no external services required)
- Session-based history tracking

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Browser (Client)                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │  HTML/CSS/JavaScript                                   │ │
│  │  - Email input form                                    │ │
│  │  - Prediction display                                  │ │
│  │  - Feedback buttons                                    │ │
│  │  - Session history                                     │ │
│  │  - Example emails                                      │ │
│  └────────────────┬───────────────────────────────────────┘ │
└───────────────────┼──────────────────────────────────────────┘
                    │ HTTP/AJAX
                    ▼
┌─────────────────────────────────────────────────────────────┐
│                Flask Application (Server)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Routes & Controllers                                │  │
│  │  - GET  /           → Render main page               │  │
│  │  - POST /predict    → Classify email                 │  │
│  │  - POST /feedback   → Update model with feedback     │  │
│  │  - GET  /history    → Get session history            │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Business Logic                                      │  │
│  │  - Load model & vectorizer on startup               │  │
│  │  - Transform email text                             │  │
│  │  - Make predictions with confidence                 │  │
│  │  - Call update_model_with_feedback()                │  │
│  │  - Manage session history                           │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│              Existing ML Components                          │
│  ┌──────────────────────┐    ┌──────────────────────────┐  │
│  │ phishing_detector.pkl│    │ preprocessed_data.pkl    │  │
│  │ (SGDClassifier)      │    │ (TF-IDF Vectorizer)      │  │
│  └──────────────────────┘    └──────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  update_model.py                                     │  │
│  │  - update_model_with_feedback()                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

**Initial Page Load:**
1. User navigates to http://localhost:5000
2. Flask serves index.html with CSS/JS
3. Page displays email input form, examples, and empty history
4. Model and vectorizer loaded in Flask app memory

**Prediction Flow:**
1. User enters email text or clicks example
2. JavaScript sends POST to /predict endpoint
3. Flask transforms text using vectorizer
4. Model makes prediction with confidence scores
5. JSON response sent to browser
6. JavaScript updates UI with results and feedback buttons
7. Prediction added to session history

**Feedback Flow:**
1. User clicks "Yes" or "No" feedback button
2. JavaScript sends POST to /feedback endpoint
3. If "No": Flask calls update_model_with_feedback()
4. Model updated via partial_fit()
5. Success message returned to browser
6. JavaScript displays confirmation and update time

## Components and Interfaces

### 1. Flask Application (app.py)

**Purpose:** Main web server handling HTTP requests and ML operations

**Routes:**

```python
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
        "prediction": int,  # 0 or 1
        "prediction_label": str,  # "Legitimate" or "Phishing"
        "confidence": {
            "legitimate": float,  # 0-100
            "phishing": float     # 0-100
        },
        "timestamp": str
    }
    """
    pass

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
        "update_time": float  # seconds
    }
    """
    pass

@app.route('/history', methods=['GET'])
def get_history():
    """
    Get session prediction history
    
    Response JSON:
    {
        "history": [
            {
                "email_snippet": str,  # First 100 chars
                "prediction": str,
                "confidence": float,
                "feedback": str,  # "correct", "corrected", or "pending"
                "timestamp": str
            }
        ]
    }
    """
    pass
```

**Global State:**
```python
model = None  # Loaded SGDClassifier
vectorizer = None  # Loaded TF-IDF vectorizer
session_history = []  # List of prediction records
```

**Initialization:**
```python
def load_model():
    """Load model and vectorizer on app startup"""
    global model, vectorizer
    try:
        with open('models/phishing_detector.pkl', 'rb') as f:
            model = pickle.load(f)
        with open('data/preprocessed_data.pkl', 'rb') as f:
            _, _, vectorizer = pickle.load(f)
        print("✓ Model and vectorizer loaded successfully")
    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        print("Please run: python src/train.py")
        sys.exit(1)
```

### 2. Frontend Templates (templates/index.html)

**Purpose:** Main user interface with email input, results display, and feedback

**Key Sections:**

```html
<!DOCTYPE html>
<html>
<head>
    <title>Phishing Email Detection - Adaptive Learning Demo</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <!-- Header -->
    <header>
        <h1>🛡️ Phishing Email Detection</h1>
        <p>Adaptive Micro-Learning Demo</p>
    </header>

    <!-- Main Container -->
    <div class="container">
        <!-- Example Emails Section -->
        <section id="examples">
            <h2>Quick Examples</h2>
            <div class="example-buttons">
                <!-- Example email buttons -->
            </div>
        </section>

        <!-- Email Input Section -->
        <section id="input-section">
            <h2>Test an Email</h2>
            <textarea id="email-input" placeholder="Paste email content here..."></textarea>
            <div class="button-group">
                <button id="analyze-btn">Analyze Email</button>
                <button id="clear-btn">Clear</button>
            </div>
        </section>

        <!-- Results Section -->
        <section id="results" style="display: none;">
            <h2>Analysis Results</h2>
            <div id="prediction-display">
                <!-- Prediction label and confidence -->
            </div>
            <div id="confidence-bars">
                <!-- Visual confidence bars -->
            </div>
            <div id="feedback-section">
                <p>Was this prediction correct?</p>
                <button id="feedback-yes">✓ Yes</button>
                <button id="feedback-no">✗ No</button>
            </div>
            <div id="feedback-message"></div>
        </section>

        <!-- History Section -->
        <section id="history">
            <h2>Session History</h2>
            <div id="history-list">
                <!-- History items -->
            </div>
        </section>
    </div>

    <script src="{{ url_for('static', filename='script.js') }}"></script>
</body>
</html>
```

### 3. Frontend Styling (static/style.css)

**Purpose:** Modern, responsive styling using CSS

**Key Features:**
- Responsive grid layout
- Color-coded predictions (red for phishing, green for legitimate)
- Smooth transitions and hover effects
- Progress bars for confidence visualization
- Mobile-friendly design

**Color Scheme:**
```css
:root {
    --primary-color: #2c3e50;
    --success-color: #27ae60;
    --danger-color: #e74c3c;
    --warning-color: #f39c12;
    --background: #ecf0f1;
    --card-background: #ffffff;
}
```

### 4. Frontend JavaScript (static/script.js)

**Purpose:** Handle user interactions and AJAX requests

**Key Functions:**

```javascript
// Load example email into textarea
function loadExample(emailText) {
    document.getElementById('email-input').value = emailText;
}

// Send email for prediction
async function analyzeEmail() {
    const emailText = document.getElementById('email-input').value;
    
    const response = await fetch('/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email_text: emailText })
    });
    
    const data = await response.json();
    displayResults(data);
}

// Display prediction results
function displayResults(data) {
    // Show prediction label with color coding
    // Display confidence bars
    // Show feedback buttons
    // Add to history
}

// Submit feedback
async function submitFeedback(isCorrect) {
    const response = await fetch('/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            email_text: currentEmail,
            prediction: currentPrediction,
            is_correct: isCorrect
        })
    });
    
    const data = await response.json();
    displayFeedbackMessage(data);
}

// Update history display
function updateHistory() {
    // Fetch and display session history
}
```

## Data Models

### Prediction Response Model

```python
{
    "success": bool,
    "prediction": int,  # 0 = Legitimate, 1 = Phishing
    "prediction_label": str,  # "Legitimate" or "Phishing"
    "confidence": {
        "legitimate": float,  # 0.0 to 100.0
        "phishing": float     # 0.0 to 100.0
    },
    "timestamp": str,  # ISO format
    "error": str  # Optional, only if success=False
}
```

### Feedback Request Model

```python
{
    "email_text": str,
    "prediction": int,  # Original prediction (0 or 1)
    "is_correct": bool  # True if user confirms, False if incorrect
}
```

### Feedback Response Model

```python
{
    "success": bool,
    "message": str,  # User-friendly message
    "updated": bool,  # True if model was updated
    "update_time": float,  # Time taken for update in seconds
    "corrected_label": str  # "Legitimate" or "Phishing" if updated
}
```

### History Item Model

```python
{
    "id": int,
    "email_snippet": str,  # First 100 characters
    "prediction": str,  # "Legitimate" or "Phishing"
    "confidence": float,  # Confidence percentage
    "feedback": str,  # "correct", "corrected", or "pending"
    "timestamp": str  # ISO format
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Prediction Consistency

*For any* email text, when the same email is submitted multiple times without feedback, the prediction and confidence scores should remain identical.

**Rationale:** This ensures the model produces deterministic results for the same input, which is essential for user trust and debugging.

**Validates: Requirements 3.1, 3.2**

### Property 2: Confidence Sum Invariant

*For any* prediction, the sum of legitimate confidence and phishing confidence should equal 100% (within floating-point tolerance).

**Rationale:** Binary classification probabilities must sum to 1.0 (100%). This validates correct probability calculation and display.

**Validates: Requirements 3.5, 5.1**

### Property 3: Feedback Label Inversion

*For any* incorrect prediction feedback, the corrected label sent to the model should be the inverse of the original prediction (0→1, 1→0).

**Rationale:** When a user indicates a prediction is wrong, the correct label must be the opposite class. This ensures feedback is properly interpreted.

**Validates: Requirements 4.3**

### Property 4: Session History Ordering

*For any* session history, items should be ordered by timestamp with the most recent prediction first.

**Rationale:** Users expect to see their most recent activity at the top of the history list for easy reference.

**Validates: Requirements 6.3**

### Property 5: Model Update Idempotency

*For any* "correct" feedback (user clicks "Yes"), the model should not be modified and the file timestamp should remain unchanged.

**Rationale:** Correct predictions should not trigger model updates, preserving computational resources and model stability.

**Validates: Requirements 4.2**

## Error Handling

### Model Loading Errors

**Strategy:** Check for model files on startup and provide clear instructions

**Error Scenarios:**
1. Model file missing → Display error page with instructions to run `python src/train.py`
2. Vectorizer file missing → Display error page with instructions to run `python src/preprocess.py`
3. Corrupted pickle files → Show error message and suggest retraining

**Implementation:**
```python
@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', 
        message="Model not loaded. Please train the model first.",
        instructions="Run: python src/train.py"
    ), 500
```

### Prediction Errors

**Strategy:** Validate input and handle prediction failures gracefully

**Validation Rules:**
1. Email text must not be empty → Return 400 with message "Email text cannot be empty"
2. Email text must be string → Return 400 with message "Invalid input format"
3. Email text length < 5000 chars → Return 400 with message "Email text too long"

**Implementation:**
```python
@app.route('/predict', methods=['POST'])
def predict():
    try:
        data = request.get_json()
        email_text = data.get('email_text', '').strip()
        
        if not email_text:
            return jsonify({
                'success': False,
                'error': 'Email text cannot be empty'
            }), 400
        
        if len(email_text) > 5000:
            return jsonify({
                'success': False,
                'error': 'Email text too long (max 5000 characters)'
            }), 400
        
        # Make prediction
        X = vectorizer.transform([email_text])
        prediction = model.predict(X)[0]
        probabilities = model.predict_proba(X)[0]
        
        return jsonify({
            'success': True,
            'prediction': int(prediction),
            'prediction_label': 'Phishing' if prediction == 1 else 'Legitimate',
            'confidence': {
                'legitimate': round(probabilities[0] * 100, 1),
                'phishing': round(probabilities[1] * 100, 1)
            },
            'timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        app.logger.error(f"Prediction error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Prediction failed. Please try again.'
        }), 500
```

### Feedback Update Errors

**Strategy:** Handle update failures and inform user

**Error Scenarios:**
1. Model update fails → Return error message with suggestion to check logs
2. File write permission denied → Return error about file permissions
3. Invalid feedback data → Return 400 with validation message

**Implementation:**
```python
@app.route('/feedback', methods=['POST'])
def feedback():
    try:
        data = request.get_json()
        email_text = data.get('email_text')
        prediction = data.get('prediction')
        is_correct = data.get('is_correct')
        
        if is_correct:
            return jsonify({
                'success': True,
                'message': 'Thank you for confirming!',
                'updated': False
            })
        
        # Update model with corrected label
        corrected_label = 0 if prediction == 1 else 1
        start_time = time.time()
        
        from src.update_model import update_model_with_feedback
        update_model_with_feedback(email_text, corrected_label)
        
        update_time = time.time() - start_time
        
        return jsonify({
            'success': True,
            'message': 'Model updated successfully!',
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
```

### Frontend Error Handling

**Strategy:** Display user-friendly error messages

```javascript
async function analyzeEmail() {
    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email_text: emailText })
        });
        
        if (!response.ok) {
            throw new Error('Prediction failed');
        }
        
        const data = await response.json();
        
        if (!data.success) {
            showError(data.error || 'An error occurred');
            return;
        }
        
        displayResults(data);
    } catch (error) {
        showError('Network error. Please check your connection.');
        console.error(error);
    }
}
```

## Testing Strategy

### Unit Testing Approach

Unit tests will verify Flask routes, business logic, and frontend interactions:

**Test Coverage:**

1. **Flask Route Tests**
   - Test GET / returns 200 and renders template
   - Test POST /predict with valid email returns correct JSON structure
   - Test POST /predict with empty email returns 400
   - Test POST /predict with long email returns 400
   - Test POST /feedback with correct prediction doesn't update model
   - Test POST /feedback with incorrect prediction updates model
   - Test GET /history returns session history

2. **Model Integration Tests**
   - Test model and vectorizer load on startup
   - Test prediction produces valid output
   - Test confidence scores sum to 100%
   - Test feedback updates model file timestamp

3. **Frontend Tests (using Selenium or similar)**
   - Test page loads successfully
   - Test example buttons populate textarea
   - Test analyze button triggers prediction
   - Test results display correctly
   - Test feedback buttons work
   - Test clear button resets form

4. **Error Handling Tests**
   - Test missing model file shows error page
   - Test invalid JSON returns 400
   - Test prediction errors return 500 with message

**Testing Framework:** pytest for backend, Jest or Selenium for frontend

**Test File Structure:**
```
tests/
├── test_app.py              # Flask route tests
├── test_integration.py      # End-to-end tests
└── test_frontend.py         # Frontend interaction tests
```

### Property-Based Testing Approach

Property-based tests will verify universal properties using **Hypothesis**:

**Configuration:**
- Minimum 100 iterations per property test
- Use Hypothesis strategies for generating test data
- Each property test tagged with design document reference

**Property Test Coverage:**

**Property Test 1: Prediction Consistency**
- **Tag:** `# Feature: web-ui, Property 1: Prediction consistency`
- **Strategy:** Generate random email strings
- **Test Logic:**
  1. Make prediction for email text
  2. Make prediction again for same email text
  3. Verify prediction and confidence are identical
- **Validates:** Requirements 3.1, 3.2

**Property Test 2: Confidence Sum Invariant**
- **Tag:** `# Feature: web-ui, Property 2: Confidence sum invariant`
- **Strategy:** Generate random email strings
- **Test Logic:**
  1. Make prediction and get confidence scores
  2. Sum legitimate and phishing confidence
  3. Verify sum equals 100.0 (within 0.01 tolerance)
- **Validates:** Requirements 3.5, 5.1

**Property Test 3: Feedback Label Inversion**
- **Tag:** `# Feature: web-ui, Property 3: Feedback label inversion`
- **Strategy:** Generate random predictions (0 or 1)
- **Test Logic:**
  1. For each prediction, compute corrected label for "No" feedback
  2. Verify: if pred == 0 then corrected == 1
  3. Verify: if pred == 1 then corrected == 0
- **Validates:** Requirements 4.3

**Property Test 4: Session History Ordering**
- **Tag:** `# Feature: web-ui, Property 4: Session history ordering`
- **Strategy:** Generate random sequences of predictions
- **Test Logic:**
  1. Add multiple predictions to history
  2. Retrieve history
  3. Verify timestamps are in descending order
- **Validates:** Requirements 6.3

**Hypothesis Configuration Example:**
```python
from hypothesis import given, strategies as st, settings

@settings(max_examples=100)
@given(email_text=st.text(min_size=10, max_size=500))
def test_prediction_consistency(email_text):
    # Feature: web-ui, Property 1: Prediction consistency
    # Make two predictions and verify they match
    pass
```

### Testing Best Practices

1. **Isolation:** Use Flask test client for route testing
2. **Fixtures:** Create test model and vectorizer for consistent testing
3. **Mocking:** Mock file I/O where appropriate
4. **Coverage:** Aim for >85% code coverage
5. **Integration:** Test full user workflows end-to-end

## Implementation Notes

### Critical Implementation Details

1. **Flask Configuration:**
   - Use `debug=True` for development
   - Set `host='127.0.0.1'` for local-only access
   - Use `port=5000` as default
   - Enable CORS if needed for development

2. **Model Loading:**
   - Load model and vectorizer once on startup
   - Store in global variables for reuse
   - Exit gracefully if files not found

3. **Session Management:**
   - Use Python list for session history (in-memory)
   - Clear history on server restart
   - Limit history to last 10 items for performance

4. **Frontend Performance:**
   - Use async/await for AJAX requests
   - Show loading indicators during predictions
   - Debounce rapid button clicks

5. **Example Emails:**
   - Include 2 phishing examples
   - Include 1 legitimate example
   - Use realistic email content

### Security Considerations

1. **Input Validation:** Sanitize all user inputs
2. **XSS Prevention:** Escape HTML in email display
3. **CSRF Protection:** Use Flask-WTF for forms if needed
4. **Local Only:** Bind to 127.0.0.1, not 0.0.0.0
5. **No Authentication:** Not needed for local demo

### Performance Optimization

1. **Model Caching:** Load model once, reuse for all requests
2. **Minimal Processing:** Transform and predict only
3. **Efficient History:** Limit to 10 items
4. **Static Files:** Serve CSS/JS efficiently

### Browser Compatibility

- Target modern browsers (Chrome, Firefox, Safari, Edge)
- Use standard JavaScript (ES6+)
- Provide fallbacks for older browsers if needed
- Test responsive design on mobile devices

## Deployment Considerations

### Local Development

```bash
# Install dependencies
pip install flask

# Run application
python app.py

# Access at http://localhost:5000
```

### Production Considerations (Future)

- Use production WSGI server (Gunicorn, uWSGI)
- Add authentication if deploying publicly
- Use environment variables for configuration
- Add logging and monitoring
- Implement rate limiting
- Use HTTPS

## Future Enhancements

1. **Advanced Features:**
   - Export session history as CSV
   - Upload email files (.eml, .msg)
   - Batch email analysis
   - Model performance dashboard

2. **Visualization:**
   - Real-time accuracy tracking
   - Confidence distribution charts
   - Feedback statistics

3. **User Experience:**
   - Dark mode toggle
   - Keyboard shortcuts
   - Email syntax highlighting
   - Tooltips and help text

4. **Integration:**
   - REST API for external tools
   - Webhook notifications
   - Email client plugins
