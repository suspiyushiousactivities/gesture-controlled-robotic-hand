
import cv2
import mediapipe as mp

# Load MediaPipe Hand Landmarker
model_path = "hand_landmarker.task"

options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path=model_path
    ),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1
)

# Hand skeleton connections
connections = mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS

# Open webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: Could not open webcam")
    exit()

print("Webcam started. Show your hand.")
print("Press Q to quit.")

timestamp = 0

with mp.tasks.vision.HandLandmarker.create_from_options(options) as landmarker:

    while True:
        success, frame = cap.read()

        if not success:
            print("Could not read camera frame")
            break

        # Mirror webcam image
        frame = cv2.flip(frame, 1)

        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Create MediaPipe image
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        # Detect hand landmarks
        timestamp += 33
        result = landmarker.detect_for_video(mp_image, timestamp)

        # Draw landmarks and connections
        if result.hand_landmarks:

            for hand_landmarks in result.hand_landmarks:

                for landmark in hand_landmarks:
                    x = int(landmark.x * frame.shape[1])
                    y = int(landmark.y * frame.shape[0])

                    cv2.circle(
                        frame,
                        (x, y),
                        5,
                        (0, 255, 0),
                        -1
                    )

                for connection in connections:
                    start = connection.start
                    end = connection.end

                    p1 = hand_landmarks[start]
                    p2 = hand_landmarks[end]

                    x1 = int(p1.x * frame.shape[1])
                    y1 = int(p1.y * frame.shape[0])
                    x2 = int(p2.x * frame.shape[1])
                    y2 = int(p2.y * frame.shape[0])

                    cv2.line(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (255, 0, 0),
                        2
                    )

        cv2.imshow("Gesture Controlled Robotic Hand - Tracking Test", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

cap.release()
cv2.destroyAllWindows()

print("Webcam tracking stopped.")
