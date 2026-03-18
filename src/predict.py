import pickle


def predict_email(model_file, vectorizer_file, email_text):
    """
    Predict whether an email is phishing or legitimate.
    
    Parameters:
    -----------
    model_file : str
        Path to the trained model pickle file
    vectorizer_file : str
        Path to the vectorizer pickle file
    email_text : str
        The email text to classify
    
    Returns:
    --------
    tuple : (prediction_label, prediction_numeric, confidence_scores)
        - prediction_label: "Phishing" or "Legitimate"
        - prediction_numeric: 1 (phishing) or 0 (legitimate)
        - confidence_scores: array of [legitimate_prob, phishing_prob]
    """
    # Load the model
    with open(model_file, "rb") as f:
        model = pickle.load(f)

    # Load the vectorizer
    with open(vectorizer_file, "rb") as f:
        _, _, vectorizer = pickle.load(f)

    # Vectorize the input email
    email_vector = vectorizer.transform([email_text])

    # Make a prediction
    prediction = model.predict(email_vector)
    
    # Get confidence scores (probability estimates)
    if hasattr(model, 'predict_proba'):
        confidence = model.predict_proba(email_vector)[0]
    else:
        # For models without predict_proba, use decision function
        confidence = [0.5, 0.5]  # Default equal confidence
    
    prediction_label = "Phishing" if prediction[0] == 1 else "Legitimate"
    
    return prediction_label, prediction[0], confidence


if __name__ == "__main__":
    model_file = "models/phishing_detector.pkl"
    vectorizer_file = "data/preprocessed_data.pkl"
    
    # Sample email for testing
    email_text = "Your account has been compromised. Click here to reset your password."
    
    # Make prediction
    prediction_label, prediction_numeric, confidence = predict_email(
        model_file, vectorizer_file, email_text
    )
    
    # Display prediction
    print("\n" + "="*70)
    print(" PHISHING EMAIL DETECTION - PREDICTION RESULT")
    print("="*70)
    print(f"\nEmail: {email_text[:60]}...")
    print(f"\nPrediction: {prediction_label}")
    print(f"Confidence: Legitimate={confidence[0]:.1%}, Phishing={confidence[1]:.1%}")
    
    # Interactive feedback loop
    print("\n" + "="*70)
    print(" ADAPTIVE LEARNING FEATURE")
    print("="*70)
    
    feedback = input("\nWas this prediction CORRECT? (y/n): ").strip().lower()
    
    if feedback == 'n':
        # User says prediction was wrong - invert the label
        corrected_label = 0 if prediction_numeric == 1 else 1
        corrected_label_text = "Legitimate" if corrected_label == 0 else "Phishing"
        
        print(f"\nUpdating model with corrected label: {corrected_label_text}...")
        
        # Import and call the update function
        try:
            from src.update_model import update_model_with_feedback
        except ImportError:
            from update_model import update_model_with_feedback
        
        try:
            update_model_with_feedback(
                email_text,
                corrected_label,
                model_file,
                vectorizer_file
            )
            print(f"✓ Model updated with corrected label: {corrected_label_text}")
        except Exception as e:
            print(f"✗ Error updating model: {e}")
    
    elif feedback == 'y':
        print("\nGreat! The model's prediction was accurate.")
    
    else:
        print(f"\nInvalid input '{feedback}'. Please enter 'y' or 'n'. No update performed.")
    
    print("\n" + "="*70)
