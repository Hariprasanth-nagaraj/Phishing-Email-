# Requirements Document

## Introduction

This document specifies the requirements for implementing an Adaptive Micro-Learning capability in the existing Phishing Email Detection system. The feature enables the machine learning model to continuously learn from user feedback on misclassified emails without requiring full retraining cycles. This addresses the real-world challenge where organizations encounter new phishing variants daily and need rapid adaptation to company-specific threats (e.g., CEO name spoofing, internal terminology) without waiting for weekly retraining cycles.

## Glossary

- **System**: The Phishing Email Detection Machine Learning System
- **SGDClassifier**: Stochastic Gradient Descent Classifier, a scikit-learn algorithm supporting incremental learning
- **partial_fit()**: A method that allows incremental model updates with single samples
- **TF-IDF Vectorizer**: Term Frequency-Inverse Document Frequency text vectorization component
- **Model Pickle File**: Serialized machine learning model stored at models/phishing_detector.pkl
- **Vectorizer Pickle File**: Serialized TF-IDF vectorizer stored at data/preprocessed_data.pkl
- **User Feedback**: Binary correction signal (correct/incorrect) provided by users after prediction
- **Micro-Learning**: Incremental learning from individual samples without batch retraining
- **Prediction Confidence**: Probability score indicating model certainty in classification

## Requirements

### Requirement 1

**User Story:** As a system administrator, I want the model to use an incremental learning algorithm, so that it can be updated with individual feedback samples without full retraining.

#### Acceptance Criteria

1. WHEN the training script executes THEN the System SHALL use SGDClassifier with loss='log_loss', penalty='l2', max_iter=1000, tol=1e-3, and random_state=42
2. WHEN the model training completes THEN the System SHALL achieve 97-98% accuracy on the test set
3. WHEN the model is saved THEN the System SHALL serialize the SGDClassifier to the Model Pickle File
4. WHEN training completes THEN the System SHALL display both training accuracy and testing accuracy
5. WHEN the data is split THEN the System SHALL maintain the 75/25 train-test split ratio

### Requirement 2

**User Story:** As a developer, I want a dedicated module for updating the model with feedback, so that I can integrate adaptive learning into various system components.

#### Acceptance Criteria

1. WHEN the update module is invoked with email text and user label THEN the System SHALL load the existing Model Pickle File and Vectorizer Pickle File
2. WHEN the email text is provided THEN the System SHALL transform it using the TF-IDF Vectorizer without retraining the vectorizer
3. WHEN partial_fit() is called THEN the System SHALL provide classes=[0, 1] parameter to ensure binary classification
4. WHEN the model update completes THEN the System SHALL save the updated model to the Model Pickle File
5. WHEN the update succeeds THEN the System SHALL complete the operation in less than 0.1 seconds
6. WHEN the update function is called THEN the System SHALL accept parameters for email_text (string), user_label (integer 0 or 1), model_path (string), and vectorizer_path (string)

### Requirement 3

**User Story:** As an end user, I want to provide feedback on incorrect predictions interactively, so that the system learns from its mistakes immediately.

#### Acceptance Criteria

1. WHEN a prediction is displayed THEN the System SHALL prompt the user with "Was this prediction CORRECT? (y/n): "
2. WHEN the user enters 'n' THEN the System SHALL invert the predicted label (1 to 0 or 0 to 1)
3. WHEN the user provides negative feedback THEN the System SHALL invoke the update_model_with_feedback function with the corrected label
4. WHEN the model update completes THEN the System SHALL display a confirmation message indicating the model was updated
5. WHEN the user enters 'y' THEN the System SHALL display "Great! The model's prediction was accurate."
6. WHEN the user enters invalid input THEN the System SHALL handle it gracefully without crashing

### Requirement 4

**User Story:** As a data scientist, I want to verify model improvement after feedback, so that I can validate the adaptive learning mechanism is working correctly.

#### Acceptance Criteria

1. WHEN 50 feedback samples are provided THEN the System SHALL demonstrate accuracy improvement of 0.5-0.7 percentage points
2. WHEN 100 feedback samples are provided THEN the System SHALL achieve 99%+ accuracy approaching the Random Forest baseline
3. WHEN the same misclassified email is predicted again THEN the System SHALL show improved Prediction Confidence
4. WHEN the Model Pickle File is updated THEN the System SHALL modify the file timestamp to reflect the change

### Requirement 5

**User Story:** As a system maintainer, I want comprehensive documentation of the adaptive learning feature, so that users understand how to utilize and benefit from continuous learning.

#### Acceptance Criteria

1. WHEN the README is updated THEN the System SHALL include a new section titled "Step 5: Adaptive Learning (NEW!)"
2. WHEN users read the documentation THEN the System SHALL explain that updates take less than 0.1 seconds versus 5 minutes for full retraining
3. WHEN the documentation describes usage THEN the System SHALL provide the command "python src/predict.py" for interactive predictions
4. WHEN the documentation lists benefits THEN the System SHALL include learning organization-specific patterns and memory efficiency
5. WHEN the documentation provides examples THEN the System SHALL include the command "python src/update_model.py" for testing adaptive learning

### Requirement 6

**User Story:** As a developer, I want backward compatibility with existing system components, so that the adaptive learning feature integrates seamlessly without breaking current functionality.

#### Acceptance Criteria

1. WHEN the SGDClassifier is implemented THEN the System SHALL maintain the same pickle file structure as the Random Forest implementation
2. WHEN preprocessing is executed THEN the System SHALL continue to function unchanged with the new model
3. WHEN predictions are made THEN the System SHALL load models using the same file paths as before
4. WHEN the vectorizer is used THEN the System SHALL only transform new data without retraining
5. WHEN existing scripts are run THEN the System SHALL execute preprocess.py, train.py, and predict.py without errors

### Requirement 7

**User Story:** As a quality assurance engineer, I want the update module to be independently testable, so that I can verify adaptive learning functionality in isolation.

#### Acceptance Criteria

1. WHEN the update_model.py module is executed directly THEN the System SHALL run a test case with a sample phishing email
2. WHEN the module contains functions THEN the System SHALL include docstrings explaining purpose and parameters
3. WHEN the test case executes THEN the System SHALL demonstrate successful model update with printed confirmation
4. WHEN the module is imported THEN the System SHALL expose the update_model_with_feedback function for external use

### Requirement 8

**User Story:** As a security analyst, I want the system to handle edge cases in user feedback, so that the adaptive learning remains robust under various input conditions.

#### Acceptance Criteria

1. WHEN the model file does not exist THEN the System SHALL raise an informative error message
2. WHEN the vectorizer file is missing THEN the System SHALL raise an informative error message
3. WHEN an empty email text is provided THEN the System SHALL handle it gracefully without crashing
4. WHEN an invalid user_label is provided THEN the System SHALL validate it is 0 or 1
5. WHEN file I/O errors occur THEN the System SHALL provide clear error messages indicating the failure reason
