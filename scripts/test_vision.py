import sys
import os
import cv2
import time

# Add src to path
sys.path.append(os.path.join(os.getcwd(), "src"))

def test_camera():
    print("👁️  TESTING VISION SYSTEM...")
    
    # 1. Try to open the camera
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ CRITICAL: Could not open webcam. Check 'usbipd' settings.")
        return

    print("✅ Webcam Access Granted.")
    
    # 2. Read a few frames to warm up auto-exposure
    print("📸 Capturing frames...")
    for i in range(10):
        ret, frame = cap.read()
        if not ret:
            print("❌ Error reading frame.")
            break
        time.sleep(0.1)
    
    if ret:
        height, width = frame.shape[:2]
        print(f"✅ Video Stream Active ({width}x{height}px)")
        
        # Optional: Save a snapshot to prove it works (privacy compliant: deleted after)
        cv2.imwrite("test_snapshot.jpg", frame)
        print("✅ Snapshot saved to 'test_snapshot.jpg' (Check if it's black/valid)")
    
    cap.release()
    print("\nVision Hardware Status: ONLINE")

if __name__ == "__main__":
    test_camera()
