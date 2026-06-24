import tensorflow as tf

def create_and_save_model():
    # Create model architecture
    img_shape = (250, 250, 3)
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
        tf.keras.layers.Dense(2, activation='softmax')  # 2 classes: Accident, Non Accident
    ])

    model.compile(
        optimizer='adam',
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Save the model architecture and weights
    model.save('accident_detection_model.keras')
    print("Model saved successfully!")

if __name__ == "__main__":
    create_and_save_model()