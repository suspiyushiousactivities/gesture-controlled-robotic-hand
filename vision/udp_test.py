import socket
import json
import time

UDP_IP = "172.29.39.45"
UDP_PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Start with every finger open
joint_commands = {
    "index_mcp": 0.0,
    "index_pip": 0.0,
    "middle_mcp": 0.0,
    "middle_pip": 0.0,
    "ring_mcp": 0.0,
    "ring_pip": 0.0,
    "pinky_mcp": 0.0,
    "pinky_pip": 0.0,
    "thumb_mcp": 0.0,
    "thumb_pip": 0.0
}

# Bend only the index finger
joint_commands["index_mcp"] = -0.8
joint_commands["index_pip"] = -0.8

payload = json.dumps(joint_commands).encode("utf-8")

sock.sendto(payload, (UDP_IP, UDP_PORT))

print("UDP test packet sent!")
print(joint_commands)

sock.close()
