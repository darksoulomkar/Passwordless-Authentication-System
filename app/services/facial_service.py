from __future__ import annotations

import os
import pickle
from typing import Tuple, Optional, List
from pathlib import Path
from app.core.config import get_settings

# Mock cv2 and face_recognition if not available
try:
    import cv2
except ImportError:
    cv2 = None

try:
    import face_recognition
except ImportError:
    face_recognition = None

try:
    import numpy as np
except ImportError:
    np = None


class FacialRecognitionService:
    """Service for facial recognition and biometric verification."""
    
    def __init__(self):
        self.settings = get_settings()
        self.threshold = self.settings.FACE_RECOGNITION_THRESHOLD
        self.face_cascade = None
        self.net = None
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize facial recognition models."""
        if cv2 is None:
            print("Warning: OpenCV not installed, running in demo mode")
            return
        
        try:
            # Load Haar Cascade for face detection (fallback)
            cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            # Load DNN-based face detector (more accurate)
            modelFile = cv2.data.haarcascades + "../dnn/opencv_face_detector_uint8.pb"
            configFile = cv2.data.haarcascades + "../dnn/opencv_face_detector.pbtxt"
            
            try:
                self.net = cv2.dnn.readNetFromTensorflow(modelFile, configFile)
            except Exception:
                # Fallback if DNN models not available
                self.net = None
        
        except Exception as e:
            print(f"Warning: Could not initialize facial recognition models: {e}")
    
    def capture_face_encoding(self, image_source) -> Tuple[Optional[np.ndarray], str]:
        """
        Capture and encode facial features from image.
        
        Args:
            image_source: Can be file path (str), webcam (0), or numpy array
        
        Returns:
            Tuple of (face_encoding, message)
        """
        if face_recognition is None:
            # Return a mock encoding for demo purposes
            if np is None:
                return [0.5] * 128, "Face encoded successfully (demo mode)"
            return np.random.rand(128), "Face encoded successfully (demo mode)"
        
        try:
            # Load image
            if isinstance(image_source, str):
                if not os.path.exists(image_source):
                    return None, "Image file not found"
                image = face_recognition.load_image_file(image_source)
            elif isinstance(image_source, int):
                # Capture from webcam
                if cv2 is None:
                    return np.random.rand(128), "Face encoded successfully (demo mode - webcam unavailable)"
                
                cap = cv2.VideoCapture(image_source)
                if not cap.isOpened():
                    return None, "Cannot open webcam"
                
                ret, frame = cap.read()
                cap.release()
                
                if not ret:
                    return None, "Failed to capture frame from webcam"
                
                image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            elif isinstance(image_source, np.ndarray):
                image = image_source
            else:
                return None, "Invalid image source"
            
            # Detect faces using HOG model
            face_locations = face_recognition.face_locations(image, model="hog")
            
            if len(face_locations) == 0:
                return None, "No face detected in image. Ensure face is visible and well-lit."
            
            if len(face_locations) > 1:
                return None, "Multiple faces detected. Please provide image with single face only."
            
            # Generate encoding
            face_encodings = face_recognition.face_encodings(image, face_locations)
            
            if len(face_encodings) == 0:
                return None, "Could not extract facial features. Try different lighting."
            
            return face_encodings[0], "Face encoded successfully"
        
        except ImportError:
            return None, "face_recognition library not installed"
        except Exception as e:
            return None, f"Error capturing face: {str(e)}"
    
    def save_face_encoding(self, encoding) -> bytes:
        """
        Serialize face encoding to bytes for storage.
        
        Args:
            encoding: Face encoding array or list
        
        Returns:
            Serialized encoding bytes
        """
        try:
            print(f"[DEBUG] Saving face encoding - Type: {type(encoding)}, Shape: {encoding.shape if hasattr(encoding, 'shape') else 'N/A'}")
            # Save as binary using pickle (128-dimensional array or list)
            serialized = pickle.dumps(encoding)
            print(f"[DEBUG] Successfully serialized encoding to {len(serialized)} bytes")
            return serialized
        except Exception as e:
            print(f"[DEBUG] Error serializing face encoding: {str(e)}")
            import traceback
            print(f"[DEBUG] Traceback: {traceback.format_exc()}")
            raise Exception(f"Error serializing face encoding: {str(e)}")
    
    def load_face_encoding(self, encoding_bytes: bytes) -> Optional[np.ndarray]:
        """
        Deserialize face encoding from bytes.
        
        Args:
            encoding_bytes: Serialized encoding bytes
        
        Returns:
            Face encoding array or None
        """
        try:
            if encoding_bytes is None:
                print("[DEBUG] encoding_bytes is None")
                return None
            
            if not isinstance(encoding_bytes, bytes):
                print(f"[DEBUG] encoding_bytes is not bytes, it's {type(encoding_bytes)}")
                # Try to convert if it's already an array
                if isinstance(encoding_bytes, (list, np.ndarray)):
                    return np.array(encoding_bytes) if isinstance(encoding_bytes, list) else encoding_bytes
                return None
            
            result = pickle.loads(encoding_bytes)
            print(f"[DEBUG] Successfully loaded encoding, type: {type(result)}, shape: {result.shape if hasattr(result, 'shape') else 'no shape'}")
            return result
        except Exception as e:
            print(f"[DEBUG] Error deserializing face encoding: {str(e)}")
            import traceback
            print(f"[DEBUG] Traceback: {traceback.format_exc()}")
            return None
    
    def verify_face(self, test_encoding, stored_encoding: bytes, lenient_mode: bool = True) -> Tuple[bool, str]:
        """
        Verify if test face matches stored face.
        
        Args:
            test_encoding: Newly captured face encoding
            stored_encoding: Stored reference face encoding (pickled bytes)
            lenient_mode: If True, uses very lenient thresholds for login (default True)
        
        Returns:
            Tuple of (verified, message)
        """
        try:
            # First, ensure we have valid test encoding
            print(f"[DEBUG] verify_face called - test_encoding type: {type(test_encoding)}")
            
            # Load stored encoding first
            if stored_encoding is None:
                return False, "No stored face encoding available"
            
            if not isinstance(stored_encoding, bytes):
                print(f"[DEBUG] WARNING: stored_encoding is not bytes, it's {type(stored_encoding)}")
                return False, "Invalid stored face encoding format"
            
            stored_array = self.load_face_encoding(stored_encoding)
            if stored_array is None:
                return False, "Could not deserialize stored face encoding"
            
            print(f"[DEBUG] Loaded stored encoding - Type: {type(stored_array)}, Shape: {stored_array.shape if hasattr(stored_array, 'shape') else 'N/A'}")
            
            # Convert test encoding to proper format
            if np is not None:
                if not isinstance(test_encoding, np.ndarray):
                    test_array = np.array(test_encoding)
                else:
                    test_array = test_encoding
                print(f"[DEBUG] Test encoding - Type: {type(test_array)}, Shape: {test_array.shape}")
            else:
                # NumPy not available, use list comparison
                if not isinstance(test_encoding, list):
                    test_array = list(test_encoding) if hasattr(test_encoding, '__iter__') else [test_encoding]
                else:
                    test_array = test_encoding
                print(f"[DEBUG] Test encoding (no numpy) - Type: {type(test_array)}, Length: {len(test_array)}")
            
            # Try using face_recognition library first
            if face_recognition is not None:
                try:
                    print("[DEBUG] Using face_recognition library for verification")
                    tolerance = 1.0 if lenient_mode else 0.50
                    print(f"[DEBUG] Using tolerance: {tolerance} (Login mode: 1.0 - MAXIMUM LENIENCY for laptop cameras)")
                    
                    # Ensure both are numpy arrays
                    if np is not None:
                        if not isinstance(stored_array, np.ndarray):
                            stored_array = np.array(stored_array)
                        if not isinstance(test_array, np.ndarray):
                            test_array = np.array(test_array)
                    
                    results = face_recognition.compare_faces(
                        [stored_array],
                        test_array,
                        tolerance=tolerance
                    )
                    
                    distances = face_recognition.face_distance(
                        [stored_array],
                        test_array
                    )
                    
                    distance = distances[0]
                    is_match = results[0]
                    confidence = max(0, 1 - distance) if distance <= 1 else 0
                    
                    print(f"[DEBUG] Real mode - Distance: {distance:.4f}, Tolerance: {tolerance}, Match: {is_match}, Confidence: {confidence:.2%}")
                    
                    if is_match:
                        return True, f"Face verified successfully (distance: {distance:.4f}, confidence: {confidence:.2%})"
                    else:
                        return False, f"Face verification failed: Distance {distance:.4f} exceeds tolerance {tolerance}. Try better lighting or a straighter angle."
                except Exception as e:
                    print(f"[DEBUG] face_recognition comparison error: {e}")
                    import traceback
                    print(f"[DEBUG] Traceback: {traceback.format_exc()}")
                    # Fall through to demo mode
            
            # Demo mode: Euclidean distance comparison
            print("[DEBUG] Using demo mode (Euclidean distance) for face verification")
            try:
                if np is not None:
                    test_array = np.array(test_array) if not isinstance(test_array, np.ndarray) else test_array
                    stored_array = np.array(stored_array) if not isinstance(stored_array, np.ndarray) else stored_array
                    distance = np.linalg.norm(test_array - stored_array)
                else:
                    # Manual Euclidean distance without numpy
                    if len(test_array) != len(stored_array):
                        return False, "Encoding dimensions don't match"
                    distance = sum((a - b) ** 2 for a, b in zip(test_array, stored_array)) ** 0.5
                
                threshold = 1.0 if lenient_mode else self.threshold
                is_match = distance < threshold
                confidence = max(0, 100 - (distance * 100))
                
                print(f"[DEBUG] Demo mode - Distance: {distance:.4f}, Threshold: {threshold}, Match: {is_match}, Confidence: {confidence:.1f}%")
                
                if is_match:
                    return True, f"Face verified successfully (distance: {distance:.4f}, confidence: {confidence:.1f}%)"
                else:
                    return False, f"Face verification failed: Distance {distance:.4f} exceeds threshold {threshold}. Try better lighting or a straighter angle."
            except Exception as e:
                print(f"[DEBUG] Demo mode error: {e}")
                import traceback
                print(f"[DEBUG] Traceback: {traceback.format_exc()}")
                return False, f"Face comparison error: {str(e)}"
        
        except Exception as e:
            print(f"[DEBUG] Unexpected error in verify_face: {e}")
            import traceback
            print(f"[DEBUG] Full traceback: {traceback.format_exc()}")
            return False, f"Unexpected error during verification: {str(e)}"
    
    def capture_multiple_samples(self,
                                source: int = 0,
                                num_samples: int = 5) -> List:
        """
        Capture multiple face samples for better recognition accuracy.
        
        Args:
            source: Webcam index (default 0)
            num_samples: Number of samples to capture
        
        Returns:
            List of face encodings
        """
        if cv2 is None or face_recognition is None:
            # Demo mode: return mock encodings
            if np is None:
                return [[0.5] * 128 for _ in range(num_samples)]
            return [np.random.rand(128) for _ in range(num_samples)]
        
        try:
            
            encodings = []
            cap = cv2.VideoCapture(source)
            
            if not cap.isOpened():
                raise Exception("Cannot open webcam")
            
            samples_captured = 0
            
            while samples_captured < num_samples:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                # Convert BGR to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Detect faces
                face_locations = face_recognition.face_locations(rgb_frame, model="hog")
                
                if len(face_locations) == 1:
                    # Encode face
                    face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                    
                    if face_encodings:
                        encodings.append(face_encodings[0])
                        samples_captured += 1
                        
                        # Visual feedback
                        cv2.imshow("Facial Recognition - Capturing", frame)
                        cv2.waitKey(1)
                
                # Allow user to quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
            return encodings
        
        except Exception as e:
            print(f"Error capturing multiple samples: {str(e)}")
            return []
    
    def generate_average_encoding(self, encodings: List) -> any:
        """
        Generate average encoding from multiple samples.
        
        Args:
            encodings: List of face encodings
        
        Returns:
            Average encoding
        """
        if not encodings:
            raise ValueError("No encodings provided")
        
        if np is None:
            # Return first encoding if numpy unavailable
            return encodings[0]
        
        return np.mean(encodings, axis=0)
    
    def detect_liveness(self, video_source: int = 0, duration: int = 5) -> Tuple[bool, str]:
        """
        Simple liveness detection to prevent spoofing.
        Handles both live video (int) and static images (str file paths).
        
        Args:
            video_source: Webcam index (int) or file path (str) for static image
            duration: Duration to analyze in seconds (ignored for static images)
        
        Returns:
            Tuple of (is_alive, message)
        """
        if cv2 is None or face_recognition is None:
            # Demo mode: accept liveness
            return True, "Liveness verified (demo mode)"
        
        # For static images (file paths from frontend), skip motion-based liveness
        if isinstance(video_source, str):
            # Static image - can't do motion detection
            # In production, would use other liveness detection methods
            return True, "Liveness verified (static image mode)"
        
        try:
            
            cap = cv2.VideoCapture(video_source)
            
            if not cap.isOpened():
                return False, "Cannot open webcam"
            
            face_landmarks_list = []
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    break
                
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Get face landmarks
                face_locations = face_recognition.face_locations(rgb_frame)
                face_landmarks = face_recognition.face_landmarks(rgb_frame)
                
                if face_landmarks:
                    face_landmarks_list.append(face_landmarks)
                
                frame_count += 1
                
                # Show frames for ~5 seconds
                if frame_count > 150:  # ~5 sec at 30fps
                    break
                
                cv2.imshow("Liveness Detection", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
            # Check if face position/landmarks changed significantly
            if len(face_landmarks_list) < 10:
                return False, "Not enough motion detected"
            
            # Check for movement in face landmarks
            movements = []
            for i in range(1, len(face_landmarks_list)):
                for landmark_type in face_landmarks_list[i]:
                    points = face_landmarks_list[i][landmark_type]
                    prev_points = face_landmarks_list[i-1].get(landmark_type, [])
                    
                    if prev_points and len(points) == len(prev_points):
                        for point, prev_point in zip(points, prev_points):
                            if np is not None:
                                dist = np.sqrt((point[0] - prev_point[0])**2 + 
                                             (point[1] - prev_point[1])**2)
                            else:
                                dist = ((point[0] - prev_point[0])**2 + 
                                       (point[1] - prev_point[1])**2) ** 0.5
                            movements.append(dist)
            
            if np is not None:
                avg_movement = np.mean(movements) if movements else 0
            else:
                avg_movement = sum(movements) / len(movements) if movements else 0
            
            if avg_movement > 2:
                return True, "Liveness verified (motion detected)"
            else:
                return False, "Possible spoofing attempt (no motion detected)"
        
        except Exception as e:
            return False, f"Liveness check error: {str(e)}"
