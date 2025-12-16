"""
Scrubbing Controller for timeline navigation.
"""
from utils import smooth_value


class ScrubbingController:
    """Controls video scrubbing based on wrist position."""
    
    def __init__(self, smoothing_alpha=0.7):
        """Initialize scrubbing controller."""
        self.smoothing_alpha = smoothing_alpha
        self.smoothed_wrist_x = None
        self.is_active = False
        self.target_position = None
        self.initial_video_position = None  # Store the video position when scrubbing starts
        self.initial_wrist_position = None  # Store the wrist position when scrubbing starts
        self.smoothed_wrist_change = 0.0  # Smoothed change in wrist position from initial
        
    def enter_scrubbing_mode(self, initial_position=None):
        """Enter scrubbing mode.
        
        Args:
            initial_position: Current video position (0.0 to 1.0) to start scrubbing from
        """
        self.is_active = True
        self.smoothed_wrist_x = None
        self.initial_wrist_position = None  # Will be set on first update_wrist_position call
        self.smoothed_wrist_change = 0.0  # Reset wrist change tracking
        # Initialize target position to current video position if provided
        if initial_position is not None:
            self.initial_video_position = max(0.0, min(1.0, initial_position))
            self.target_position = self.initial_video_position
        else:
            self.initial_video_position = None
        
    def exit_scrubbing_mode(self):
        """Exit scrubbing mode."""
        self.is_active = False
        self.smoothed_wrist_x = None
        self.target_position = None
        self.initial_video_position = None
        self.initial_wrist_position = None
        self.smoothed_wrist_change = 0.0
        
    def update_wrist_position(self, wrist_x):
        """Update wrist position and calculate target video position.
        
        The scrubbing position changes based on the change in wrist position:
        scrubbing_position = video_position + (current_wrist - initial_wrist)
        
        Args:
            wrist_x: Normalized wrist x position (0.0 to 1.0)
            
        Returns:
            Target video position (0.0 to 1.0) or None
        """
        if not self.is_active:
            return None
        
        # On first call, store the initial wrist position
        if self.initial_wrist_position is None:
            self.initial_wrist_position = wrist_x
            # Initialize smoothed wrist change to 0
            self.smoothed_wrist_change = 0.0
        
        # If we have an initial video position, calculate scrubbing based on relative wrist movement
        if self.initial_video_position is not None and self.initial_wrist_position is not None:
            # Calculate the change in wrist position from initial
            wrist_change = wrist_x - self.initial_wrist_position
            
            # Smooth the wrist change to reduce jitter
            self.smoothed_wrist_change = smooth_value(
                wrist_change,
                self.smoothed_wrist_change,
                self.smoothing_alpha
            )
            
            # Apply the change to the initial video position
            # This makes scrubbing relative to wrist movement, not absolute wrist position
            self.target_position = self.initial_video_position + self.smoothed_wrist_change
            
            # Clamp to valid range [0.0, 1.0]
            self.target_position = max(0.0, min(1.0, self.target_position))
            
            return self.target_position
        else:
            # No initial video position - fall back to absolute wrist position
            if self.smoothed_wrist_x is None:
                self.smoothed_wrist_x = wrist_x
            
            # Smooth the wrist position using EMA
            self.smoothed_wrist_x = smooth_value(
                wrist_x, 
                self.smoothed_wrist_x, 
                self.smoothing_alpha
            )
            
            # Map wrist x position to video timeline (0.0 to 1.0)
            self.target_position = max(0.0, min(1.0, self.smoothed_wrist_x))
            
            return self.target_position
    
    def commit_scrub(self):
        """Commit the scrub and return target position."""
        if not self.is_active:
            return None
        
        # Use current target position, or default to 0.5 if not set
        position = self.target_position if self.target_position is not None else 0.5
        self.exit_scrubbing_mode()
        return position
    
    def get_current_target(self):
        """Get current target position without committing."""
        return self.target_position

