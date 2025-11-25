"""
UDP File Transfer Protocol - Client (Sender)

This module implements a UDP-based file transfer client that sends files
to a receiver using a custom packet structure with headers and trailers.

Author: Abdelrahman Elattar
Course: Computer Networks
Institution: Zewail City of Science and Technology
"""

import socket
import struct
import os

# ============================================================================
# Configuration
# ============================================================================
MSS = 1024  # Maximum Segment Size (bytes per packet)
RECEIVER_IP = '127.0.0.1'  # Change to receiver's IP address
RECEIVER_PORT = 65534

# File to send - change this to your file path
FILENAME = 'assets/large_file.jpeg'


def create_packet(packet_id: int, file_id: int, data: bytes, is_last: bool = False) -> bytes:
    """
    Create a UDP packet with header, data, and trailer.
    
    Packet Structure:
    ┌──────────────┬──────────────────────────────┬──────────────────┐
    │    HEADER    │       APPLICATION DATA       │     TRAILER      │
    │   (4 bytes)  │      (up to 1024 bytes)      │    (4 bytes)     │
    └──────────────┴──────────────────────────────┴──────────────────┘
    
    Args:
        packet_id: Sequential packet number
        file_id: Hash of filename for identification
        data: File chunk data
        is_last: True if this is the last packet
    
    Returns:
        Complete packet as bytes
    """
    # Header: 2 bytes packet_id + 2 bytes file_id
    header = struct.pack("!HH", packet_id, file_id)
    
    # Trailer: 0xFFFF for last packet, 0x0000 otherwise
    if is_last:
        trailer = struct.pack("!I", 0xFFFF)
    else:
        trailer = struct.pack("!I", 0x0000)
    
    return header + data + trailer


def send_file(filename: str, receiver_ip: str, receiver_port: int) -> None:
    """
    Send a file over UDP using the custom protocol.
    
    Args:
        filename: Path to the file to send
        receiver_ip: IP address of the receiver
        receiver_port: Port number of the receiver
    """
    # Validate file exists
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found!")
        return
    
    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Generate file ID from filename hash
    file_id = hash(filename) & 0xFFFF
    
    print(f"Sending file: {filename}")
    print(f"File ID: {file_id}")
    print(f"Destination: {receiver_ip}:{receiver_port}")
    print("-" * 50)
    
    # Read file and send in chunks
    with open(filename, "rb") as f:
        packet_id = 0
        total_bytes = 0
        
        while True:
            data = f.read(MSS)
            
            if not data:
                break
            
            # Check if this is the last chunk
            is_last = len(data) < MSS
            
            # Create and send packet
            packet = create_packet(packet_id, file_id, data, is_last=is_last)
            sock.sendto(packet, (receiver_ip, receiver_port))
            
            total_bytes += len(data)
            print(f"Sent packet {packet_id}: {len(data)} bytes")
            
            packet_id += 1
            
            if is_last:
                break
    
    # Send final EOF packet if file size is exactly divisible by MSS
    if total_bytes > 0 and total_bytes % MSS == 0:
        packet = create_packet(packet_id, file_id, b"", is_last=True)
        sock.sendto(packet, (receiver_ip, receiver_port))
        print(f"Sent EOF packet {packet_id}")
    
    sock.close()
    
    print("-" * 50)
    print(f"Transfer complete!")
    print(f"Total packets sent: {packet_id}")
    print(f"Total bytes sent: {total_bytes}")


if __name__ == "__main__":
    send_file(FILENAME, RECEIVER_IP, RECEIVER_PORT)
