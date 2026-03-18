"""
Demo: Interactive Prediction with Feedback
This simulates what a user would experience
"""
import sys
from io import StringIO

print("="*70)
print(" DEMO: INTERACTIVE PREDICTION WITH ADAPTIVE LEARNING")
print("="*70)

print("\n📧 Scenario 1: User confirms correct prediction")
print("-" * 70)
print("\nRunning: python src/predict.py")
print("(Simulating user input: 'y')\n")

# Simulate 'y' input
original_stdin = sys.stdin
sys.stdin = StringIO('y\n')

try:
    exec(open('src/predict.py').read())
except SystemExit:
    pass

sys.stdin = original_stdin

print("\n\n📧 Scenario 2: User corrects wrong prediction")
print("-" * 70)
print("\nRunning: python src/predict.py")
print("(Simulating user input: 'n')\n")

# Simulate 'n' input
sys.stdin = StringIO('n\n')

try:
    exec(open('src/predict.py').read())
except SystemExit:
    pass

sys.stdin = original_stdin

print("\n\n📧 Scenario 3: User enters invalid input")
print("-" * 70)
print("\nRunning: python src/predict.py")
print("(Simulating user input: 'maybe')\n")

# Simulate invalid input
sys.stdin = StringIO('maybe\n')

try:
    exec(open('src/predict.py').read())
except SystemExit:
    pass

sys.stdin = original_stdin

print("\n\n" + "="*70)
print(" DEMO COMPLETE")
print("="*70)
print("\n✓ All three scenarios demonstrated successfully!")
print("\nKey Features Shown:")
print("  1. Prediction with confidence scores")
print("  2. Interactive feedback prompt")
print("  3. Automatic model update on correction")
print("  4. Graceful handling of invalid input")
print("\n" + "="*70)
