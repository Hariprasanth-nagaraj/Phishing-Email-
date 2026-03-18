# Design Document: Adaptive Micro-Learning for Phishing Email Detection

## Overview

This design document outlines the implementation of an adaptive micro-learning capability for the existing Phishing Email Detection system. The solution replaces the batch-learning Random Forest classifier with an incremental-learning SGDClassifier, enabling the model to update itself from individual user feedback samples in under 0.1 seconds without requiring full dataset retraining.

The design maintains backward compatibility with existing preprocessing and prediction pipelines while introducing a new feedback loop mechanism and dedicated update module. This approach addresses the real-world challenge of rapidly adapting to organization-specific phishing patterns (CEO spoofing, internal terminology, emerging threat variants) without waiting for scheduled retraining cycles.

**Key Design Principles:**
- Incremental learning over batch retraining
- Minimal latency for feedback incorporation (<0.1s)
- Backward compatibility with existing pickle file structure
- Memory efficiency (one sample at a time)
- Separation of concerns (update logic isolated in dedicated module)

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interaction Layer                    │
│  ┌────────────────┐              ┌──────────────────────┐   │
│  │  predict.py    │              │  update_model.py     │   │
│  │  (Interactive) │              │  (Standalone Test)   │   │
│  └────────┬───────┘              └──────────┬───────────┘   │
│           │                                  │               │
└───────────┼──────────────────────────────────┼───────────────┘
            │                                  │
            ▼                                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    Core ML Components                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         update_model_with_feedback()                 │   │
│  │  - Load model & vectorizer                           │   │
│  │  - Transform email text                              │   │
│  │  - Call partial_fit()                                │   │
│  │  - Save updated model                                │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌──────────────┐         ┌─────────────────────────────┐  │
│  │  train.py    │         │  SGDClassifier              │  │
│  │  (Modified)  │────────▶│  - loss='log_loss'          │  │
│  │              │         │  - penalty='l2'             │  │
│  └──────────────┘         │  - supports partial_fit()   │  │
│                           └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
            │                                  │
            ▼                                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    Persistence Layer                         │
│  ┌──────────────────────┐    ┌──────────────────────────┐  │
│  │ phishing_detector.pkl│    │ preprocessed_data.pkl    │  │
│  │ (SGDClassifier)      │    │ (X, y, TfidfVectorizer)  │  │
│  └──────────────────────┘    └──────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

**Initial Training Flow:**
1. preprocess.py → Load CSV → TF-IDF vectorization → Save (X, y, vectorizer)
2. train.py → Load preprocessed data → Train SGDClassifier → Save model
3. Model achieves 97-98% baseline accuracy

**Prediction with Feedback Flow:**
1. predict.py → Load model & vectorizer → Transform email → Predict
2. Display prediction → Prompt user for feedback
3. If incorrect → Flip label → Call update_model_with_feedback()
4. Update module → Load model → partial_fit() → Save model
5. Confirmation message displayed

**Standalone Update Flow:**
1. update_model.py → Define test email & label
2. Call update_model_with_feedback()
3. Model updated and saved
4. Success message printed

## Components and Interfaces

### 1. Modified Training Component (src/train.py)

**Purpose:** Train initial SGDClassifier model with incremental learning capability

**Interface:**
```python
def train_model(data_file: str, model_file: str) -> None
```

**Key Changes:**
- Replace `RandomForestClassifier` with `SGDClassifier`
- Configure: `loss='log_loss'`, `penalty='l2'`, `max_iter=1000`, `tol=1e-3`, `random_state=42`
- Print both training and testing accuracy
- Maintain 75/25 train-test split (test_size=0.25)
- Save model to same pickle file path

**Dependencies:**
- sklearn.linear_model.SGDClassifier
- sklearn.model_selection.train_test_split
- sklearn.metrics.accuracy_score
- pickle

### 2. New Update Module (src/update_model.py)

**Purpose:** Provide reusable function for incremental model updates from user feedback

