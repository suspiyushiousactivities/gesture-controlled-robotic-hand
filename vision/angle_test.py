import cv2
import mediapipe as mp
import math
from collections import deque
import statistics
import socket
import json

# ---------------- UDP SETTINGS ----------------

UDP_IP = "172.29.39.45"
UDP_PORT = 5005

udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)


# ---------------- CAMERA SETTINGS ----------------

CAMERA_INDEX = 0

cap = cv2.VideoCapture(CAMERA_INDEX)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

if not cap.isOpened():
    print("ERROR: Could not open webcam")
    udp_socket.close()
    exit()


# ---------------- MEDIAPIPE SETTINGS ----------------

model_path = "hand_landmarker.task"

options = mp.tasks.vision.HandLandmarkerOptions(
    base_options=mp.tasks.BaseOptions(
        model_asset_path=model_path
    ),
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=1
)

connections = mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS


# ---------------- FINGER LANDMARKS ----------------

finger_points = {
    "INDEX":  ((0, 5, 6),   (5, 6, 7)),
    "MIDDLE": ((0, 9, 10),  (9, 10, 11)),
    "RING":   ((0, 13, 14), (13, 14, 15)),
    "PINKY":  ((0, 17, 18), (17, 18, 19)),
    "THUMB":  ((1, 2, 3),   (2, 3, 4))
}


# ---------------- 3D ANGLE CALCULATION ----------------

def calculate_bend_3d(a, b, c):

    # Vectors from the middle joint (b) to the other two points
    ba = (
        a.x - b.x,
        a.y - b.y,
        a.z - b.z
    )

    bc = (
        c.x - b.x,
        c.y - b.y,
        c.z - b.z
    )

    # Dot product
    dot = sum(ba[i] * bc[i] for i in range(3))

    # Magnitudes of both vectors
    mag_ba = math.sqrt(sum(v * v for v in ba))
    mag_bc = math.sqrt(sum(v * v for v in bc))

    if mag_ba < 1e-8 or mag_bc < 1e-8:
        return 0.0

    # Cosine of the included angle
    cosine = dot / (mag_ba * mag_bc)

    # Prevent floating-point errors
    cosine = max(-1.0, min(1.0, cosine))

    included_angle = math.degrees(math.acos(cosine))

    # Straight finger = approximately 0 degrees bend
    bend_angle = 180.0 - included_angle

    return bend_angle


# ---------------- ANGLE SMOOTHING ----------------

angle_history = {}
smoothed_angles = {}
command_history = {}


def smooth_angle(name, new_angle, alpha=0.25):

    if name not in angle_history:
        angle_history[name] = deque(maxlen=5)

    angle_history[name].append(new_angle)

    filtered_angle = statistics.median(angle_history[name])

    if name not in smoothed_angles:
        smoothed_angles[name] = filtered_angle

    else:
        previous = smoothed_angles[name]

        if abs(filtered_angle - previous) < 1.0:
            return previous

        smoothed_angles[name] = (
            alpha * filtered_angle
            + (1 - alpha) * previous
        )

    return smoothed_angles[name]


# ---------------- ADAPTIVE COMMAND SMOOTHING ----------------

def smooth_command(name, new_command):

    if name not in command_history:
        command_history[name] = new_command

    else:
        previous = command_history[name]

        # Measure how much the new command changed
        difference = abs(new_command - previous)

        # Small changes = more smoothing
        # Large changes = faster response
        alpha = 0.18 + min(difference * 2.0, 0.67)

        command_history[name] = (
            alpha * new_command
            + (1 - alpha) * previous
        )

    return command_history[name]


# ---------------- FINGER CALIBRATION ----------------

open_calibration = {}
closed_calibration = {}
current_angles = {}

calibration_history = {}


def record_calibration_sample(name, angle):

    if name not in calibration_history:
        calibration_history[name] = deque(maxlen=30)

    calibration_history[name].append(angle)


def get_calibration_snapshot():

    snapshot = {}

    for name, samples in calibration_history.items():

        if len(samples) >= 10:
            snapshot[name] = statistics.median(samples)

    return snapshot


# ---------------- JOINT COMMAND GENERATION ----------------

def get_joint_command(name):

    if name not in open_calibration or name not in closed_calibration:
        return None

    open_angle = open_calibration[name]
    closed_angle = closed_calibration[name]

    difference = closed_angle - open_angle

    # Reject unreliable calibration
    if abs(difference) < 5:
        return None

    movement = current_angles[name] - open_angle

    # Ignore small movements caused by tracking noise
    if abs(movement) < 5:
        position = 0.0
    else:
        position = movement / difference

    # Limit position between 0 and 1
    position = max(0.0, min(1.0, position))

    # Map finger bend to robot joint range
    return -1.5 * position


