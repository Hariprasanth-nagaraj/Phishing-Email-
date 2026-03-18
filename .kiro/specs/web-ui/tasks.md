# Implementation Plan: Web UI for Phishing Detection

## Overview
This plan implements a web-based user interface for the Phishing Email Detection system with Adaptive Micro-Learning, providing an intuitive browser-based interface for local demonstration and testing.

---

## Tasks

- [x] 1. Create Flask application structure and basic routes


  - Create new file `app.py` in project root
  - Import Flask, pickle, sys, time, datetime
  - Define Flask app with `app = Flask(__name__)`
  - Create global variables for model, vectorizer, and session_history
  - Implement `load_model()` function to load model and vectorizer on startup
  - Add error handling for missing model files with informative messages
  - Implement GET `/` route to render main page
  - Add `if __name__ == '__main__'` block to run app on localhost:5000
  - Test that server starts and displays URL in console
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 2. Implement prediction endpoint


  - Create POST `/predict` route
  - Extract email_text from JSON request body
  - Validate email_text is not empty (return 400 if empty)
  - Validate email_text length < 5000 characters (return 400 if too long)
  - Transform email_text using vectorizer.transform()
  - Make prediction using model.predict()
  - Get confidence scores using model.predict_proba()
  - Return JSON response with prediction, label, confidence scores, and timestamp
  - Add try-except error handling for prediction failures
  - Add prediction to session_history
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.5, 9.2_

- [x] 3. Implement feedback endpoint with adaptive learning


  - Create POST `/feedback` route
  - Extract email_text, prediction, and is_correct from JSON request
  - If is_correct is True, return success message without updating model
  - If is_correct is False, compute corrected_label (invert prediction)
  - Import and call `update_model_with_feedback()` from src.update_model
  - Measure update time using time.time()
  - Return JSON response with success, message, updated flag, and update_time
  - Update corresponding item in session_history with feedback status
  - Add error handling for model update failures
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 9.3_

- [x] 4. Implement session history endpoint


  - Create GET `/history` route
  - Return session_history as JSON (last 10 items)
  - Format each history item with email_snippet (first 100 chars), prediction, confidence, feedback, timestamp
  - Ensure items are ordered by timestamp (most recent first)
  - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [x] 5. Create HTML template with main interface structure


  - Create `templates/` directory
  - Create `templates/index.html` file
  - Add HTML5 doctype and basic structure
  - Create header with title "🛡️ Phishing Email Detection" and subtitle
  - Create main container div
  - Add examples section with heading "Quick Examples"
  - Add input section with textarea (id="email-input", rows=8, maxlength=5000)
  - Add button group with "Analyze Email" and "Clear" buttons
  - Create results section (initially hidden) with prediction display area
  - Add feedback section with "Was this prediction correct?" and Yes/No buttons
  - Create history section with heading "Session History"
  - Link to external CSS file (static/style.css)
  - Link to external JavaScript file (static/script.js)
  - _Requirements: 2.1, 2.2, 8.5_

- [x] 6. Add example emails to HTML template


  - Create 3 example email buttons in examples section
  - Example 1: Phishing email with urgent account verification request
  - Example 2: Phishing email with suspicious link and poor grammar
  - Example 3: Legitimate email with professional content
  - Add data-email attribute to each button containing full email text
  - Add onclick handlers to load examples into textarea
  - Label each example clearly as "Example Phishing Email" or "Example Legitimate Email"
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [x] 7. Create CSS styling for responsive design


  - Create `static/` directory
  - Create `static/style.css` file
  - Define CSS variables for colors (primary, success, danger, warning, background)
  - Style body with modern font (system fonts or Google Fonts)
  - Style header with centered text and gradient background
  - Style container with max-width 1200px and centered layout
  - Style textarea with border, padding, and focus effects
  - Style buttons with hover effects and color coding
  - Create .prediction-phishing class with red/danger styling
  - Create .prediction-legitimate class with green/success styling
  - Style confidence bars as progress bars with color coding
  - Add responsive media queries for mobile devices (max-width: 768px)
  - Style history items as cards with borders and shadows
  - _Requirements: 3.3, 3.4, 5.1, 5.2, 5.3, 5.4, 5.5, 8.1, 8.2, 8.3, 8.4_

- [x] 8. Implement JavaScript for user interactions


  - Create `static/script.js` file
  - Implement `loadExample(emailText)` function to populate textarea
  - Implement `analyzeEmail()` async function to POST to /predict endpoint
  - Add loading indicator during prediction
  - Implement `displayResults(data)` function to show prediction with color coding
  - Create confidence visualization with progress bars
  - Show feedback buttons after prediction
  - Implement `submitFeedback(isCorrect)` async function to POST to /feedback
  - Display feedback message with update time if model was updated
  - Implement `clearForm()` function to reset textarea and hide results
  - Implement `updateHistory()` function to fetch and display session history
  - Add event listeners for all buttons
  - Add input validation before submitting
  - Add error handling for network failures
  - _Requirements: 2.5, 3.1, 3.2, 4.1, 4.2, 4.3, 4.4, 4.5, 5.1, 6.1, 6.2, 10.1, 10.2, 10.3, 10.4, 10.5_

