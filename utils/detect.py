from ultralytics import YOLO
import cv2
import numpy as np

# Load your trained YOLO/CNN model
MODEL_PATH = "accident_model.pt"  # Replace with your model path
model = YOLO(MODEL_PATH)

def detect_accident_image(image):
    """
    Detect accident in a single image
    """
    results = model.predict(np.array(image))
    annotated = results[0].plot()  # Annotated image
    accident_detected = len(results[0].boxes) > 0
    return accident_detected, annotated

def detect_accident_video(video_path):
    """
    Detect accident in video
    Returns first frame with accident detected
    """
    cap = cv2.VideoCapture(video_path)
    accident_found = False
    frame_to_save = None

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        results = model.predict(frame, verbose=False)
        if len(results[0].boxes) > 0:
            accident_found = True
            frame_to_save = results[0].plot()
            break

    cap.release()
    return accident_found, frame_to_save
