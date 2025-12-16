"""
Gesture Classifier for recognizing hand gestures.
"""
import numpy as np


class GestureClassifier:
    """Classify hand gestures from landmarks."""
    
    # MediaPipe hand landmark indices
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20
    
    def __init__(self):
        """Initialize gesture classifier."""
        pass
    
    def classify(self, landmarks):
        """Classify gesture from landmarks.
        
        Returns: gesture_name (str) or None
        """
        if not landmarks or len(landmarks) < 21:
            return None
            
        # Convert to numpy array for easier manipulation
        lm = np.array(landmarks)
        
        # Check for open palm
        if self._is_open_palm(lm):
            return "open_palm"
        
        # Check for fist
        if self._is_fist(lm):
            return "fist"
        
        # Check for thumbs up
        if self._is_thumbs_up(lm):
            return "thumbs_up"
        
        # Check for thumbs down
        if self._is_thumbs_down(lm):
            return "thumbs_down"
        
        return None
    
    def _get_finger_states(self, lm):
        """Get extended/curled state of fingers (excluding thumb).
        
        Returns:
            tuple: (extended_count, curled_count)
        """
        fingertips = [self.INDEX_TIP, self.MIDDLE_TIP, self.RING_TIP, self.PINKY_TIP]
        pip_joints = [self.INDEX_PIP, self.MIDDLE_PIP, self.RING_PIP, self.PINKY_PIP]
        
        extended_count = 0
        curled_count = 0
        for tip_idx, pip_idx in zip(fingertips, pip_joints):
            if lm[tip_idx][1] < lm[pip_idx][1]:  # Tip above PIP (extended)
                extended_count += 1
            else:  # Tip below PIP (curled)
                curled_count += 1
        
        return extended_count, curled_count
    
    def _is_open_palm(self, lm):
        """Check if hand is in open palm gesture."""
        extended_count, _ = self._get_finger_states(lm)
        thumb_extended = lm[self.THUMB_TIP][0] > lm[self.THUMB_IP][0]
        return extended_count >= 3 and thumb_extended
    
    def _is_fist(self, lm):
        """Check if hand is in fist gesture."""
        _, curled_count = self._get_finger_states(lm)
        thumb_curled = lm[self.THUMB_TIP][0] < lm[self.THUMB_IP][0]
        return curled_count >= 3 and thumb_curled
    
    def _is_thumbs_up(self, lm):
        """Check if hand is in thumbs up gesture."""
        thumb_up = lm[self.THUMB_TIP][1] < lm[self.THUMB_MCP][1]
        _, curled_count = self._get_finger_states(lm)
        return thumb_up and curled_count >= 3
    
    def _is_thumbs_down(self, lm):
        """Check if hand is in thumbs down gesture."""
        thumb_down = lm[self.THUMB_TIP][1] > lm[self.THUMB_MCP][1]
        _, curled_count = self._get_finger_states(lm)
        return thumb_down and curled_count >= 3
    
    def get_wrist_position(self, landmarks):
        """Get wrist x position (normalized 0-1)."""
        if not landmarks or len(landmarks) < 21:
            return None
        return landmarks[self.WRIST][0]  # x coordinate

