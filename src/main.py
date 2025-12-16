"""
Main application for Hands-Free Media Control.
"""
import cv2
import os

from video_display import VideoDisplay
from hand_detector import HandDetector
from gesture_classifier import GestureClassifier
from scrubbing_controller import ScrubbingController
from speed_controller import SpeedController
from utils import draw_text, draw_progress_bar


class GestureMediaControl:
    """Main application class."""
    
    def __init__(self, video_path=None, camera_index=0):
        """Initialize the application.
        
        Args:
            video_path: Path to video file (optional)
            camera_index: Webcam index (default: 0)
        """
        # Initialize components
        self.video_display = None  # OpenCV-based video display
        self.hand_detector = HandDetector(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.gesture_classifier = GestureClassifier()
        self.scrubbing_controller = ScrubbingController(smoothing_alpha=0.7)
        self.speed_controller = SpeedController(min_speed=0.5, max_speed=3.0, step=0.5)
        
        # Video setup - use OpenCV for reliable video display
        self.video_path = video_path
        if video_path:
            if os.path.exists(video_path):
                # Use OpenCV VideoDisplay for reliable video window
                self.video_display = VideoDisplay(video_path)
                if self.video_display.load():
                    print(f"✓ Video loaded successfully: {video_path}")
                    # Ensure video starts at normal speed (1.0x)
                    self.video_display.set_speed(1.0)
                    # Auto-start video playback
                    print("  Auto-starting video playback...")
                    if self.video_display.play():
                        print("  ✓ Video playback started automatically at 1.0x speed")
                        print("  ✓ Video window should be visible now!")
                    else:
                        print("  ⚠ Failed to auto-start. Press 'p' to play/pause")
                else:
                    print(f"Warning: Could not load video file: {video_path}")
                    print("Video controls will still work if you load a video manually.")
            else:
                print(f"Warning: Video file not found: {video_path}")
                print("Video controls will still work if you provide a valid video path.")
        
        # Camera setup
        self.cap = cv2.VideoCapture(camera_index)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # State
        self.last_gesture = None
        self.gesture_hold_time = 0
        self.gesture_threshold = 10  # Frames to hold gesture before action
        self.processed_gestures = set()  # Track which gestures have been processed (for one-time triggers)
        
    def process_gesture(self, gesture):
        """Process detected gesture."""
        # Reset processed gestures when gesture changes
        if gesture != self.last_gesture:
            self.last_gesture = gesture
            self.gesture_hold_time = 0
            # Clear processed gestures when switching to a new gesture
            self.processed_gestures.clear()
            return
        
        self.gesture_hold_time += 1
        
        if self.gesture_hold_time < self.gesture_threshold:
            return
        
        # Process gesture based on current mode
        if self.scrubbing_controller.is_active:
            # In scrubbing mode
            if gesture == "fist":
                # Only process fist once when it appears
                if "fist_processed" not in self.processed_gestures:
                    # Commit scrub
                    position = self.scrubbing_controller.commit_scrub()
                    if position is not None:
                        if self.video_display:
                            self.video_display.set_position(position)
                        print(f"✓ Scrubbed to position: {position:.2%}")
                    self.processed_gestures.add("fist_processed")
        else:
            # Normal mode
            if gesture == "open_palm":
                # Only enter scrubbing mode once
                if "open_palm_processed" not in self.processed_gestures:
                    # Get current video position to start scrubbing from there
                    current_video_pos = 0.5  # Default
                    if self.video_display:
                        current_video_pos = self.video_display.get_position()
                    self.scrubbing_controller.enter_scrubbing_mode(initial_position=current_video_pos)
                    print(f"✓ Entered scrubbing mode (starting from {current_video_pos:.1%})")
                    self.processed_gestures.add("open_palm_processed")
            elif gesture == "thumbs_up":
                # Increase speed only once per gesture appearance
                if "thumbs_up_processed" not in self.processed_gestures:
                    new_speed = self.speed_controller.increase_speed()
                    if new_speed is not None:
                        if self.video_display:
                            actual_speed = self.video_display.set_speed(new_speed)
                            print(f"✓ Speed increased to {actual_speed:.1f}x")
                        else:
                            print(f"✓ Speed increased to {new_speed:.1f}x (video not loaded)")
                    self.processed_gestures.add("thumbs_up_processed")
            elif gesture == "thumbs_down":
                # Decrease speed only once per gesture appearance
                if "thumbs_down_processed" not in self.processed_gestures:
                    new_speed = self.speed_controller.decrease_speed()
                    if new_speed is not None:
                        if self.video_display:
                            actual_speed = self.video_display.set_speed(new_speed)
                            print(f"✓ Speed decreased to {actual_speed:.1f}x")
                        else:
                            print(f"✓ Speed decreased to {new_speed:.1f}x (video not loaded)")
                    self.processed_gestures.add("thumbs_down_processed")
    
    def update_scrubbing(self, landmarks):
        """Update scrubbing position based on wrist."""
        if self.scrubbing_controller.is_active:
            wrist_x = self.gesture_classifier.get_wrist_position(landmarks)
            if wrist_x is not None:
                self.scrubbing_controller.update_wrist_position(wrist_x)
    
    def draw_overlays(self, img):
        """Draw UI overlays on image."""
        h, w = img.shape[:2]
        
        # Draw scrubbing progress bar if in scrubbing mode
        if self.scrubbing_controller.is_active:
            target_pos = self.scrubbing_controller.get_current_target()
            # If no target yet, show current video position
            if target_pos is None and self.video_display:
                target_pos = self.video_display.get_position()
            
            if target_pos is not None:
                draw_progress_bar(img, target_pos, width=w-100, height=30, 
                                pos=(50, h-80), color=(0, 255, 255))
                draw_text(img, f"SCRUBBING MODE - Position: {target_pos:.1%} - Make fist to confirm", 
                         (50, h-100), color=(0, 255, 255), scale=0.6)
            else:
                draw_text(img, "SCRUBBING MODE - Move hand horizontally", 
                         (50, h-80), color=(0, 255, 255), scale=0.6)
        
        # Draw speed indicator if recently changed
        if self.speed_controller.should_display_speed():
            speed = self.speed_controller.get_speed()
            draw_text(img, f"Speed: {speed:.1f}x", (50, 30), 
                     color=(255, 255, 0), scale=0.8, thickness=2)
        
        # Draw current gesture
        if self.last_gesture:
            draw_text(img, f"Gesture: {self.last_gesture.upper()}", 
                     (50, 60), color=(255, 255, 255), scale=0.6)
        
        # Draw video position if playing
        if self.video_display and self.video_display.is_playing:
            pos = self.video_display.get_position()
            if pos >= 0:
                draw_progress_bar(img, pos, width=w-100, height=20, 
                                pos=(50, h-40), color=(0, 255, 0))
                draw_text(img, f"Position: {pos:.1%}", (w-200, h-35), 
                         color=(255, 255, 255), scale=0.5)
        
        # Draw keyboard help hint at bottom
        draw_text(img, "Press 'h' for help | Click window for keyboard focus", 
                 (50, h-20), color=(200, 200, 200), scale=0.5)
        
        return img
    
    def run(self):
        """Main application loop."""
        print("\n" + "="*60)
        print("Starting Hands-Free Media Control...")
        print("="*60)
        print("\nGesture Controls:")
        print("  - Open Palm: Enter scrubbing mode")
        print("  - Fist (in scrubbing): Confirm and seek")
        print("  - Thumbs Up: Increase speed")
        print("  - Thumbs Down: Decrease speed")
        print("\nKeyboard Controls:")
        print("  - Press 'q' or ESC to quit")
        print("  - Press 'p' to play/pause video")
        print("  - Press 's' to start video playback")
        print("  - Press 'h' to show help")
        print("\n⚠ IMPORTANT - Keyboard Input:")
        print("  1. Click on the 'Hands-Free Media Control' window to give it focus")
        print("  2. The window must be active (in front) for keyboard commands to work")
        print("  3. If keys don't work, click the window again and try")
        print("  4. You should see key press feedback in the terminal when keys work")
        if self.video_path:
            print(f"\nVideo file: {self.video_path}\n")
        print("="*60 + "\n")
        
        if not self.cap.isOpened():
            print("Error: Could not open webcam")
            return
        
        # Create and position camera window at top left
        camera_window_name = "Hands-Free Media Control"
        cv2.namedWindow(camera_window_name, cv2.WINDOW_NORMAL)
        try:
            cv2.moveWindow(camera_window_name, 50, 50)  # Top left position
            # Set window size to 640x480 to match video window
            cv2.resizeWindow(camera_window_name, 640, 480)
        except cv2.error:
            pass  # If positioning fails, window will appear at default position
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            # Update video display (must be on main thread for OpenCV)
            if self.video_display:
                # Check if video has ended
                if self.video_display.has_ended():
                    if self.video_display.is_playing:  # Only print once
                        print("\n✓ Video playback ended")
                        print("  Press 'p' to restart from beginning, or 'q' to quit")
                    self.video_display.pause()
                    # Reset to beginning for next play
                    self.video_display.set_position(0.0)
                else:
                    # Update video frame display - call multiple times to catch up if needed
                    max_updates = 5  # Allow up to 5 frame updates per loop iteration
                    for _ in range(max_updates):
                        if not self.video_display.update():
                            break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Detect hands
            landmarks_list, _, _ = self.hand_detector.detect(frame, draw=True)
            
            # Process first hand detected
            if landmarks_list:
                landmarks = landmarks_list[0]
                
                # Classify gesture
                gesture = self.gesture_classifier.classify(landmarks)
                
                if gesture:
                    self.process_gesture(gesture)
                
                # Update scrubbing if active
                self.update_scrubbing(landmarks)
            else:
                # Reset gesture tracking when no hand detected
                # But don't exit scrubbing mode automatically - user needs to commit with fist
                if self.last_gesture != "open_palm":  # Only reset if not in scrubbing mode
                    self.last_gesture = None
                    self.gesture_hold_time = 0
            
            # Draw overlays
            self.draw_overlays(frame)
            
            # Show frame
            cv2.imshow(camera_window_name, frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            # Check if window was closed
            try:
                if cv2.getWindowProperty("Hands-Free Media Control", cv2.WND_PROP_VISIBLE) < 1:
                    break
            except cv2.error:
                # Window was closed
                break
            
            # Process keyboard commands
            if key != 255 and key != -1:  # Valid key pressed
                if key == ord('q') or key == 27:  # 'q' or ESC
                    print("\n✓ Quitting...")
                    break
                elif key == ord('p'):
                    if self.video_display:
                        if self.video_display.is_playing:
                            self.video_display.pause()
                            print("✓ Playback paused")
                        else:
                            self.video_display.play()
                            print("✓ Playback resumed")
                    else:
                        print("⚠ No video loaded. Use --video to specify a video file.")
                elif key == ord('s'):
                    if self.video_display:
                        if self.video_display.play():
                            print("✓ Starting video playback...")
                        else:
                            print("✗ Failed to start video playback.")
                    else:
                        print("⚠ No video loaded. Use --video to specify a video file.")
                elif key == ord('h'):
                    print("\n" + "="*50)
                    print("Keyboard Controls:")
                    print("  'q' or ESC - Quit")
                    print("  'p' - Play/Pause video")
                    print("  's' - Start video playback")
                    print("  'h' - Show this help")
                    print("="*50 + "\n")
        
        # Cleanup
        self.cleanup()
    
    def cleanup(self):
        """Clean up resources."""
        print("Cleaning up...")
        self.cap.release()
        if self.video_display:
            self.video_display.release()
        cv2.destroyAllWindows()
        self.hand_detector.release()
        print("Done.")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Hands-Free Media Control")
    parser.add_argument("--video", type=str, help="Path to video file")
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default: 0)")
    
    args = parser.parse_args()
    
    # Check if video path provided
    video_path = args.video
    if not video_path:
        # Try default sample video
        default_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "assets", "sample_video.mp4"
        )
        if os.path.exists(default_path):
            video_path = default_path
        else:
            print("Warning: No video file specified. Use --video to specify a video file.")
            print("You can still use gesture controls, but video playback requires a file.")
    
    app = GestureMediaControl(video_path=video_path, camera_index=args.camera)
    app.run()


if __name__ == "__main__":
    main()

