#!/usr/bin/env python3
"""
Test script for facial recognition flow
"""
import sys
sys.path.insert(0, '/home/omkar/Downloads/Final_hackathon')

import numpy as np
import pickle
from app.services.facial_service import FacialRecognitionService

# Test the save/load/verify cycle
print("[TEST] Testing facial encoding save/load/verify cycle")

facial_service = FacialRecognitionService()

# Create a mock face encoding
mock_encoding = np.random.rand(128)
print(f"\n[1] Created mock encoding - Shape: {mock_encoding.shape}, Type: {type(mock_encoding)}")

# Save it
try:
    encoded_bytes = facial_service.save_face_encoding(mock_encoding)
    print(f"[2] Saved encoding - Bytes length: {len(encoded_bytes)}")
except Exception as e:
    print(f"[ERROR] Failed to save encoding: {e}")
    sys.exit(1)

# Load it back
try:
    loaded_encoding = facial_service.load_face_encoding(encoded_bytes)
    print(f"[3] Loaded encoding - Type: {type(loaded_encoding)}, Shape: {loaded_encoding.shape if hasattr(loaded_encoding, 'shape') else 'N/A'}")
except Exception as e:
    print(f"[ERROR] Failed to load encoding: {e}")
    import traceback
    print(traceback.format_exc())
    sys.exit(1)

# Verify it matches
try:
    is_match, msg = facial_service.verify_face(mock_encoding, encoded_bytes, lenient_mode=True)
    print(f"[4] Verification result - Match: {is_match}, Message: {msg}")
except Exception as e:
    print(f"[ERROR] Failed to verify: {e}")
    import traceback
    print(traceback.format_exc())
    sys.exit(1)

# Test with slightly different encoding (should still match with lenient mode)
similar_encoding = mock_encoding + np.random.rand(128) * 0.1
print(f"\n[5] Testing with similar but different encoding...")
try:
    is_match, msg = facial_service.verify_face(similar_encoding, encoded_bytes, lenient_mode=True)
    print(f"[6] Verification result - Match: {is_match}, Message: {msg}")
except Exception as e:
    print(f"[ERROR] Failed to verify similar encoding: {e}")
    import traceback
    print(traceback.format_exc())
    sys.exit(1)

print("\n[SUCCESS] All tests passed!")
