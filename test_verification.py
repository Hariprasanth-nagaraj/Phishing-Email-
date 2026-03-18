"""
Comprehensive verification script for the phishing detection system
"""
import pickle
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

print("="*60)
print("PHISHING DETECTION SYSTEM VERIFICATION")
print("="*60)

# 1. Load and inspect the dataset
print("\n1. DATASET INSPECTION")
print("-" * 60)
df = pd.read_csv('data/phishing_emails.csv')
print(f"Total samples: {len(df)}")
print(f"Columns: {df.columns.tolist()}")
print(f"\nLabel distribution:")
print(df['label'].value_counts())
print(f"\nSample emails:")
for idx, row in df.iterrows():
    label_text = "PHISHING" if row['label'] == 1 else "LEGITIMATE"
    print(f"  [{label_text}] {row['text'][:60]}...")

# 2. Load preprocessed data
print("\n2. PREPROCESSED DATA")
print("-" * 60)
with open('data/preprocessed_data.pkl', 'rb') as f:
    X, y, vectorizer = pickle.load(f)
print(f"Feature matrix shape: {X.shape}")
print(f"Labels shape: {y.shape}")
print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")
print(f"Labels: {y}")

# 3. Load and test the model
print("\n3. MODEL EVALUATION")
print("-" * 60)
with open('models/phishing_detector.pkl', 'rb') as f:
    model = pickle.load(f)

print(f"Model type: {type(model).__name__}")

# Make predictions on the training data (since dataset is tiny)
y_pred = model.predict(X)
accuracy = accuracy_score(y, y_pred)

print(f"\nPredictions on all data:")
print(f"True labels:      {y}")
print(f"Predicted labels: {y_pred}")
print(f"Accuracy: {accuracy:.2%}")

print("\nConfusion Matrix:")
print(confusion_matrix(y, y_pred))

print("\nClassification Report:")
print(classification_report(y, y_pred, target_names=['Legitimate', 'Phishing']))

# 4. Test individual predictions
print("\n4. INDIVIDUAL PREDICTION TESTS")
print("-" * 60)

test_emails = [
    ("Your account has been compromised. Click here immediately!", 1),
    ("Meeting tomorrow at 3 PM in conference room.", 0),
    ("URGENT: Verify your bank account now or it will be closed!", 1),
    ("Thanks for your email. I'll get back to you soon.", 0),
]

print("\nTesting new emails:")
for email_text, expected_label in test_emails:
    email_vector = vectorizer.transform([email_text])
    prediction = model.predict(email_vector)[0]
    confidence = model.predict_proba(email_vector)[0]
    
    expected_text = "PHISHING" if expected_label == 1 else "LEGITIMATE"
    predicted_text = "PHISHING" if prediction == 1 else "LEGITIMATE"
    match = "✓" if prediction == expected_label else "✗"
    
    print(f"\n{match} Email: {email_text[:50]}...")
    print(f"  Expected: {expected_text}, Predicted: {predicted_text}")
    print(f"  Confidence: Legitimate={confidence[0]:.2%}, Phishing={confidence[1]:.2%}")

# 5. Overall assessment
print("\n" + "="*60)
print("OVERALL ASSESSMENT")
print("="*60)

if len(df) < 100:
    print("⚠️  WARNING: Dataset is very small (only {} samples)".format(len(df)))
    print("   For production use, you need 100s or 1000s of samples.")
else:
    print("✓ Dataset size is adequate")

if accuracy < 0.5:
    print("❌ CRITICAL: Model accuracy is very poor ({:.2%})".format(accuracy))
    print("   The model is not learning properly.")
elif accuracy < 0.8:
    print("⚠️  WARNING: Model accuracy is low ({:.2%})".format(accuracy))
    print("   Consider getting more training data.")
else:
    print("✓ Model accuracy is acceptable ({:.2%})".format(accuracy))

print("\n" + "="*60)
print("VERIFICATION COMPLETE")
print("="*60)
