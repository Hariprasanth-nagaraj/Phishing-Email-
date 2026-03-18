# **Phishing Email Detection Using Machine Learning**

This project builds a phishing email detection system using machine learning techniques. It uses Natural Language Processing (NLP) for text vectorization and Random Forest classifier (or any other ML model) for classification. The goal is to detect whether an email is a phishing email or legitimate based on its content. <br> Author-Krish Gupta

---

## **Table of Contents**
- [Project Overview](#project-overview)
- [Features](#features)
- [Technologies Used](#technologies-used)
- [Installation](#installation)
- [Setup and Usage](#setup-and-usage)
  - [Step 1: Install Dependencies](#step-1-install-dependencies)
  - [Step 2: Preprocess Data](#step-2-preprocess-data)
  - [Step 3: Train the Model](#step-3-train-the-model)
  - [Step 4: Make Predictions](#step-4-make-predictions)
  - [Step 5: Adaptive Learning (NEW!)](#step-5-adaptive-learning-new)
  - [Step 6: Web Interface (NEW!)](#step-6-web-interface-new)
- [How It Works](#how-it-works)
- [How to Contribute](#how-to-contribute)
- [License](#license)

---

## **Project Overview**

This project detects phishing emails using machine learning. It involves several steps, including preprocessing raw email data, training a model using a labeled dataset, and using that model to predict whether new emails are phishing or legitimate.

---

## **Features**
- **Email Classification**: Classify emails into "Phishing" or "Not Phishing" based on their content.
- **Text Preprocessing**: The raw email text is converted into a feature vector using TF-IDF (Term Frequency - Inverse Document Frequency).
- **Model Training**: Train a machine learning model using SGDClassifier with incremental learning capability.
- **Prediction**: Predict whether a new email is phishing based on the trained model.
- **Adaptive Learning (NEW!)**: Model learns from user feedback in real-time without requiring full retraining cycles.
- **Web Interface (NEW!)**: Interactive browser-based UI for testing and demonstrating the system.

---

## **Technologies Used**
- **Python**: Programming language.
- **Scikit-learn**: Library for machine learning algorithms.
- **Pandas**: Data manipulation and analysis.
- **NumPy**: Library for numerical computing.
- **Flask**: Web framework for the interactive UI.
- **Pickle**: For saving and loading the trained model.

---

## **Installation**

### **1. Clone the Repository**
```bash
git clone https://github.com/yourusername/phishing-email-detection.git
cd phishing-email-detection


### **2. Set up a Virtual Environment (optional but recommended)**
```bash
python -m venv venv
```
Activate the virtual environment:
- **Windows**: 
  ```bash
  venv\bin
  cd venv\bin
  .\Activate or .\Activate.ps1 # For Windows u need to enter that in powershell 
  ```
- **macOS/Linux**: 
  ```bash
  source venv/bin/activate
  ```

### **3. Install Dependencies**
```bash
pip install -r requirements.txt
```

---

## **Setup and Usage**

### **Step 1: Install Dependencies**
Make sure all required libraries are installed:
```bash
pip install -r requirements.txt
```

### **Step 2: Preprocess Data**
Run the `preprocess.py` script to preprocess the raw data and save it as a pickle file:
```bash
python src/preprocess.py
```
This script:
- Loads the raw email dataset (`phishing_emails.csv`).
- Converts the email text into a numerical format using TF-IDF vectorization.
- Saves the processed data to `preprocessed_data.pkl`.

### **Step 3: Train the Model**
Train the machine learning model by running the `train.py` script:
```bash
python src/train.py
```
This script:
- Loads the preprocessed data.
- Splits it into training and testing sets (75/25 split).
- Trains an SGDClassifier with incremental learning capability.
- Displays both training and testing accuracy.
- Saves the trained model to `phishing_detector.pkl`.

**Note**: The model now uses SGDClassifier which supports adaptive learning through the `partial_fit()` method.

### **Step 4: Make Predictions**
Predict phishing emails using the `predict.py` script:
```bash
python src/predict.py
```
This script:
- Loads the trained model (`phishing_detector.pkl`) and vectorizer.
- Takes an input email and predicts whether it’s phishing or legitimate.

To test with your own email, modify the `email_text` variable in `predict.py`:
```python
email_text = "Your account has been compromised. Click here to reset your password."
```

### **Step 5: Adaptive Learning (NEW!)**

The system now features **adaptive micro-learning** - the ability to learn from user feedback in real-time without requiring full model retraining!

#### **What is Adaptive Learning?**

Traditional machine learning models are static - once trained, they can only be updated by retraining on the entire dataset, which can take minutes or hours. Our adaptive learning feature allows the model to:

- ✅ **Learn from individual feedback samples** in under 0.1 seconds
- ✅ **Adapt to organization-specific patterns** (CEO name spoofing, internal terminology)
- ✅ **Improve continuously** without waiting for scheduled retraining cycles
- ✅ **Memory efficient** - updates with one sample at a time

#### **How It Works**

When you run `predict.py`, after showing the prediction, the system will ask:

```
Was this prediction CORRECT? (y/n):
```

- **If you enter 'y'**: The system confirms the prediction was accurate
- **If you enter 'n'**: The system automatically:
  1. Inverts the predicted label (corrects the mistake)
  2. Updates the model using incremental learning
  3. Saves the improved model immediately

#### **Interactive Predictions with Feedback**

Run interactive predictions with the feedback loop:
```bash
python src/predict.py
```

Example session:
```
Email: Your account has been compromised. Click here to reset your password.

Prediction: Phishing
Confidence: Legitimate=4.0%, Phishing=96.0%

Was this prediction CORRECT? (y/n): y

Great! The model's prediction was accurate.
```

#### **Standalone Model Updates**

You can also test the adaptive learning functionality directly:
```bash
python src/update_model.py
```

This runs a test case that demonstrates how the model updates with feedback.

#### **Benefits of Adaptive Learning**

| Feature | Traditional Retraining | Adaptive Learning |
|---------|----------------------|-------------------|
| **Update Time** | ~5 minutes | <0.1 seconds |
| **Data Required** | Full dataset | Single sample |
| **Memory Usage** | High (loads all data) | Low (one sample) |
| **Downtime** | Yes (during retraining) | No (instant updates) |
| **Adaptation Speed** | Slow (weekly/monthly) | Immediate |

#### **Use Cases**

Adaptive learning is particularly useful for:

1. **Organization-Specific Threats**: Quickly adapt to phishing attempts that use your CEO's name or company-specific terminology
2. **Emerging Patterns**: Learn new phishing techniques as they appear
3. **False Positive Reduction**: Continuously improve by learning from misclassifications
4. **Rapid Response**: No need to wait for the next retraining cycle

#### **Technical Details**

The adaptive learning feature uses:
- **SGDClassifier** with `partial_fit()` method for incremental updates
- **TF-IDF Vectorizer** (frozen after initial training)
- **Binary classification** with classes [0=Legitimate, 1=Phishing]
- **L2 regularization** to prevent overfitting on feedback samples

For more technical details, see the design document in `.kiro/specs/adaptive-micro-learning/design.md`

---

### **Step 6: Web Interface (NEW!)**

The system now includes a **modern web interface** for easy testing and demonstration! No more command-line tools - interact with the phishing detection system through your browser.

#### **What is the Web Interface?**

A beautiful, responsive web application that provides:

- 🌐 **Browser-Based Access**: Use the system from any modern web browser
- 📧 **Quick Examples**: Pre-loaded phishing and legitimate email examples
- 📊 **Visual Results**: Color-coded predictions with confidence bars
- 💬 **Interactive Feedback**: Click buttons to provide feedback and watch the model learn
- 📜 **Session History**: Track all your predictions and feedback in real-time
- 📱 **Mobile Friendly**: Responsive design works on phones, tablets, and desktops

#### **Starting the Web Interface**

1. Make sure you've completed Steps 1-3 (install dependencies, preprocess data, train model)

2. Install Flask if not already installed:
```bash
pip install flask
```

3. Start the web application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

#### **Using the Web Interface**

**Quick Start with Examples:**
1. Click one of the three example email buttons
2. Click "Analyze Email" to see the prediction
3. Review the confidence scores shown as visual progress bars
4. Click "Yes, Correct" or "No, Incorrect" to provide feedback
5. Watch the model update in real-time (< 0.1 seconds!)

**Testing Your Own Emails:**
1. Paste or type email content in the text area (max 5000 characters)
2. Click "Analyze Email"
3. View the prediction with confidence visualization
4. Provide feedback to help the model learn

**Session History:**
- All predictions are tracked in the "Session History" section
- See email snippets, predictions, confidence scores, and feedback status
- History shows the last 10 predictions (most recent first)
- Color-coded for easy identification (red = phishing, green = legitimate)

#### **Web Interface Features**

| Feature | Description |
|---------|-------------|
| **Example Emails** | 3 pre-loaded examples (2 phishing, 1 legitimate) |
| **Real-time Analysis** | Instant predictions with loading indicators |
| **Confidence Visualization** | Progress bars showing prediction certainty |
| **Adaptive Feedback** | One-click feedback updates the model immediately |
| **Session Tracking** | View history of all predictions in current session |
| **Responsive Design** | Works on desktop, tablet, and mobile devices |
| **Error Handling** | Clear error messages and validation |
| **Character Counter** | Track email length (max 5000 characters) |

#### **Keyboard Shortcuts**

- **Ctrl + Enter**: Analyze email (when textarea is focused)
- **Clear Button**: Reset form and start fresh

#### **Browser Compatibility**

The web interface works on all modern browsers:
- ✅ Chrome/Edge (recommended)
- ✅ Firefox
- ✅ Safari
- ✅ Opera

#### **Troubleshooting Web Interface**

**Issue: "Model file not found" error**
- **Solution**: Run `python src/preprocess.py` then `python src/train.py`

**Issue: Port 5000 already in use**
- **Solution**: Stop other applications using port 5000, or modify `app.py` to use a different port

**Issue: Page not loading**
- **Solution**: Check that Flask is installed (`pip install flask`) and the server is running

**Issue: Predictions not working**
- **Solution**: Check browser console for errors, ensure model files exist in `models/` and `data/` directories

#### **Technical Details**

The web interface is built with:
- **Backend**: Flask (Python web framework)
- **Frontend**: HTML5, CSS3, vanilla JavaScript
- **API**: RESTful endpoints for predictions, feedback, and history
- **Integration**: Seamlessly integrates with existing ML components

**API Endpoints:**
- `GET /` - Main interface
- `POST /predict` - Classify email
- `POST /feedback` - Submit user feedback
- `GET /history` - Retrieve session history

For more technical details, see the design document in `.kiro/specs/web-ui/design.md`

---

## **How It Works**

### **1. Preprocessing**
- Converts raw email content into numerical feature vectors using TF-IDF vectorization. This calculates the importance of each word in the email relative to other emails.

### **2. Model Training**
- Trains an SGDClassifier model with incremental learning capability to classify emails as phishing or not based on text patterns.

### **3. Prediction**
- For a new email, the model predicts whether it is phishing or legitimate using the patterns it learned during training.

### **4. Adaptive Learning**
- When users provide feedback on predictions, the model updates itself incrementally using the `partial_fit()` method, learning from mistakes without full retraining.

---

## **Troubleshooting Virtual Environment**
If the virtual environment becomes "locked" (you cannot install or uninstall packages), it may be due to a corrupted `pip` cache. To fix this:
1. Deactivate the virtual environment:
   ```bash
   deactivate
   ```
2. Remove the `venv` folder:
   ```bash
   rm -rf venv
   ```
3. Recreate and activate the virtual environment:
   ```bash
   python -m venv venv
   cd venv\bin
   \Activate or .\Activate.ps1 # For Windows u need to enter that in powershell 
   source venv/bin/activate  # For macOS/Linux
   ```
4. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## **How to Contribute**

1. **Fork the repository** and clone it to your local machine.
2. **Make changes or improvements** and commit them.
3. **Push your changes** to your forked repository.
4. **Create a pull request** with a detailed description of the changes.

---
Execution Policies:
In PowerShell, you may encounter execution policy restrictions that prevent scripts from running. You need to set the execution policy appropriately (e.g., using Set-ExecutionPolicy Unrestricted -Scope Process) to allow the execution of Activate.ps1.

## **License**


📜 Copyright & Usage Disclaimer

© 2026 Krish Gupta. All rights reserved.
This project is the sole property of the developer.

Unauthorized copying, modification, redistribution, or commercial use of this project (in whole or in part) is strictly prohibited without explicit permission from the developer.
If you wish to:
Use this project
Modify it
Redistribute it
Include it in your own work
You must contact the developer first for permission.

📩 Contact Details
Telegram: https://t.me/KT777mia
Email: krishg1234567890@gmail.com





## 💰 Help Developer by Donating
  [![PayPal](https://img.shields.io/badge/PayPal-00457C?style=for-the-badge&logo=paypal&logoColor=white)](https://paypal.me/spookistud) [![Patreon](https://img.shields.io/badge/Patreon-F96854?style=for-the-badge&logo=patreon&logoColor=white)](https://patreon.com/Spookistud) [![Ko-Fi](https://img.shields.io/badge/Ko--fi-F16061?style=for-the-badge&logo=ko-fi&logoColor=white)](https://ko-fi.com/Putin) 
  
```
