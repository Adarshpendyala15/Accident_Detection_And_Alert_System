import streamlit as st
import tensorflow as tf
import cv2
import numpy as np
import os
import tempfile
import time
from datetime import datetime
from utils.send_email import send_accident_alert

# Configure the page
st.set_page_config(
    page_title="AcciAlert",
    page_icon="🚨",
    layout="wide"
)

# Constants
IMG_HEIGHT = 250
IMG_WIDTH = 250
CLASS_NAMES = ['Accident', 'Non Accident']
THRESHOLD = 0.5

def create_model():
    """Create model architecture matching your notebook"""
    img_shape = (IMG_HEIGHT, IMG_WIDTH, 3)
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=img_shape,
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False

    model = tf.keras.Sequential([
        base_model,
        tf.keras.layers.Conv2D(32, 3, activation='relu'),
        tf.keras.layers.Conv2D(64, 3, activation='relu'),
        tf.keras.layers.Conv2D(128, 3, activation='relu'),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(2, activation='softmax')
    ])

    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    return model

@st.cache_resource
def load_model():
    try:
        model = create_model()
        weights_path = "accident_detection_model.keras"
        
        if not os.path.exists(weights_path):
            st.error(f"Model weights not found: {weights_path}")
            return None
            
        model.load_weights(weights_path)
        st.success("✅ Model loaded successfully")
        return model
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None

def process_video(video_file, model):
    if video_file is None:
        st.error("Please upload a video file")
        return

    tfile = tempfile.NamedTemporaryFile(delete=False, suffix=".mp4")
    tfile.write(video_file.read())
    video_path = tfile.name
    tfile.close()

    try:
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            st.error("Error opening video file")
            return

        frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))

        col1, col2 = st.columns([2, 1])
        
        with col1:
            stframe = st.empty()
        
        with col2:
            stats_placeholder = st.empty()
            verdict_placeholder = st.empty()
        
        start_time = time.time()
        accident_frames = 0
        total_frames = 0
        accident_timestamps = []
        snapshot_sent = False
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            total_frames += 1
            current_time = time.time() - start_time
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(rgb_frame, (IMG_WIDTH, IMG_HEIGHT))
            frame_array = np.expand_dims(frame_resized / 255.0, axis=0)
            prediction = model.predict(frame_array, verbose=0)
            is_accident = prediction[0][CLASS_NAMES.index('Accident')] > THRESHOLD
            
            if is_accident:
                accident_frames += 1
                accident_timestamps.append(timestamp)
                color = (0, 0, 255)
                status = "⚠️ ACCIDENT DETECTED!"
            else:
                color = (0, 255, 0)
                status = "✅ Normal Traffic"
            
            cv2.putText(frame, f"Time: {timestamp}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, status, (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            frame = cv2.rectangle(frame, (0, 0), (frame_width, frame_height),
                                color, 3)
            
            stframe.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            
            stats_text = f"""
            ### Real-time Analysis
            ⏱️ Time: {timestamp}
            📊 Frames Analyzed: {total_frames}
            🚨 Accident Frames: {accident_frames}
            📈 Accident Rate: {(accident_frames/total_frames)*100:.1f}%
            🔄 Current Status: {status}
            """
            stats_placeholder.markdown(stats_text)
            
            if accident_frames > 0:
                verdict_text = """
                ## Current Verdict
                🚨 **ACCIDENT DETECTED**
                """
            else:
                verdict_text = """
                ## Current Verdict
                ✅ **NORMAL TRAFFIC**
                """
            verdict_placeholder.markdown(verdict_text)
            
            if current_time >= 3 and is_accident and not snapshot_sent:
                snapshot_path = f"accidents/accident_{timestamp.replace(':', '-')}.jpg"
                os.makedirs("accidents", exist_ok=True)
                cv2.imwrite(snapshot_path, frame)
                send_accident_alert(snapshot_path)
                snapshot_sent = True
            
            time.sleep(1/fps)
        
        # Final verdict
        total_duration = time.time() - start_time
        st.markdown("---")
        st.markdown("# Final Analysis Report")
        
        if accident_frames > 0:
            st.error("""
            ## 🚨 FINAL VERDICT: ACCIDENT DETECTED
            One or more accident frames were detected in this video.
            """)
        else:
            st.success("""
            ## ✅ FINAL VERDICT: NORMAL TRAFFIC
            No accident frames detected in this video.
            """)
        
        st.markdown(f"""
        ### 📊 Detailed Statistics
        - **Total Duration**: {total_duration:.2f} seconds
        - **Total Frames**: {total_frames}
        - **Accident Frames**: {accident_frames}
        - **Accident Rate**: {(accident_frames/total_frames)*100:.1f}%
        
        ### ⏱️ Accident Timestamps
        {chr(10).join(['- ' + ts for ts in accident_timestamps]) if accident_timestamps else '- No accidents detected'}
        """)
        
    finally:
        if 'cap' in locals():
            cap.release()
        if os.path.exists(video_path):
            os.unlink(video_path)

def main():
    st.title("AcciAlert - Accident Detection System")
    
    model = load_model()
    if model is None:
        return
    
    uploaded_file = st.file_uploader("Upload CCTV Video", type=['mp4','avi','mov'])
    if uploaded_file is not None:
        if st.button("Analyze Video"):
            process_video(uploaded_file, model)

if __name__ == "__main__":
    main()