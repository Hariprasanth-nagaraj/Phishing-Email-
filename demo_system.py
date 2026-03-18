"""
Interactive demo of the phishing detection system
"""
import pickle

print("="*70)
print(" PHISHING EMAIL DETECTION SYSTEM - LIVE DEMO")
print("="*70)

# Load model and vectorizer
print("\n📦 Loading trained model and vectorizer...")
with open('models/phishing_detector.pkl', 'rb') as f:
    model = pickle.load(f)
with open('data/preprocessed_data.pkl', 'rb') as f:
    _, _, vectorizer = pickle.load(f)
print("✓ Model loaded successfully!")

# Test cases
test_cases = [
    {
        "email": "Your account has been compromised. Click here to reset your password immediately!",
        "expected": "PHISHING"
    },
    {
        "email": "Hi team, meeting tomorrow at 3 PM in conference room B. Please bring your reports.",
        "expected": "LEGITIMATE"
    },
    {
        "email": "URGENT: Your PayPal account will be suspended. Verify your identity now!",
        "expected": "PHISHING"
    },
    {
        "email": "Thanks for your email. I'll review the document and get back to you by Friday.",
        "expected": "LEGITIMATE"
    },
    {
        "email": "You've won $1,000,000 in the lottery! Click here to claim your prize!",
        "expected": "PHISHING"
    },
    {
        "email": "Reminder: Please submit your timesheet by end of day today.",
        "expected": "LEGITIMATE"
    },
]

print("\n" + "="*70)
print(" TESTING PREDICTIONS")
print("="*70)

correct = 0
total = len(test_cases)

for i, test in enumerate(test_cases, 1):
    email_text = test["email"]
    expected = test["expected"]
    
    # Make prediction
    email_vector = vectorizer.transform([email_text])
    prediction = model.predict(email_vector)[0]
    probabilities = model.predict_proba(email_vector)[0]
    
    predicted = "PHISHING" if prediction == 1 else "LEGITIMATE"
    is_correct = (predicted == expected)
    
    if is_correct:
        correct += 1
    
    # Display result
    print(f"\n📧 Test Case {i}:")
    print(f"   Email: {email_text[:60]}...")
    print(f"   Expected:  {expected}")
    print(f"   Predicted: {predicted} {'✓' if is_correct else '✗'}")
    print(f"   Confidence: Legitimate={probabilities[0]:.1%}, Phishing={probabilities[1]:.1%}")

# Summary
print("\n" + "="*70)
print(" RESULTS SUMMARY")
print("="*70)
accuracy = (correct / total) * 100
print(f"✓ Correct predictions: {correct}/{total}")
print(f"✓ Accuracy: {accuracy:.1f}%")

if accuracy >= 80:
    print("✓ System is working correctly!")
else:
    print("⚠️  System needs improvement")

print("\n" + "="*70)
print(" SYSTEM STATUS: OPERATIONAL ✓")
print("="*70)
