// Global variables
let currentEmail = '';
let currentPrediction = null;

// DOM Elements
const emailInput = document.getElementById('email-input');
const analyzeBtn = document.getElementById('analyze-btn');
const clearBtn = document.getElementById('clear-btn');
const resultsSection = document.getElementById('results');
const predictionDisplay = document.getElementById('prediction-display');
const confidenceBars = document.getElementById('confidence-bars');
const feedbackSection = document.getElementById('feedback-section');
const feedbackYesBtn = document.getElementById('feedback-yes');
const feedbackNoBtn = document.getElementById('feedback-no');
const feedbackMessage = document.getElementById('feedback-message');
const historyList = document.getElementById('history-list');
const charCount = document.getElementById('char-count');
const loadingOverlay = document.getElementById('loading-overlay');

// Initialize event listeners
document.addEventListener('DOMContentLoaded', function() {
    // Example button listeners
    const exampleButtons = document.querySelectorAll('.example-btn');
    exampleButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            loadExample(this.getAttribute('data-email'));
        });
    });

    // Input listeners
    emailInput.addEventListener('input', updateCharCount);
    emailInput.addEventListener('input', validateInput);

    // Button listeners
    analyzeBtn.addEventListener('click', analyzeEmail);
    clearBtn.addEventListener('click', clearForm);
    feedbackYesBtn.addEventListener('click', () => submitFeedback(true));
    feedbackNoBtn.addEventListener('click', () => submitFeedback(false));

    // Keyboard shortcut: Ctrl+Enter to analyze
    emailInput.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'Enter') {
            if (!analyzeBtn.disabled) {
                analyzeEmail();
            }
        }
    });

    // Load initial history
    updateHistory();
});

/**
 * Load example email into textarea
 */
function loadExample(emailText) {
    emailInput.value = emailText;
    updateCharCount();
    validateInput();
    emailInput.focus();
    
    // Scroll to input section
    document.getElementById('input-section').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
    });
}

/**
 * Update character counter
 */
function updateCharCount() {
    const count = emailInput.value.length;
    charCount.textContent = count;
    
    if (count > 4500) {
        charCount.style.color = 'var(--danger-color)';
    } else if (count > 4000) {
        charCount.style.color = 'var(--warning-color)';
    } else {
        charCount.style.color = 'var(--text-secondary)';
    }
}

/**
 * Validate input and enable/disable analyze button
 */
function validateInput() {
    const text = emailInput.value.trim();
    analyzeBtn.disabled = text.length === 0;
}

/**
 * Analyze email - send to backend for prediction
 */
async function analyzeEmail() {
    const emailText = emailInput.value.trim();
    
    if (!emailText) {
        showError('Please enter email text');
        return;
    }

    if (emailText.length > 5000) {
        showError('Email text is too long (max 5000 characters)');
        return;
    }

    // Show loading overlay
    loadingOverlay.style.display = 'flex';

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email_text: emailText })
        });

        if (!response.ok) {
            throw new Error('Prediction request failed');
        }

        const data = await response.json();

        if (!data.success) {
            showError(data.error || 'Prediction failed');
            return;
        }

        // Store current email and prediction
        currentEmail = emailText;
        currentPrediction = data.prediction;

        // Display results
        displayResults(data);

        // Update history
        updateHistory();

        // Scroll to results
        resultsSection.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'center' 
        });

    } catch (error) {
        console.error('Error:', error);
        showError('Network error. Please check your connection and try again.');
    } finally {
        loadingOverlay.style.display = 'none';
    }
}

/**
 * Display prediction results
 */
function displayResults(data) {
    // Show results section
    resultsSection.style.display = 'block';

    // Clear previous feedback message
    feedbackMessage.innerHTML = '';
    feedbackMessage.className = '';

    // Display prediction
    const isPhishing = data.prediction === 1;
    const predictionClass = isPhishing ? 'prediction-phishing' : 'prediction-legitimate';
    const predictionIcon = isPhishing ? '🚨' : '✅';
    
    predictionDisplay.className = predictionClass;
    predictionDisplay.innerHTML = `
        <div style="font-size: 3rem; margin-bottom: 10px;">${predictionIcon}</div>
        <div>This email is: <strong>${data.prediction_label}</strong></div>
    `;

    // Display confidence bars
    displayConfidenceBars(data.confidence);

    // Show feedback buttons
    feedbackSection.style.display = 'block';
    feedbackYesBtn.disabled = false;
    feedbackNoBtn.disabled = false;
}

/**
 * Display confidence bars
 */
