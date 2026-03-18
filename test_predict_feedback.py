"""
Test script for predict.py with simulated user feedback
"""
import sys
from io import StringIO

# Test Case 1: User confirms prediction is correct
print("="*70)
print("TEST CASE 1: User confirms prediction is correct (y)")
print("="*70)

# Simulate user input 'y'
original_stdin = sys.stdin
sys.stdin = StringIO('y\n')

# Run prediction
exec(open('src/predict.py').read())

sys.stdin = original_stdin

print("\n\n")

# Test Case 2: User says prediction is wrong
print("="*70)
print("TEST CASE 2: User says prediction is wrong (n)")
print("="*70)

# Simulate user input 'n'
sys.stdin = StringIO('n\n')

# Run prediction
exec(open('src/predict.py').read())

sys.stdin = original_stdin

print("\n\n")

# Test Case 3: Invalid input
print("="*70)
print("TEST CASE 3: Invalid input (xyz)")
print("="*70)

# Simulate invalid input
sys.stdin = StringIO('xyz\n')

# Run prediction
exec(open('src/predict.py').read())

sys.stdin = original_stdin
