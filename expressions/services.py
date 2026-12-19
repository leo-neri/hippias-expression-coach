import cv2
import mediapipe as mp
import numpy as np
from dataclasses import dataclass
from typing import Dict, Tuple, Optional
import asyncio

@dataclass
class ExpressionAnalysis:
    smile_score: float = 0.0
    eye_contact_score: float = 0.0
    engagement_score: float = 0.0
    posture_score: float = 0.0
    gesture_score: float = 0.0
    confidence_score: float = 0.0

class ExpressionAnalyzer:
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.mp_holistic = mp.solutions.holistic
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.holistic = self.mp_holistic.Holistic(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

    async def analyze_frame(self, frame: np.ndarray) -> Optional[ExpressionAnalysis]:
        """Analyze a single frame and return expression metrics."""
        if frame is None:
            return None

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process face and body landmarks in a thread pool to não bloquear o event loop
        loop = asyncio.get_event_loop()
        face_results, holistic_results = await asyncio.gather(
            loop.run_in_executor(None, self.face_mesh.process, rgb_frame),
            loop.run_in_executor(None, self.holistic.process, rgb_frame)
        )

        analysis = ExpressionAnalysis()

        if face_results.multi_face_landmarks:
            face_landmarks = face_results.multi_face_landmarks[0]
            
            # Calculate metrics in parallel
            smile_score, eye_contact_score = await asyncio.gather(
                loop.run_in_executor(None, self._calculate_smile_score, face_landmarks),
                loop.run_in_executor(None, self._calculate_eye_contact_score, face_landmarks)
            )
            
            analysis.smile_score = smile_score
            analysis.eye_contact_score = eye_contact_score
            
            # Calculate engagement based on smile and eye contact
            analysis.engagement_score = (smile_score + eye_contact_score) / 2

        if holistic_results.pose_landmarks:
            # Calculate posture and gesture scores in parallel
            posture_score, gesture_score = await asyncio.gather(
                loop.run_in_executor(None, self._calculate_posture_score, holistic_results.pose_landmarks),
                loop.run_in_executor(None, self._calculate_gesture_score, holistic_results.left_hand_landmarks, holistic_results.right_hand_landmarks)
            )
            
            analysis.posture_score = posture_score
            analysis.gesture_score = gesture_score

        # Calculate overall confidence
        analysis.confidence_score = (
            analysis.smile_score +
            analysis.eye_contact_score +
            analysis.posture_score +
            analysis.gesture_score
        ) / 4

        return analysis

    def _calculate_smile_score(self, landmarks) -> float:
        """Calculate smile score based on mouth landmarks."""
        # Simplified implementation - can be enhanced with more sophisticated metrics
        upper_lip = landmarks.landmark[13]  # Upper lip center
        lower_lip = landmarks.landmark[14]  # Lower lip center
        
        # Calculate vertical distance between lips
        distance = abs(upper_lip.y - lower_lip.y)
        
        # Normalize score between 0 and 1
        return min(max(distance * 5, 0), 1)

    def _calculate_eye_contact_score(self, landmarks) -> float:
        """Calculate eye contact score based on eye landmarks."""
        # Simplified implementation - can be enhanced with gaze detection
        left_eye = landmarks.landmark[386]  # Left eye center
        right_eye = landmarks.landmark[159]  # Right eye center
        
        # Check if eyes are roughly level (good eye contact)
        eye_level_diff = abs(left_eye.y - right_eye.y)
        
        # Normalize score between 0 and 1
        return 1 - min(eye_level_diff * 10, 1)

    def _calculate_posture_score(self, pose_landmarks) -> float:
        """Calculate posture score based on body landmarks."""
        # Simplified implementation - can be enhanced with more sophisticated metrics
        shoulders = [pose_landmarks.landmark[11], pose_landmarks.landmark[12]]
        
        # Check if shoulders are level
        shoulder_level_diff = abs(shoulders[0].y - shoulders[1].y)
        
        # Normalize score between 0 and 1
        return 1 - min(shoulder_level_diff * 5, 1)

    def _calculate_gesture_score(self, left_hand, right_hand) -> float:
        """Calculate gesture score based on hand movements."""
        # If no hands are detected, return low score
        if not left_hand and not right_hand:
            return 0.2
        
        # If at least one hand is detected, return medium score
        if not left_hand or not right_hand:
            return 0.5
        
        # If both hands are detected, return high score
        return 0.8

    def __del__(self):
        """Clean up resources."""
        self.face_mesh.close()
        self.holistic.close()
