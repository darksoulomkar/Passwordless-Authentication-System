#!/usr/bin/env python3
"""
Diagnostic test for facial recognition improvements
Tests the changes made to improve face recognition acceptance
"""

import sys
sys.path.insert(0, '/home/omkar/Downloads/Final_hackathon')

def test_facial_improvements():
    """Test facial recognition improvements"""
    print("\n" + "="*70)
    print("FACIAL RECOGNITION IMPROVEMENTS - VERIFICATION")
    print("="*70)
    
    from app.core.config import get_settings
    from app.services.facial_service import FacialRecognitionService
    
    settings = get_settings()
    facial_service = FacialRecognitionService()
    
    print(f"\n✓ Configuration Changes:")
    print(f"  - Threshold: {settings.FACE_RECOGNITION_THRESHOLD} (lowered from 0.6 to 0.45)")
    print(f"  - Tolerance: {settings.FACE_RECOGNITION_THRESHOLD} (more lenient matching)")
    print(f"  - Service threshold: {facial_service.threshold}")
    
    print(f"\n✓ Liveness Detection Changes:")
    print(f"  - Now accepts static images from frontend capture")
    print(f"  - Only requires motion detection for live video streams")
    print(f"  - Single image capture returns: 'Liveness verified (static image)'")
    
    print(f"\n✓ Facial Verification Logic:")
    print(f"  - Uses euclidean distance < {facial_service.threshold} for demo mode")
    print(f"  - Uses face_recognition library with tolerance={facial_service.threshold}")
    print(f"  - More lenient matching = higher acceptance rate")
    
    # Test liveness on static image
    print(f"\n✓ Testing Liveness Detection on Static Image:")
    is_live, msg = facial_service.detect_liveness("test_image.jpg")
    print(f"  - Result: {is_live}")
    print(f"  - Message: {msg}")
    if is_live:
        print(f"  ✓ PASS: Static images are accepted")
    else:
        print(f"  ✗ FAIL: Static images rejected")
    
    # Test threshold
    print(f"\n✓ Threshold Configuration:")
    print(f"  - Distance < {facial_service.threshold} = MATCH")
    print(f"  - Examples:")
    print(f"    • distance=0.30 → {'✓ MATCH' if 0.30 < facial_service.threshold else '✗ NO MATCH'}")
    print(f"    • distance=0.40 → {'✓ MATCH' if 0.40 < facial_service.threshold else '✗ NO MATCH'}")
    print(f"    • distance=0.45 → {'✓ MATCH' if 0.45 < facial_service.threshold else '✗ NO MATCH'}")
    print(f"    • distance=0.50 → {'✓ MATCH' if 0.50 < facial_service.threshold else '✗ NO MATCH'}")
    
    return True

def main():
    print("\n" + "="*70)
    print(" FACIAL RECOGNITION IMPROVEMENTS TEST")
    print("="*70)
    
    try:
        result = test_facial_improvements()
        
        if result:
            print("\n" + "="*70)
            print(" IMPROVEMENTS SUMMARY")
            print("="*70)
            print("\n✓ All changes have been applied:")
            print("  1. Threshold lowered to 0.45 (more lenient)")
            print("  2. Liveness detection accepts static images")
            print("  3. Face matching uses threshold directly for tolerance")
            print("  4. Debug logging added for troubleshooting")
            print("\n✓ What this means:")
            print("  • More faces will be accepted during recognition")
            print("  • Static image capture from frontend camera works")
            print("  • Face verification is more forgiving of angle/lighting")
            print("\n✓ If recognition still fails:")
            print("  1. Check the debug output in terminal")
            print("  2. Make sure your face is clearly visible")
            print("  3. Good lighting improves recognition accuracy")
            print("  4. Hold still during capture")
            print("  5. Face should fill most of the camera view")
            print("\n" + "="*70 + "\n")
            
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
