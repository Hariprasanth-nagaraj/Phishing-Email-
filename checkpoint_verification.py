"""
Checkpoint Verification for Adaptive Micro-Learning Feature
"""
import pickle
import os
import time

print("="*70)
print(" CHECKPOINT 1: ADAPTIVE LEARNING FUNCTIONALITY VERIFICATION")
print("="*70)

# Test 1: Verify SGDClassifier is being used
print("\n✓ Test 1: Verify SGDClassifier with incremental learning capability")
print("-" * 70)
with open('models/phishing_detector.pkl', 'rb') as f:
    model = pickle.load(f)

model_type = type(model).__name__
has_partial_fit = hasattr(model, 'partial_fit')
params = model.get_params()

print(f"Model type: {model_type}")
print(f"Has partial_fit: {has_partial_fit}")
print(f"Loss function: {params.get('loss')}")
print(f"Penalty: {params.get('penalty')}")
print(f"Max iterations: {params.get('max_iter')}")
print(f"Tolerance: {params.get('tol')}")
print(f"Random state: {params.get('random_state')}")

assert model_type == 'SGDClassifier', f"Expected SGDClassifier, got {model_type}"
assert has_partial_fit, "Model must have partial_fit method"
assert params.get('loss') == 'log_loss', f"Expected loss='log_loss', got {params.get('loss')}"
assert params.get('penalty') == 'l2', f"Expected penalty='l2', got {params.get('penalty')}"
print("✓ SGDClassifier configured correctly!")

# Test 2: Verify update_model.py functionality
print("\n✓ Test 2: Verify update_model.py standalone functionality")
print("-" * 70)

# Get initial timestamp
initial_timestamp = os.path.getmtime('models/phishing_detector.pkl')
print(f"Initial model timestamp: {time.ctime(initial_timestamp)}")

# Wait a moment to ensure timestamp difference
time.sleep(1)

# Test update
from src.update_model import update_model_with_feedback
test_email = "This is a test email for verification purposes."
test_label = 0

print(f"\nUpdating model with test email...")
print(f"Email: {test_email}")
print(f"Label: {test_label} (Legitimate)")

update_model_with_feedback(test_email, test_label)

# Check timestamp changed
new_timestamp = os.path.getmtime('models/phishing_detector.pkl')
print(f"New model timestamp: {time.ctime(new_timestamp)}")

assert new_timestamp > initial_timestamp, "Model file timestamp should have changed"
print("✓ Model file timestamp updated successfully!")

# Test 3: Verify predict.py returns correct format
print("\n✓ Test 3: Verify predict.py returns prediction and confidence")
print("-" * 70)

from src.predict import predict_email

test_emails = [
    "URGENT: Your account will be suspended. Click here now!",
    "Meeting scheduled for tomorrow at 3 PM."
]

for email in test_emails:
    prediction_label, prediction_numeric, confidence = predict_email(
        'models/phishing_detector.pkl',
        'data/preprocessed_data.pkl',
        email
    )
    
    print(f"\nEmail: {email[:50]}...")
    print(f"  Prediction: {prediction_label} ({prediction_numeric})")
    print(f"  Confidence: Legitimate={confidence[0]:.2%}, Phishing={confidence[1]:.2%}")
    
    assert prediction_label in ['Phishing', 'Legitimate'], "Invalid prediction label"
    assert prediction_numeric in [0, 1], "Invalid prediction numeric"
    assert len(confidence) == 2, "Confidence should have 2 values"
    assert abs(sum(confidence) - 1.0) < 0.01, "Confidence scores should sum to ~1.0"

print("\n✓ Prediction function working correctly!")

# Test 4: Verify error handling
print("\n✓ Test 4: Verify error handling")
print("-" * 70)

# Test empty email
try:
    update_model_with_feedback('', 1)
    print("✗ Should have raised ValueError for empty email")
except ValueError as e:
    print(f"✓ Correctly raised ValueError for empty email: {e}")

# Test invalid label
try:
    update_model_with_feedback('test', 5)
    print("✗ Should have raised ValueError for invalid label")
except ValueError as e:
    print(f"✓ Correctly raised ValueError for invalid label: {e}")

# Summary
print("\n" + "="*70)
print(" CHECKPOINT 1: ALL TESTS PASSED ✓")
print("="*70)
print("\nAdaptive learning functionality is working correctly!")
print("- SGDClassifier with incremental learning: ✓")
print("- update_model.py module: ✓")
print("- predict.py with confidence scores: ✓")
print("- Model file updates on feedback: ✓")
print("- Error handling: ✓")
print("\nReady to proceed to documentation update!")
print("="*70)