- [x] 9. Add error handling and user feedback


  - Create `templates/error.html` for startup errors
  - Add Flask error handler for 404 (page not found)
  - Add Flask error handler for 500 (internal server error)
  - Display user-friendly error messages in error.html
  - Add console logging for all errors
  - Show loading spinners during async operations
  - Display success messages after feedback submission
  - Add validation messages for empty or too-long email input
  - _Requirements: 9.1, 9.2, 9.3, 9.4, 9.5_

- [x] 10. Implement confidence visualization


  - Create HTML structure for confidence bars in results section
  - Add two progress bars: one for legitimate, one for phishing
  - Style progress bars with width based on confidence percentage
  - Color code bars: green for legitimate, red for phishing
  - Add confidence level indicators (high >80%, medium 50-80%, low <50%)
  - Display percentage values next to bars
  - Add smooth CSS transitions for bar animations
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 11. Checkpoint - Test basic functionality


  - Start Flask application with `python app.py`
  - Verify server starts on http://localhost:5000
  - Open browser and navigate to localhost:5000
  - Test that page loads without errors
  - Test example buttons populate textarea
  - Test analyze button makes prediction
  - Test results display with confidence scores
  - Test feedback buttons work
  - Test clear button resets form
  - Verify model updates when "No" feedback is given
  - Ensure all tests pass, ask the user if questions arise

- [ ]* 11.1 Write unit tests for Flask routes
  - Test GET / returns 200 status
  - Test POST /predict with valid email returns correct JSON
  - Test POST /predict with empty email returns 400
  - Test POST /predict with long email returns 400
  - Test POST /feedback with correct prediction doesn't update model
  - Test POST /feedback with incorrect prediction updates model
  - Test GET /history returns session history
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 6.1, 9.1, 9.2_

- [ ]* 11.2 Write property test for prediction consistency
  - **Property 1: Prediction Consistency**
  - **Validates: Requirements 3.1, 3.2**

- [ ]* 11.3 Write property test for confidence sum invariant
  - **Property 2: Confidence Sum Invariant**
  - **Validates: Requirements 3.5, 5.1**

- [x] 12. Enhance UI with session history display


  - Implement history list rendering in JavaScript
  - Display email snippet (first 100 characters with ellipsis)
  - Show prediction label with color coding
  - Display confidence percentage
  - Show feedback status (correct, corrected, or pending)
  - Format timestamp in readable format
  - Limit display to last 10 items
  - Add "No history yet" message when empty
  - Auto-update history after each prediction
  - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 13. Add final polish and user experience improvements


  - Add favicon to HTML template
  - Add meta tags for viewport and description
  - Implement smooth scroll animations
  - Add tooltips for buttons (using title attribute)
  - Add keyboard shortcut (Ctrl+Enter) to analyze email
  - Disable analyze button when textarea is empty
  - Add character counter for email input
  - Show "Analyzing..." message during prediction
  - Add fade-in animations for results
  - Test on multiple browsers (Chrome, Firefox, Safari, Edge)
  - Test responsive design on mobile devices
  - _Requirements: 8.1, 8.2, 8.3, 8.4, 8.5_

- [x] 14. Create documentation and README updates


  - Add new section to main README.md: "Step 6: Web Interface"
  - Document how to start the web application: `python app.py`
  - Explain how to access the interface at http://localhost:5000
  - List web UI features: interactive testing, real-time feedback, session history
  - Add screenshots or description of the interface
  - Document example emails included in the interface
  - Add troubleshooting section for common web UI issues
  - Document browser compatibility requirements
  - _Requirements: 1.4, 8.5_

- [ ]* 14.1 Write integration tests for full workflow
  - Test complete workflow: load page → select example → analyze → provide feedback
  - Test multiple predictions in sequence
  - Test session history updates correctly
  - Test error handling for missing model files
  - Test responsive design on different screen sizes
  - _Requirements: 1.1, 2.1, 3.1, 4.1, 6.1, 8.1, 9.1_

- [ ]* 14.2 Write property test for feedback label inversion
  - **Property 3: Feedback Label Inversion**
  - **Validates: Requirements 4.3**

- [ ]* 14.3 Write property test for session history ordering
  - **Property 4: Session History Ordering**
  - **Validates: Requirements 6.3**

- [x] 15. Final Checkpoint - Comprehensive validation



  - Run Flask application and verify startup
  - Test all example emails work correctly
  - Test custom email input and prediction
  - Test feedback mechanism updates model
  - Verify confidence visualization displays correctly
  - Test session history shows all predictions
  - Test clear button resets form properly
  - Test error handling for edge cases
  - Verify responsive design on mobile
  - Test on multiple browsers
  - Ensure all tests pass, ask the user if questions arise
