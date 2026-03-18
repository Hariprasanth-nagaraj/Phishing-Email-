# Implementation Plan: Adaptive Micro-Learning

## Overview
This plan implements adaptive micro-learning capability for the Phishing Email Detection system, enabling the model to learn from individual user feedback samples without full retraining cycles.

---

## Tasks

- [x] 1. Modify training script to use SGDClassifier with incremental learning


  - Replace RandomForestClassifier with SGDClassifier in src/train.py
  - Configure SGDClassifier with: loss='log_loss', penalty='l2', max_iter=1000, tol=1e-3, random_state=42
  - Update train-test split to 75/25 (test_size=0.25 instead of 0.2)
  - Display both training accuracy and testing accuracy
  - Verify model achieves 97-98% baseline accuracy
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [ ]* 1.1 Write property test for SGDClassifier configuration
  - **Property 1: Vectorizer Immutability**
  - **Validates: Requirements 2.2, 6.4**

- [x] 2. Create update_model.py module for incremental learning


  - Create new file src/update_model.py
  - Implement update_model_with_feedback() function with parameters: email_text, user_label, model_path, vectorizer_path
  - Load model and vectorizer from pickle files
  - Transform email text using vectorizer.transform() (never retrain vectorizer)
  - Call model.partial_fit() with classes=[0, 1] parameter
  - Save updated model back to pickle file
  - Add input validation for user_label (must be 0 or 1) and email_text (non-empty)
  - Add error handling for FileNotFoundError, pickle.UnpicklingError, PermissionError
  - Ensure update completes in <0.1 seconds
  - Include docstrings explaining function purpose and parameters
  - Add main block with test case using sample phishing email
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 7.1, 7.2, 7.3, 8.1, 8.2, 8.3, 8.4, 8.5_

- [ ]* 2.1 Write property test for label inversion
  - **Property 2: Label Inversion Correctness**
  - **Validates: Requirements 3.2**

- [ ]* 2.2 Write unit tests for update_model.py
  - Test successful model update with valid inputs
  - Test file loading and saving operations
  - Test execution time is under 0.1 seconds
  - Test missing model file raises FileNotFoundError
  - Test missing vectorizer file raises FileNotFoundError
  - Test empty email text raises ValueError
  - Test invalid user_label values raise ValueError
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 8.1, 8.2, 8.3, 8.4_

- [x] 3. Enhance predict.py with interactive feedback loop


  - Modify predict_email() to return both prediction and confidence score
  - Add visual separator lines after prediction display
  - Add prompt: "Was this prediction CORRECT? (y/n): "
  - Handle 'y' input: display "Great! The model's prediction was accurate."
  - Handle 'n' input: invert predicted label (0→1, 1→0)
  - Import and call update_model_with_feedback() with corrected label
  - Display confirmation message with corrected label after update
  - Handle invalid input gracefully with appropriate message
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

- [ ]* 3.1 Write property test for confidence improvement
  - **Property 3: Confidence Improvement After Feedback**
  - **Validates: Requirements 4.3**

- [ ]* 3.2 Write property test for invalid input handling
  - **Property 4: Graceful Invalid Input Handling**
  - **Validates: Requirements 3.6**

- [ ]* 3.3 Write unit tests for enhanced predict.py
  - Test prompt message is displayed
  - Test 'y' input shows confirmation message
  - Test 'n' input triggers update function
  - Test invalid input is handled gracefully
  - Test label inversion logic (0→1, 1→0)
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

- [x] 4. Checkpoint - Verify adaptive learning functionality


  - Run python src/preprocess.py to ensure data is preprocessed
  - Run python src/train.py and verify SGDClassifier achieves 97-98% accuracy
  - Run python src/update_model.py to test standalone update functionality
  - Run python src/predict.py and test interactive feedback loop
  - Verify model file timestamp changes after feedback
  - Ensure all tests pass, ask the user if questions arise

- [x] 5. Update README.md with adaptive learning documentation


  - Add new section "Step 5: Adaptive Learning (NEW!)" after Step 4
  - Explain that updates take <0.1 seconds vs 5 minutes for full retraining
  - Document command: python src/predict.py for interactive predictions with feedback
  - List benefits: learns organization-specific patterns, memory efficient, rapid adaptation
  - Document command: python src/update_model.py  for testing adaptive learning
  - Add explanation of how the feedback loop works
  - Include example workflow showing prediction → feedback → update cycle
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [ ]* 5.1 Write integration tests for full workflow
  - Test complete workflow: preprocess → train → predict → update
  - Test backward compatibility with existing scripts
  - Test model file timestamp changes after update
  - Verify accuracy improvement after 50 feedback samples (0.5-0.7% improvement)
  - Verify accuracy reaches 99%+ after 100 feedback samples
  - _Requirements: 4.1, 4.2, 4.3, 4.4, 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 6. Final Checkpoint - Comprehensive validation



  - Run all unit tests and verify they pass
  - Run all property-based tests with 100+ iterations
  - Verify code coverage >90%
  - Test complete user workflow end-to-end
  - Verify backward compatibility with existing functionality
  - Ensure all tests pass, ask the user if questions arise
