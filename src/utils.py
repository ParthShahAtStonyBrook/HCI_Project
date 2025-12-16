"""
Utility functions for gesture media control.
"""
import cv2


def draw_text(img, text, pos, color=(255, 255, 255), scale=0.7, thickness=2):
    """Draw text on image."""
    cv2.putText(img, text, pos, cv2.FONT_HERSHEY_SIMPLEX, scale, color, thickness)
    return img


def draw_progress_bar(img, progress, width=400, height=20, pos=(50, 50), color=(0, 255, 0)):
    """Draw a progress bar on the image."""
    x, y = pos
    # Background
    cv2.rectangle(img, (x, y), (x + width, y + height), (100, 100, 100), -1)
    # Progress
    progress_width = int(width * progress)
    cv2.rectangle(img, (x, y), (x + progress_width, y + height), color, -1)
    # Border
    cv2.rectangle(img, (x, y), (x + width, y + height), (255, 255, 255), 2)
    return img


def smooth_value(current, previous, alpha=0.7):
    """Exponential moving average smoothing."""
    if previous is None:
        return current
    return alpha * current + (1 - alpha) * previous