# ---------------- TRACKING LOOP ----------------

timestamp = 0

print("Angle tracking started.")
print("Press O = Open calibration")
print("Press C = Closed calibration")
print("Press P = Print robot joint commands")
print("Press Q = Quit")


with mp.tasks.vision.HandLandmarker.create_from_options(options) as landmarker:

    while True:

        success, frame = cap.read()

        if not success:
            print("Could not read camera frame")
            break

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        timestamp += 33

        result = landmarker.detect_for_video(mp_image, timestamp)

        if result.hand_landmarks:

            hand = result.hand_landmarks[0]

            # Draw landmarks
            for landmark in hand:

                x = int(landmark.x * frame.shape[1])
                y = int(landmark.y * frame.shape[0])

                cv2.circle(
                    frame,
                    (x, y),
                    5,
                    (0, 255, 0),
                    -1
                )

            # Draw skeleton
            for connection in connections:

                p1 = hand[connection.start]
                p2 = hand[connection.end]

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

            # Calculate all five fingers
            y_position = 35

            for finger, points in finger_points.items():

                mcp_indices, pip_indices = points

                # MCP / thumb MCP angle
                mcp_angle = calculate_bend_3d(
                    hand[mcp_indices[0]],
                    hand[mcp_indices[1]],
                    hand[mcp_indices[2]]
                )

                # PIP / thumb IP angle
                pip_angle = calculate_bend_3d(
                    hand[pip_indices[0]],
                    hand[pip_indices[1]],
                    hand[pip_indices[2]]
                )

                # Smooth both measurements
                mcp_angle = smooth_angle(
                    f"{finger}_mcp",
                    mcp_angle
                )

                pip_angle = smooth_angle(
                    f"{finger}_pip",
                    pip_angle
                )

                # Store current measurements
                current_angles[f"{finger}_mcp"] = mcp_angle
                current_angles[f"{finger}_pip"] = pip_angle

                # Store calibration samples
                record_calibration_sample(
                    f"{finger}_mcp",
                    mcp_angle
                )

                record_calibration_sample(
                    f"{finger}_pip",
                    pip_angle
                )

                # Display measurements
                text = (
                    f"{finger}: "
                    f"MCP {mcp_angle:.1f} deg | "
                    f"PIP {pip_angle:.1f} deg"
                )

                cv2.putText(
                    frame,
                    text,
                    (20, y_position),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.65,
                    (0, 255, 255),
                    2
                )

                y_position += 30

            # ---------------- UDP COMMAND GENERATION ----------------

            joint_commands = {}

            for name in current_angles:

                command = get_joint_command(name)

                if command is not None:
                    command = smooth_command(name, command)

                joint_commands[name.lower()] = command

            # Send only when all 10 joints are calibrated
            if len(joint_commands) == 10 and all(
                value is not None for value in joint_commands.values()
            ):

                payload = json.dumps(joint_commands).encode("utf-8")

                udp_socket.sendto(
                    payload,
                    (UDP_IP, UDP_PORT)
                )

        else:

            # Clear tracking and smoothing histories
            smoothed_angles.clear()
            angle_history.clear()
            current_angles.clear()
            calibration_history.clear()
            command_history.clear()

            cv2.putText(
                frame,
                "No hand detected",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

        cv2.imshow(
            "Robotic Hand - Finger Angle Tracking",
            frame
        )

        key = cv2.waitKey(1) & 0xFF

        # ---------------- KEYBOARD CONTROLS ----------------

        if key == ord("o"):

            snapshot = get_calibration_snapshot()

            if len(snapshot) == 10:

                open_calibration = snapshot.copy()

                print("\nOPEN POSITION CALIBRATED:")
                print(open_calibration)

            else:

                print(
                    "Not enough samples. "
                    "Keep your hand visible and steady."
                )

        elif key == ord("c"):

            snapshot = get_calibration_snapshot()

            if len(snapshot) == 10:

                closed_calibration = snapshot.copy()

                command_history.clear()

                print("\nCLOSED POSITION CALIBRATED:")
                print(closed_calibration)

            else:

                print(
                    "Not enough samples. "
                    "Keep your hand visible and steady."
                )

        elif key == ord("p"):

            print("\n--- ROBOT JOINT COMMANDS ---")

            for name in current_angles:

                command = get_joint_command(name)

                if command is not None:
                    print(f"{name}: {command:.3f} rad")

        elif key == ord("q"):

            break


# ---------------- CLEANUP ----------------

udp_socket.close()
cap.release()
cv2.destroyAllWindows()

print("Angle tracking stopped.")