**Interface:**
```python
def update_model_with_feedback(
    email_text: str,
    user_label: int,
    model_path: str = 'models/phishing_detector.pkl',
    vectorizer_path: str = 'data/preprocessed_data.pkl'
) -> None
```

**Parameters:**
- `email_text`: Raw email content string
- `user_label`: Corrected label (0=legitimate, 1=phishing)
- `model_path`: Path to serialized SGDClassifier
- `vectorizer_path`: Path to serialized TF-IDF vectorizer

**Behavior:**
1. Load model from pickle file
2. Load vectorizer from pickle file (extract from tuple)
3. Transform email_text using vectorizer.transform()
4. Call model.partial_fit(X_new, [user_label], classes=[0, 1])
5. Save updated model back to pickle file
6. Print success message with label information

**Critical Implementation Details:**
- MUST pass `classes=[0, 1]` to partial_fit() every time
- Vectorizer is NEVER retrained, only used for transform()
- File I/O must handle potential errors gracefully
- Update operation must complete in <0.1 seconds

**Main Block:**
- Includes test case with sample phishing email
- Demonstrates standalone execution
- Validates update functionality

### 3. Enhanced Prediction Component (src/predict.py)

**Purpose:** Interactive prediction with user feedback loop

**Modified Interface:**
```python
def predict_email(
    model_file: str,
    vectorizer_file: str,
    email_text: str
) -> str
```

**New Feedback Loop Logic:**
```python
# After prediction display
print("\n" + "="*50)
print("ADAPTIVE LEARNING FEATURE")
print("="*50)
feedback = input("Was this prediction CORRECT? (y/n): ").strip().lower()

if feedback == 'n':
    corrected_label = 0 if prediction[0] == 1 else 1
    from update_model import update_model_with_feedback
    update_model_with_feedback(email_text, corrected_label, model_file, vectorizer_file)
    print(f"✓ Model updated with corrected label: {'Phishing' if corrected_label == 1 else 'Legitimate'}")
elif feedback == 'y':
    print("Great! The model's prediction was accurate.")
else:
    print("Invalid input. No update performed.")
```

**Key Features:**
- Clear visual separation with separator lines
- Intuitive y/n prompt
- Automatic label inversion on negative feedback
- Import update function dynamically
- Graceful handling of invalid input

### 4. Preprocessing Component (src/preprocess.py)

**Status:** No changes required

**Rationale:** TF-IDF vectorization and data preprocessing remain identical. The vectorizer must be preserved exactly as-is for compatibility with incremental updates.

## Data Models

### Model Pickle File Structure

**File:** `models/phishing_detector.pkl`

**Content:** Serialized SGDClassifier object

**Properties:**
- loss='log_loss' (enables probability predictions)
- penalty='l2' (L2 regularization)
- max_iter=1000
- tol=1e-3
- random_state=42
- Trained on TF-IDF features
- Supports partial_fit() for incremental updates

### Vectorizer Pickle File Structure

**File:** `data/preprocessed_data.pkl`

**Content:** Tuple of (X, y, vectorizer)
- X: numpy array of TF-IDF features (training data)
- y: numpy array of labels (training data)
- vectorizer: Fitted TfidfVectorizer object

**Critical Constraint:** The vectorizer MUST NOT be retrained during updates. Only the transform() method should be called on new email text.

### Feedback Data Model

**Structure:**
```python
{
    'email_text': str,      # Raw email content
    'user_label': int,      # 0 or 1
    'timestamp': float      # Time of update (implicit via file modification)
}
```

**Note:** Feedback is not accumulated in a separate file. Each feedback sample immediately updates the model via partial_fit(), making the system memory-efficient.

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Vectorizer Immutability

*For any* email text transformation during model updates, the TF-IDF vectorizer's vocabulary and internal state should remain unchanged before and after the transform() operation.

