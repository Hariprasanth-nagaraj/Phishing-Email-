"""
Adaptive Micro-Learning Module for Phishing Email Detection

This module provides functionality to update the machine learning model
incrementally based on user feedback without requiring full retraining.
"""

import pickle
import time


def update_model_with_feedback(
    email_text,
    user_label,
    model_path='models/phishing_detector.pkl',
    vectorizer_path='data/preprocessed_data.pkl'
):
    """
    Update the phishing detection model with user feedback.
    
    This function performs incremental learning by updating the SGDClassifier
    model with a single feedback sample using the partial_fit() method.
    
    Parameters:
    -----------
    email_text : str
        The raw email content text to learn from
    user_label : int
        The corrected label (0 = legitimate, 1 = phishing)
    model_path : str, optional
        Path to the serialized model pickle file (default: 'models/phishing_detector.pkl')
    vectorizer_path : str, optional
        Path to the serialized vectorizer pickle file (default: 'data/preprocessed_data.pkl')
    
    Returns:
    --------
    None
    
    Raises:
    -------
    FileNotFoundError
        If model or vectorizer file does not exist
    ValueError
        If user_label is not 0 or 1, or if email_text is empty
    pickle.UnpicklingError
        If pickle files are corrupted
    PermissionError
        If unable to write to model file
    AttributeError
        If model does not support incremental learning
    
    Example:
    --------
    >>> update_model_with_feedback(
    ...     "Your account has been compromised. Click here now!",
    ...     user_label=1
    ... )
    ✓ Model updated successfully with label: Phishing
    """
    start_time = time.time()
    
    # Input validation
    if not isinstance(email_text, str) or len(email_text.strip()) == 0:
        raise ValueError("email_text must be a non-empty string")
    
    if user_label not in [0, 1]:
        raise ValueError(f"user_label must be 0 (legitimate) or 1 (phishing), got {user_label}")
    
    if not isinstance(model_path, str):
        raise TypeError(f"model_path must be a string, got {type(model_path).__name__}")
    
    if not isinstance(vectorizer_path, str):
        raise TypeError(f"vectorizer_path must be a string, got {type(vectorizer_path).__name__}")
    
    # Load the model
    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Model file not found at {model_path}. Please train the model first using train.py"
        )
    except pickle.UnpicklingError:
        raise pickle.UnpicklingError(
            f"Failed to load model from {model_path}. File may be corrupted."
        )
    
    # Verify model supports incremental learning
    if not hasattr(model, 'partial_fit'):
        raise AttributeError(
            "Model does not support incremental learning. Please retrain with SGDClassifier."
        )
    
    # Load the vectorizer
    try:
        with open(vectorizer_path, 'rb') as f:
            _, _, vectorizer = pickle.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Vectorizer file not found at {vectorizer_path}. Please run preprocess.py first"
        )
    except pickle.UnpicklingError:
        raise pickle.UnpicklingError(
            f"Failed to load vectorizer from {vectorizer_path}. File may be corrupted."
        )
    
    # Transform the email text using the existing vectorizer (do NOT retrain)
    X_new = vectorizer.transform([email_text])
    
    # Update the model with the new sample using partial_fit
    # IMPORTANT: Must pass classes=[0, 1] parameter every time
    model.partial_fit(X_new, [user_label], classes=[0, 1])
    
    # Save the updated model
    try:
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
    except PermissionError:
        raise PermissionError(
            f"Cannot write to {model_path}. Check file permissions."
        )
    
    # Calculate execution time
    elapsed_time = time.time() - start_time
    
    # Display success message
    label_text = "Phishing" if user_label == 1 else "Legitimate"
    print(f"✓ Model updated successfully with label: {label_text}")
    print(f"  Update time: {elapsed_time:.4f} seconds")


if __name__ == "__main__":
    # Test case: Update model with a sample phishing email
    print("="*60)
    print("ADAPTIVE LEARNING TEST")
    print("="*60)
    
    test_email = "URGENT: Your bank account has been compromised. Click here to verify your identity immediately!"
    test_label = 1  # Phishing
    
    print(f"\nTest Email: {test_email}")
    print(f"Corrected Label: {'Phishing' if test_label == 1 else 'Legitimate'}")
    print("\nUpdating model...")
    
    try:
        update_model_with_feedback(
            email_text=test_email,
            user_label=test_label
        )
        print("\n✓ Test completed successfully!")
    except Exception as e:
        print(f"\n✗ Test failed: {e}")
    
    print("="*60)
