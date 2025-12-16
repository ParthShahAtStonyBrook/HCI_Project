"""
OpenCV-based video display for reliable video window on all platforms.
"""
import cv2
import time


class VideoDisplay:
    """OpenCV-based video display that works reliably on all platforms."""
    
    def __init__(self, video_path):
        """Initialize video display.
        
        Args:
            video_path: Path to video file
        """
        self.video_path = video_path
        self.cap = None
        self.is_playing = False
        self.current_frame = None
        self.current_position = 0.0
        self.total_frames = 0
        self.fps = 30.0
        self.playback_speed = 1.0  # Start at normal speed (1.0x)
        self.window_name = "Video Player"
        self.last_frame_time = 0
        self.frame_interval = 0.0  # Time between frames based on FPS and speed
        self.window_positioned = False  # Track if window has been positioned
        self.display_width = 640  # Match camera window size
        self.display_height = 480  # Match camera window size
        
    def load(self):
        """Load video file."""
        try:
            self.cap = cv2.VideoCapture(self.video_path)
            if not self.cap.isOpened():
                print(f"Error: Could not open video file: {self.video_path}")
                return False
            
            # Get video properties
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            if self.fps <= 0:
                self.fps = 30.0  # Default FPS
            
            # Initialize frame interval for normal speed (1.0x)
            self.frame_interval = 1.0 / (self.fps * self.playback_speed)
            
            # Create window with fixed size to match camera window
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
            # Resize window to match camera window size (640x480)
            cv2.resizeWindow(self.window_name, self.display_width, self.display_height)
            
            print(f"✓ Video loaded: {self.video_path}")
            print(f"  Frames: {self.total_frames}, FPS: {self.fps:.2f}, Speed: {self.playback_speed:.1f}x")
            print(f"  Frame interval: {self.frame_interval:.4f}s (target: {1.0/self.frame_interval:.1f} fps)")
            return True
        except Exception as e:
            print(f"Error loading video: {e}")
            return False
    
    def play(self):
        """Start video playback."""
        if not self.cap or not self.cap.isOpened():
            return False
        
        # Ensure speed is set correctly and frame_interval is calculated
        if self.frame_interval <= 0 and self.fps > 0:
            self.frame_interval = 1.0 / (self.fps * self.playback_speed)
        
        self.is_playing = True
        self.last_frame_time = time.time()  # Reset timing when starting playback
        return True
    
    def pause(self):
        """Pause video playback."""
        self.is_playing = False
    
    def stop(self):
        """Stop video playback (same as pause)."""
        self.is_playing = False
    
    def set_position(self, position):
        """Set video position (0.0 to 1.0)."""
        if not self.cap:
            return False
        
        position = max(0.0, min(1.0, position))
        frame_number = int(position * self.total_frames)
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        self.current_position = position
        return True
    
    def get_position(self):
        """Get current video position (0.0 to 1.0)."""
        if not self.cap:
            return 0.0
        
        current_frame = self.cap.get(cv2.CAP_PROP_POS_FRAMES)
        if self.total_frames > 0:
            self.current_position = current_frame / self.total_frames
        return self.current_position
    
    def set_speed(self, speed):
        """Set playback speed multiplier."""
        old_speed = self.playback_speed
        self.playback_speed = max(0.5, min(3.0, speed))
        
        # Recalculate frame interval based on new speed
        # Higher speed = smaller interval (frames shown faster)
        # Lower speed = larger interval (frames shown slower)
        if self.fps > 0:
            self.frame_interval = 1.0 / (self.fps * self.playback_speed)
        
        # Debug output
        if old_speed != self.playback_speed:
            print(f"✓ Video speed changed: {old_speed:.1f}x -> {self.playback_speed:.1f}x")
            print(f"  Frame interval: {self.frame_interval:.4f}s (FPS: {self.fps:.2f})")
        
        return self.playback_speed
    
    def get_speed(self):
        """Get current playback speed."""
        return self.playback_speed
    
    def has_ended(self):
        """Check if video has ended."""
        if not self.cap:
            return True
        current_frame = self.cap.get(cv2.CAP_PROP_POS_FRAMES)
        return current_frame >= self.total_frames - 1
    
    def update(self):
        """Update video frame - call this from main thread.
        
        Returns:
            True if frame was updated, False otherwise
        """
        if not self.cap or not self.cap.isOpened():
            return False
        
        if not self.is_playing:
            return False
        
        # Ensure frame_interval is valid
        if self.frame_interval <= 0:
            self.frame_interval = 1.0 / (self.fps * self.playback_speed)
        
        # Check if enough time has passed for next frame (based on FPS and speed)
        current_time = time.time()
        
        # Initialize last_frame_time if not set (first call after play())
        if self.last_frame_time == 0:
            self.last_frame_time = current_time
        
        elapsed = current_time - self.last_frame_time
        
        # Calculate how many frames should have been displayed since last update
        # This allows us to catch up if the main loop is slower than video FPS
        if self.frame_interval > 0:
            frames_needed = elapsed / self.frame_interval
        else:
            frames_needed = 1.0
        
        # Update frame if enough time has passed (at least one frame interval)
        if frames_needed >= 1.0:
            # Read and display the current frame
            # If we're behind (frames_needed > 1), we'll skip intermediate frames to catch up
            ret, frame = self.cap.read()
            if not ret:
                # Video ended
                self.is_playing = False
                # Reset to beginning
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                return False
            
            self.current_frame = frame
            
            # Update last_frame_time based on actual frames displayed
            # Account for the time used by the frame we just displayed
            self.last_frame_time = current_time - (elapsed - self.frame_interval)
            
            # Resize frame to match camera window size (640x480)
            if frame is not None:
                frame = cv2.resize(frame, (self.display_width, self.display_height))
            
            # Position window at top right on first display
            if not self.window_positioned and frame is not None:
                try:
                    # Position at top right using a fixed offset
                    # Camera window is at (50, 50), so position video window to the right
                    # Use a fixed x position that works for most screen sizes
                    # Typical setup: camera (640px) at x=50, video at x=750 (leaves gap)
                    x_position = 750  # Position to the right of typical camera window
                    cv2.moveWindow(self.window_name, x_position, 50)
                    # Ensure window size matches camera window
                    cv2.resizeWindow(self.window_name, self.display_width, self.display_height)
                    self.window_positioned = True
                except (cv2.error, Exception):
                    # If positioning fails, continue normally
                    pass
            
            # Display frame (must be called from main thread)
            cv2.imshow(self.window_name, frame)
            
            # Update position
            self.get_position()
            
            return True
        
        return False
    
    def release(self):
        """Release resources."""
        self.stop()
        if self.cap:
            self.cap.release()
        try:
            cv2.destroyWindow(self.window_name)
        except cv2.error:
            pass