**Rationale:** The vectorizer is trained once during preprocessing on the full dataset. During incremental updates, we only transform new text using the existing vocabulary. Retraining the vectorizer would break feature space consistency and invalidate the model's learned weights.

**Validates: Requirements 2.2, 6.4**

### Property 2: Label Inversion Correctness

*For any* predicted label (0 or 1), when a user provides negative feedback, the corrected label should be the logical inverse of the prediction (0 becomes 1, 1 becomes 0).

**Rationale:** Negative feedback means the prediction was wrong, so the correct label must be the opposite class. This property ensures the feedback loop correctly interprets user corrections.

**Validates: Requirements 3.2**

### Property 3: Confidence Improvement After Feedback

*For any* misclassified email that receives corrective feedback, when the same email is predicted again after the model update, the prediction confidence for the correct class should be higher than before the update.

**Rationale:** This validates that partial_fit() is actually learning from the feedback. If confidence doesn't improve, the incremental learning mechanism is not working correctly. This is the core property that proves adaptive learning effectiveness.

**Validates: Requirements 4.3**

### Property 4: Graceful Invalid Input Handling

*For any* user input to the feedback prompt that is not 'y' or 'n', the system should continue execution without raising exceptions and should provide appropriate feedback to the user.

**Rationale:** Robust systems handle unexpected inputs gracefully. This property ensures the interactive feedback loop doesn't crash on typos or unexpected user behavior.

**Validates: Requirements 3.6**

## Error Handling

### File I/O Errors

**Strategy:** Wrap all pickle file operations in try-except blocks

**Error Scenarios:**
1. Model file not found → FileNotFoundError with message: "Model file not found at {path}. Please train the model first using train.py"
2. Vectorizer file not found → FileNotFoundError with message: "Vectorizer file not found at {path}. Please run preprocess.py first"
3. Corrupted pickle file → pickle.UnpicklingError with message: "Failed to load {file}. File may be corrupted"
4. Permission denied → PermissionError with message: "Cannot write to {path}. Check file permissions"

**Implementation:**
```python
try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
except FileNotFoundError:
    raise FileNotFoundError(f"Model file not found at {model_path}. Please train the model first.")
except pickle.UnpicklingError:
    raise pickle.UnpicklingError(f"Failed to load model from {model_path}. File may be corrupted.")
```

### Input Validation Errors

**Strategy:** Validate inputs before processing

**Validation Rules:**
1. `user_label` must be 0 or 1 → ValueError: "user_label must be 0 (legitimate) or 1 (phishing), got {value}"
2. `email_text` must be non-empty string → ValueError: "email_text cannot be empty"
3. File paths must be strings → TypeError: "Path must be a string, got {type}"

**Implementation:**
```python
if user_label not in [0, 1]:
    raise ValueError(f"user_label must be 0 or 1, got {user_label}")
if not isinstance(email_text, str) or len(email_text.strip()) == 0:
    raise ValueError("email_text must be a non-empty string")
```

### Model Update Errors

**Strategy:** Validate model state before and after updates

**Error Scenarios:**
1. Model doesn't support partial_fit → AttributeError with message: "Model does not support incremental learning. Use SGDClassifier"
2. Classes parameter missing → ValueError from sklearn with clear context
3. Feature dimension mismatch → ValueError: "Email features don't match model's expected dimensions"

**Implementation:**
```python
if not hasattr(model, 'partial_fit'):
    raise AttributeError("Model does not support incremental learning. Please retrain with SGDClassifier.")
```

### User Input Errors

**Strategy:** Provide clear prompts and handle all input cases

**Handling:**
```python
feedback = input("Was this prediction CORRECT? (y/n): ").strip().lower()
if feedback == 'n':
    # Update model
elif feedback == 'y':
    # Confirm accuracy
else:
    print(f"Invalid input '{feedback}'. Please enter 'y' or 'n'. No update performed.")
```

## Testing Strategy

### Unit Testing Approach

Unit tests will verify specific examples, edge cases, and integration points:

**Test Coverage:**
1. **Model Configuration Tests**
   - Verify SGDClassifier is instantiated with correct parameters
   - Verify model achieves 97-98% accuracy on test set
   - Verify model is saved to correct pickle file path

2. **Update Function Tests**
   - Test successful model update with valid inputs
   - Test file loading and saving operations
   - Test execution time is under 0.1 seconds
   - Test function signature accepts all required parameters

3. **Feedback Loop Tests**
   - Test prompt message is displayed
   - Test 'y' input shows confirmation message
   - Test 'n' input triggers update function
   - Test invalid input is handled gracefully

4. **Integration Tests**
   - Test full workflow: preprocess → train → predict → update
   - Test backward compatibility with existing scripts
   - Test model file timestamp changes after update

5. **Edge Case Tests**
   - Test missing model file raises appropriate error
   - Test missing vectorizer file raises appropriate error
   - Test empty email text handling
   - Test invalid user_label values (2, -1, 'phishing', etc.)
   - Test file permission errors

**Testing Framework:** pytest (standard Python testing framework)

**Test File Structure:**
```
tests/
├── test_train.py           # Unit tests for training
├── test_update_model.py    # Unit tests for update module
├── test_predict.py         # Unit tests for prediction with feedback
└── test_integration.py     # End-to-end integration tests
```

### Property-Based Testing Approach

