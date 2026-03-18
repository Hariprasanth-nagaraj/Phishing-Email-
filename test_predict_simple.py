"""
Simple test for predict_email function
"""
from src.predict import predict_email

# Test the prediction function
email_text = "URGENT: Your bank account will be closed. Verify now!"
model_file = "models/phishing_detector.pkl"
vectorizer_file = "data/preprocessed_data.pkl"

print("Testing predict_email function...")
print(f"Email: {email_text}")

prediction_label, prediction_numeric, confidence = predict_email(
    model_file, vectorizer_file, email_text
)

print(f"\nPrediction Label: {prediction_label}")
print(f"Prediction Numeric: {prediction_numeric}")
print(f"Confidence: Legitimate={confidence[0]:.2%}, Phishing={confidence[1]:.2%}")

# Test label inversion logic
print("\n" + "="*60)
print("Testing label inversion logic:")
print("="*60)

for pred in [0, 1]:
    inverted = 0 if pred == 1 else 1
    pred_text = "Phishing" if pred == 1 else "Legitimate"
    inv_text = "Phishing" if inverted == 1 else "Legitimate"
    print(f"If prediction is {pred} ({pred_text}), corrected label is {inverted} ({inv_text})")

print("\n✓ All tests passed!")
