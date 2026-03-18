# Requirements Document

## Introduction

This document specifies the requirements for implementing a Web User Interface for the Phishing Email Detection system with Adaptive Micro-Learning capability. The web UI will provide an intuitive, interactive way to demonstrate the system's capabilities in a local environment, allowing users to test email classification, provide feedback, and observe real-time model adaptation without using command-line tools.

## Glossary

- **Web UI**: Web-based User Interface for the phishing detection system
- **Flask Application**: Python web framework used to serve the web interface
- **Email Input Form**: Web form where users enter email text for classification
- **Prediction Display**: Visual component showing classification results and confidence scores
- **Feedback Mechanism**: Interactive UI elements allowing users to correct predictions
- **Real-time Update**: Immediate model adaptation visible to users after feedback
- **Session History**: Record of predictions and feedback within a user session
- **Confidence Visualization**: Graphical representation of prediction confidence scores
- **Local Environment**: Application running on localhost without external deployment

## Requirements

### Requirement 1

**User Story:** As a user, I want to access the phishing detection system through a web browser, so that I can interact with it without using command-line tools.

#### Acceptance Criteria

1. WHEN the Flask application starts THEN the System SHALL serve the web interface on localhost port 5000
2. WHEN a user navigates to the root URL THEN the System SHALL display the main interface with email input form
3. WHEN the application starts THEN the System SHALL load the trained model and vectorizer into memory
4. WHEN the server is running THEN the System SHALL provide clear console output indicating the URL to access
5. WHEN the application encounters startup errors THEN the System SHALL display informative error messages

### Requirement 2

**User Story:** As a user, I want to input email text through a web form, so that I can easily test the phishing detection system.

#### Acceptance Criteria

1. WHEN the main page loads THEN the System SHALL display a textarea for email input with minimum 5 rows
2. WHEN the email input form is displayed THEN the System SHALL include a "Analyze Email" submit button
3. WHEN the user enters text THEN the System SHALL accept email content up to 5000 characters
4. WHEN the form is empty THEN the System SHALL disable the submit button or show validation message
5. WHEN the user submits the form THEN the System SHALL send the email text to the backend for prediction

### Requirement 3

**User Story:** As a user, I want to see prediction results with confidence scores, so that I can understand the model's classification decision.

#### Acceptance Criteria

1. WHEN a prediction is made THEN the System SHALL display the classification result (Phishing or Legitimate)
2. WHEN results are shown THEN the System SHALL display confidence percentages for both classes
3. WHEN the prediction is "Phishing" THEN the System SHALL use red or warning colors in the display
4. WHEN the prediction is "Legitimate" THEN the System SHALL use green or success colors in the display
5. WHEN confidence scores are displayed THEN the System SHALL show them as percentage values with one decimal place

### Requirement 4

**User Story:** As a user, I want to provide feedback on predictions through the web interface, so that I can help the model learn from mistakes.

#### Acceptance Criteria

1. WHEN a prediction is displayed THEN the System SHALL show "Was this prediction correct?" with Yes/No buttons
2. WHEN the user clicks "Yes" THEN the System SHALL display a confirmation message without updating the model
3. WHEN the user clicks "No" THEN the System SHALL invoke the adaptive learning update with the corrected label
4. WHEN the model is updated THEN the System SHALL display a success message indicating the model learned from the feedback
5. WHEN feedback is submitted THEN the System SHALL show the update completion time

### Requirement 5

**User Story:** As a user, I want to see a visual representation of confidence scores, so that I can quickly understand prediction certainty.

#### Acceptance Criteria

1. WHEN prediction results are displayed THEN the System SHALL show a progress bar or chart for confidence scores
2. WHEN confidence is above 80% THEN the System SHALL visually indicate high confidence
3. WHEN confidence is between 50-80% THEN the System SHALL visually indicate medium confidence
4. WHEN confidence is below 50% THEN the System SHALL visually indicate low confidence
5. WHEN the visualization is shown THEN the System SHALL use color coding to represent confidence levels

### Requirement 6

**User Story:** As a user, I want to see my prediction history during the session, so that I can track my testing activities.

#### Acceptance Criteria

1. WHEN predictions are made THEN the System SHALL maintain a session history of all predictions
2. WHEN the history is displayed THEN the System SHALL show email snippet, prediction, confidence, and feedback status
3. WHEN the history list grows THEN the System SHALL display the most recent predictions first
4. WHEN the history contains items THEN the System SHALL limit display to the last 10 predictions
5. WHEN a new session starts THEN the System SHALL clear the previous session history

### Requirement 7

**User Story:** As a user, I want to test the system with example emails, so that I can quickly see how it works without typing.

#### Acceptance Criteria

1. WHEN the interface loads THEN the System SHALL provide at least 3 pre-written example emails
2. WHEN example emails are shown THEN the System SHALL include both phishing and legitimate examples
3. WHEN a user clicks an example THEN the System SHALL populate the email input field with that example
4. WHEN an example is loaded THEN the System SHALL enable the analyze button
5. WHEN examples are displayed THEN the System SHALL clearly label them as "Example Phishing Email" or "Example Legitimate Email"

### Requirement 8

**User Story:** As a user, I want a clean and responsive interface, so that I can use the system comfortably on different screen sizes.

#### Acceptance Criteria

1. WHEN the page loads THEN the System SHALL use a modern CSS framework for styling
2. WHEN viewed on desktop THEN the System SHALL display content in a centered container with appropriate width
3. WHEN viewed on mobile devices THEN the System SHALL adapt layout for smaller screens
4. WHEN interactive elements are displayed THEN the System SHALL provide hover effects and visual feedback
5. WHEN the interface is rendered THEN the System SHALL include a clear title and description of the system

### Requirement 9

**User Story:** As a developer, I want the web application to handle errors gracefully, so that users receive helpful feedback when issues occur.

#### Acceptance Criteria

1. WHEN the model file is missing THEN the System SHALL display an error page with instructions to train the model
2. WHEN a prediction fails THEN the System SHALL show an error message without crashing the application
3. WHEN the model update fails THEN the System SHALL inform the user and suggest troubleshooting steps
4. WHEN network errors occur THEN the System SHALL display appropriate error messages
5. WHEN exceptions are raised THEN the System SHALL log errors to the console for debugging

### Requirement 10

**User Story:** As a user, I want to clear the input form and start fresh, so that I can easily test multiple emails.

#### Acceptance Criteria

1. WHEN the interface is displayed THEN the System SHALL provide a "Clear" or "Reset" button
2. WHEN the clear button is clicked THEN the System SHALL empty the email input field
3. WHEN the form is cleared THEN the System SHALL hide any previous prediction results
4. WHEN reset occurs THEN the System SHALL maintain the session history
5. WHEN the form is cleared THEN the System SHALL return focus to the email input field
