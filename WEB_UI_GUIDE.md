# Web UI Quick Start Guide

## 🎉 Welcome to the Phishing Detection Web Interface!

This guide will help you get started with the interactive web interface for the Phishing Email Detection system.

---

## 🚀 Quick Start (3 Steps)

### 1. Ensure Prerequisites
Make sure you've completed the initial setup:
```bash
# Install dependencies
pip install -r requirements.txt
pip install flask

# Preprocess data
python src/preprocess.py

# Train model
python src/train.py
```

### 2. Start the Web Server
```bash
python app.py
```

You should see:
```
============================================================
  Phishing Email Detection - Web Interface
  Adaptive Micro-Learning Demo
============================================================
✓ Model loaded successfully
✓ Vectorizer loaded successfully
✓ Server starting...
✓ Access the application at: http://localhost:5000
```

### 3. Open Your Browser
Navigate to: **http://localhost:5000**

---

## 🎯 Using the Interface

### Testing with Examples
1. **Click an example button** - Choose from 3 pre-loaded emails
2. **Click "Analyze Email"** - Get instant prediction
3. **Review the results** - See prediction and confidence scores
4. **Provide feedback** - Click "Yes, Correct" or "No, Incorrect"
5. **Watch it learn** - Model updates in < 0.1 seconds!

### Testing Your Own Emails
1. **Paste email content** in the text area
2. **Click "Analyze Email"**
3. **View results** with visual confidence bars
4. **Give feedback** to help the model improve

### Understanding Results

**Prediction Display:**
- 🚨 **Red background** = Phishing email detected
- ✅ **Green background** = Legitimate email

**Confidence Bars:**
- Shows percentage confidence for each class
- Higher percentage = more confident prediction
- Both bars always sum to 100%

**Feedback Options:**
- **Yes, Correct** ✓ - Confirms the prediction (no model update)
- **No, Incorrect** ✗ - Corrects the prediction (model learns immediately)

---

## 📊 Features Overview

### 1. Example Emails
- **Example 1**: Phishing - Urgent account verification
- **Example 2**: Phishing - Lottery scam with poor grammar
- **Example 3**: Legitimate - Professional meeting invitation

### 2. Real-time Analysis
- Instant predictions (< 0.01 seconds)
- Loading indicator during processing
- Clear error messages if issues occur

### 3. Confidence Visualization
- Progress bars for both classes
- Color-coded (green = legitimate, red = phishing)
- Percentage values displayed

### 4. Adaptive Learning
- One-click feedback submission
- Model updates in < 0.1 seconds
- Confirmation message with update time
- Shows corrected label

### 5. Session History
- Tracks all predictions in current session
- Shows email snippets (first 100 characters)
- Displays prediction, confidence, and feedback status
- Color-coded for easy scanning
- Most recent predictions shown first
- Limited to last 10 items

---

## ⌨️ Keyboard Shortcuts

- **Ctrl + Enter** - Analyze email (when textarea is focused)
- **Clear Button** - Reset form and start fresh

---

## 🎨 Interface Sections

### Header
- Title and description
- Gradient purple background

### Quick Examples
- Three pre-loaded email examples
- Click to populate the input field

### Test an Email
- Large text area for email content
- Character counter (max 5000 characters)
- Analyze and Clear buttons

### Analysis Results
- Prediction display with icon
- Confidence bars
- Feedback buttons
- Success/confirmation messages

### Session History
- List of recent predictions
- Email snippets
- Prediction results
- Feedback status
- Timestamps

---

## 🔧 Troubleshooting

### Server Won't Start

**Error: "Model file not found"**
```bash
# Solution: Train the model first
python src/preprocess.py
python src/train.py
```

**Error: "Port 5000 already in use"**
```bash
# Solution: Stop other applications using port 5000
# Or modify app.py to use a different port
```

**Error: "Flask not installed"**
```bash
# Solution: Install Flask
pip install flask
```

### Browser Issues

**Page Not Loading**
- Check that the server is running
- Verify you're using http://localhost:5000
- Try a different browser
- Clear browser cache

**Predictions Not Working**
- Open browser developer console (F12)
- Check for JavaScript errors
- Verify network requests are successful
- Ensure model files exist

**Styling Issues**
- Hard refresh the page (Ctrl + F5)
- Check that static/style.css exists
- Verify browser supports CSS Grid

---

## 📱 Mobile Usage

The interface is fully responsive and works on mobile devices:

- **Portrait mode**: Stacked layout for easy scrolling
- **Touch-friendly**: Large buttons and tap targets
- **Readable text**: Optimized font sizes
- **Smooth scrolling**: Auto-scroll to results

---

## 🎓 Tips for Best Experience

1. **Start with examples** - Get familiar with the interface
2. **Try different emails** - Test various phishing patterns
3. **Provide feedback** - Help the model learn and improve
4. **Watch the history** - Track your testing progress
5. **Use keyboard shortcuts** - Speed up your workflow

---

## 🔒 Security Notes

- **Local only**: Server binds to 127.0.0.1 (localhost)
- **No external access**: Not accessible from other devices
- **Development mode**: Debug mode enabled for testing
- **No authentication**: Not needed for local demo

**For production deployment:**
- Use a production WSGI server (Gunicorn, uWSGI)
- Disable debug mode
- Add authentication
- Use HTTPS
- Implement rate limiting

---

## 📈 Performance

**Expected Response Times:**
- Page load: < 1 second
- Prediction: < 0.01 seconds
- Model update: < 0.1 seconds
- History retrieval: < 0.01 seconds

**Resource Usage:**
- Memory: ~50-100 MB
- CPU: Minimal (< 5% during predictions)
- Disk: Model files (~5-10 MB)

---

## 🎯 Use Cases

### 1. Demonstration
- Show stakeholders how the system works
- Present adaptive learning capabilities
- Demonstrate real-time model updates

### 2. Testing
- Test new email patterns
- Validate model accuracy
- Identify edge cases

### 3. Training
- Train users on phishing detection
- Demonstrate common phishing patterns
- Show how feedback improves the model

### 4. Development
- Test new features
- Debug model behavior
- Validate API endpoints

---

## 🛠️ Customization

### Changing the Port
Edit `app.py`:
```python
app.run(host='127.0.0.1', port=8080, debug=True)  # Change 5000 to 8080
```

### Adding More Examples
Edit `templates/index.html` and add more example buttons with `data-email` attributes.

### Modifying Styles
Edit `static/style.css` to customize colors, fonts, and layout.

### Adjusting History Limit
Edit `app.py` in the `/history` route:
```python
for item in reversed(session_history[-20:]):  # Change 10 to 20
```

---

## 📚 Additional Resources

- **Main README**: See `README.md` for complete project documentation
- **Design Document**: See `.kiro/specs/web-ui/design.md` for technical details
- **Requirements**: See `.kiro/specs/web-ui/requirements.md` for specifications
- **Tasks**: See `.kiro/specs/web-ui/tasks.md` for implementation details

---

## 🎉 Enjoy!

You're all set! Start testing emails and watch the adaptive learning in action.

**Questions or issues?** Check the troubleshooting section above or review the main README.md.

---

*Last updated: February 5, 2026*
