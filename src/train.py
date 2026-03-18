import pickle
from sklearn.linear_model import SGDClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

def train_model(data_file, model_file):
    # Load preprocessed data
    with open(data_file, "rb") as f:
        X, y, _ = pickle.load(f)

    # Split data into training and testing sets (75/25 split)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)

    # Train an SGDClassifier model with incremental learning capability
    model = SGDClassifier(
        loss='log_loss',
        penalty='l2',
        max_iter=1000,
        tol=1e-3,
        random_state=42
    )
    model.fit(X_train, y_train)

    # Evaluate the model on training data
    y_train_pred = model.predict(X_train)
    train_accuracy = accuracy_score(y_train, y_train_pred)
    print(f"Training Accuracy: {train_accuracy:.2f}")

    # Evaluate the model on testing data
    y_test_pred = model.predict(X_test)
    test_accuracy = accuracy_score(y_test, y_test_pred)
    print(f"Testing Accuracy: {test_accuracy:.2f}")

    # Save the trained model
    with open(model_file, "wb") as f:
        pickle.dump(model, f)

    print(f"Model saved to {model_file}")

if __name__ == "__main__":
    train_model("data/preprocessed_data.pkl", "models/phishing_detector.pkl")