function displayConfidenceBars(confidence) {
    confidenceBars.innerHTML = `
        <div class="confidence-item">
            <div class="confidence-label">
                <span>✅ Legitimate</span>
                <span>${confidence.legitimate}%</span>
            </div>
            <div class="confidence-bar-container">
                <div class="confidence-bar legitimate ${getConfidenceClass(confidence.legitimate)}" 
                     style="width: ${confidence.legitimate}%">
                </div>
            </div>
        </div>
        <div class="confidence-item">
            <div class="confidence-label">
                <span>🚨 Phishing</span>
                <span>${confidence.phishing}%</span>
            </div>
            <div class="confidence-bar-container">
                <div class="confidence-bar phishing ${getConfidenceClass(confidence.phishing)}" 
                     style="width: ${confidence.phishing}%">
                </div>
            </div>
        </div>
    `;
}

/**
 * Get confidence level class
 */
function getConfidenceClass(confidence) {
    if (confidence >= 80) return 'confidence-high';
    if (confidence >= 50) return 'confidence-medium';
    return 'confidence-low';
}

/**
 * Submit feedback
 */
async function submitFeedback(isCorrect) {
    // Disable feedback buttons
    feedbackYesBtn.disabled = true;
    feedbackNoBtn.disabled = true;

    try {
        const response = await fetch('/feedback', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                email_text: currentEmail,
                prediction: currentPrediction,
                is_correct: isCorrect
            })
        });

        if (!response.ok) {
            throw new Error('Feedback request failed');
        }

        const data = await response.json();

        if (!data.success) {
            showError(data.error || 'Feedback submission failed');
            feedbackYesBtn.disabled = false;
            feedbackNoBtn.disabled = false;
            return;
        }

        // Display feedback message
        displayFeedbackMessage(data, isCorrect);

        // Update history
        updateHistory();

    } catch (error) {
        console.error('Error:', error);
        showError('Network error. Please try again.');
        feedbackYesBtn.disabled = false;
        feedbackNoBtn.disabled = false;
    }
}

/**
 * Display feedback message
 */
function displayFeedbackMessage(data, isCorrect) {
    feedbackMessage.className = isCorrect ? 'info' : 'success';
    
    if (data.updated) {
        feedbackMessage.innerHTML = `
            <div style="font-size: 1.5rem; margin-bottom: 10px;">🎓</div>
            <div><strong>${data.message}</strong></div>
            <div style="margin-top: 10px; font-size: 0.9rem;">
                Corrected to: <strong>${data.corrected_label}</strong><br>
                Update time: <strong>${data.update_time}s</strong>
            </div>
        `;
    } else {
        feedbackMessage.innerHTML = `
            <div style="font-size: 1.5rem; margin-bottom: 10px;">👍</div>
            <div>${data.message}</div>
        `;
    }
}

/**
 * Update session history
 */
async function updateHistory() {
    try {
        const response = await fetch('/history');
        
        if (!response.ok) {
            throw new Error('Failed to fetch history');
        }

        const data = await response.json();

        if (!data.success) {
            return;
        }

        displayHistory(data.history);

    } catch (error) {
        console.error('Error fetching history:', error);
    }
}

/**
 * Display history items
 */
function displayHistory(history) {
    if (history.length === 0) {
        historyList.innerHTML = '<p class="no-history">No predictions yet. Try analyzing an email above!</p>';
        return;
    }

    historyList.innerHTML = history.map(item => {
        const predictionClass = item.prediction === 'Phishing' ? 'phishing' : 'legitimate';
        const feedbackClass = item.feedback;
        const feedbackText = item.feedback === 'correct' ? '✓ Correct' : 
                            item.feedback === 'corrected' ? `✗ Corrected to ${item.corrected_label}` : 
                            '⏳ Pending';
        
        const timestamp = new Date(item.timestamp).toLocaleString();

        return `
            <div class="history-item ${predictionClass}">
                <div class="history-header">
                    <span class="history-prediction ${predictionClass}">
                        ${item.prediction === 'Phishing' ? '🚨' : '✅'} ${item.prediction}
                    </span>
                    <span class="history-confidence">${item.confidence}% confidence</span>
                </div>
                <div class="history-email">"${item.email_snippet}"</div>
                <div class="history-footer">
                    <span class="history-feedback ${feedbackClass}">${feedbackText}</span>
                    <span>${timestamp}</span>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Clear form
 */
function clearForm() {
    emailInput.value = '';
    updateCharCount();
    validateInput();
    resultsSection.style.display = 'none';
    feedbackMessage.innerHTML = '';
    emailInput.focus();
}

/**
 * Show error message
 */
function showError(message) {
    alert(message);
}