Property-based tests will verify universal properties across many randomly generated inputs using **Hypothesis** (Python's leading PBT library).

**Configuration:**
- Minimum 100 iterations per property test
- Use Hypothesis strategies for generating test data
- Each property test tagged with design document reference

**Property Test Coverage:**

**Property Test 1: Vectorizer Immutability**
- **Tag:** `# Feature: adaptive-micro-learning, Property 1: Vectorizer immutability`
- **Strategy:** Generate random email strings (varying length, content, special characters)
- **Test Logic:**
  1. Load vectorizer and capture vocabulary hash
  2. Transform random email text
  3. Verify vocabulary hash unchanged
  4. Verify vectorizer.vocabulary_ dict is identical
- **Validates:** Requirements 2.2, 6.4

**Property Test 2: Label Inversion Correctness**
- **Tag:** `# Feature: adaptive-micro-learning, Property 2: Label inversion correctness`
- **Strategy:** Generate random predictions (0 or 1)
- **Test Logic:**
  1. For each predicted label, compute inverted label
  2. Verify: if pred == 0 then inverted == 1
  3. Verify: if pred == 1 then inverted == 0
  4. Verify: inverted == (1 - pred)
- **Validates:** Requirements 3.2

**Property Test 3: Confidence Improvement After Feedback**
- **Tag:** `# Feature: adaptive-micro-learning, Property 3: Confidence improvement after feedback`
- **Strategy:** Generate random email texts and labels
- **Test Logic:**
  1. Make initial prediction and capture confidence score
  2. Provide corrective feedback via update_model_with_feedback()
  3. Make prediction again on same email
  4. Verify confidence for correct class increased
  5. Verify prediction changed to correct label (or confidence improved if already correct)
- **Validates:** Requirements 4.3
- **Note:** This is the critical property proving adaptive learning works

**Property Test 4: Graceful Invalid Input Handling**
- **Tag:** `# Feature: adaptive-micro-learning, Property 4: Graceful invalid input handling`
- **Strategy:** Generate random strings (not 'y' or 'n')
- **Test Logic:**
  1. Simulate user input with random invalid strings
  2. Verify no exceptions raised
  3. Verify appropriate message displayed
  4. Verify model not updated
- **Validates:** Requirements 3.6

**Hypothesis Configuration Example:**
```python
from hypothesis import given, strategies as st, settings

@settings(max_examples=100)
@given(email_text=st.text(min_size=10, max_size=500))
def test_vectorizer_immutability(email_text):
    # Feature: adaptive-micro-learning, Property 1: Vectorizer immutability
    # Test implementation here
    pass
```

### Testing Best Practices

1. **Isolation:** Each test should be independent and not rely on shared state
2. **Fixtures:** Use pytest fixtures for common setup (loading models, creating test data)
3. **Mocking:** Mock file I/O operations where appropriate to speed up tests
4. **Coverage:** Aim for >90% code coverage across all modules
5. **CI Integration:** Tests should run automatically on commits
6. **Performance:** Unit tests should complete in <5 seconds, property tests in <30 seconds

### Validation Metrics

**Success Criteria:**
- All unit tests pass
- All property tests pass with 100 iterations
- Code coverage >90%
- Initial SGD accuracy: 97-98%
- After 50 feedback samples: 98.5% (+0.5-0.7%)
- After 100 feedback samples: 99%+ (approaching RF baseline)
- Update time per sample: <0.1 seconds

## Implementation Notes

### Critical Implementation Details

1. **SGDClassifier Configuration:**
   - `loss='log_loss'` is essential for probability predictions (needed for confidence scores)
   - `penalty='l2'` provides regularization to prevent overfitting on feedback samples
   - `random_state=42` ensures reproducibility for testing

2. **partial_fit() Usage:**
   - MUST include `classes=[0, 1]` parameter on EVERY call
   - Accepts single sample: `X_new` shape should be (1, n_features)
   - Label should be passed as list: `[user_label]` not just `user_label`

3. **Vectorizer Handling:**
   - Load from tuple: `_, _, vectorizer = pickle.load(f)`
   - Only use `transform()`, never `fit_transform()`
   - Vectorizer vocabulary is frozen after initial training

4. **File Path Consistency:**
   - Model: `models/phishing_detector.pkl`
   - Vectorizer: `data/preprocessed_data.pkl`
   - Maintain same paths as original implementation

5. **Performance Optimization:**
   - Load model/vectorizer once if making multiple predictions
   - Use `toarray()` only when necessary (SGDClassifier accepts sparse matrices)
   - Minimize file I/O operations

### Backward Compatibility Considerations

1. **Pickle File Format:** SGDClassifier pickle files are compatible with the same loading code as RandomForest
2. **Function Signatures:** predict_email() maintains same signature
3. **Script Execution:** All existing commands (`python src/train.py`, etc.) work unchanged
4. **Data Format:** Preprocessed data format remains identical

### Deployment Considerations

1. **Model Versioning:** Consider adding version metadata to pickle files for future updates
2. **Backup Strategy:** Backup model before updates in production environments
3. **Monitoring:** Log update frequency and accuracy trends
4. **Rollback:** Keep previous model version for quick rollback if needed

### Future Enhancements

1. **Batch Feedback:** Support updating with multiple feedback samples at once
2. **Confidence Thresholds:** Only request feedback when confidence is low
3. **Feedback History:** Log all feedback for analysis and model retraining
4. **A/B Testing:** Compare adaptive model performance against static baseline
5. **Active Learning:** Intelligently select which predictions to request feedback on

## Security Considerations

1. **Input Sanitization:** Validate all user inputs to prevent injection attacks
2. **File Permissions:** Ensure model files have appropriate read/write permissions
3. **Path Traversal:** Validate file paths to prevent directory traversal attacks
4. **Pickle Security:** Be aware that pickle files can execute arbitrary code - only load from trusted sources
5. **Rate Limiting:** Consider limiting update frequency to prevent model poisoning attacks

## Performance Benchmarks

**Expected Performance Metrics:**

| Operation | Time | Memory |
|-----------|------|--------|
| Initial Training | ~5 minutes | ~500MB |
| Single Prediction | <0.01s | ~50MB |
| Model Update (partial_fit) | <0.1s | ~50MB |
| Load Model | <0.5s | ~50MB |
| Transform Email | <0.01s | ~10MB |

**Scalability:**
- System can handle 1000+ updates per hour
- Model size remains constant (~5-10MB)
- No data accumulation required
- Memory footprint stable over time
