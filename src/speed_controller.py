"""
Speed Controller for playback speed adjustment.
"""
import time


class SpeedController:
    """Controls video playback speed adjustments."""
    
    def __init__(self, min_speed=0.5, max_speed=3.0, step=0.5):
        """Initialize speed controller.
        
        Args:
            min_speed: Minimum playback speed
            max_speed: Maximum playback speed
            step: Speed adjustment step size
        """
        self.min_speed = min_speed
        self.max_speed = max_speed
        self.step = step
        self.current_speed = 1.0
        self.last_change_time = 0
        self.display_duration = 2.0  # Show speed indicator for 2 seconds
        
    def increase_speed(self):
        """Increase playback speed by step."""
        new_speed = min(self.max_speed, self.current_speed + self.step)
        if new_speed != self.current_speed:
            self.current_speed = new_speed
            self.last_change_time = time.time()
            return self.current_speed
        return None
    
    def decrease_speed(self):
        """Decrease playback speed by step."""
        new_speed = max(self.min_speed, self.current_speed - self.step)
        if new_speed != self.current_speed:
            self.current_speed = new_speed
            self.last_change_time = time.time()
            return self.current_speed
        return None
    
    def set_speed(self, speed):
        """Set playback speed directly."""
        self.current_speed = max(self.min_speed, min(self.max_speed, speed))
        self.last_change_time = time.time()
        return self.current_speed
    
    def get_speed(self):
        """Get current playback speed."""
        return self.current_speed
    
    def should_display_speed(self):
        """Check if speed indicator should be displayed."""
        if self.last_change_time == 0:
            return False
        elapsed = time.time() - self.last_change_time
        return elapsed < self.display_duration

