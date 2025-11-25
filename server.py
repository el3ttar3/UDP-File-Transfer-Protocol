"""
UDP File Transfer Protocol - Server (Receiver)

This module implements a UDP-based file transfer server that receives files
from a sender using a custom packet structure with headers and trailers.

Author: Abdelrahman Elattar
Course: Computer Networks
Institution: Zewail City of Science and Technology
"""

import socket
import struct

# ============================================================================
# Configuration
# ============================================================================
MSS = 1024  # Maximum Segment Size (bytes per packet)
RECEIVER_IP = '127.0.0.1'  # Change to your server's IP address
RECEIVER_PORT = 65534
OUTPUT_FILE = 'received_file'


def parse_packet(data: bytes) -> tuple:
    """
    Parse a received UDP packet into its components.
    
    Packet Structure:
    ┌──────────────┬──────────────────────────────┬──────────────────┐
    │    HEADER    │       APPLICATION DATA       │     TRAILER      │
    │   (4 bytes)  │      (up to 1024 bytes)      │    (4 bytes)     │
    └──────────────┴──────────────────────────────┴──────────────────┘
    
    Args:
        data: Raw packet bytes
    
    Returns:
        Tuple of (packet_id, file_id, application_data)
    """
    # Extract header (first 4 bytes)
    header = data[:4]
    packet_id, file_id = struct.unpack("!HH", header)
    
    # Extract application data (everything except header and trailer)
    application_data = data[4:-4]
    
    return packet_id, file_id, application_data


def send_ack(sock: socket.socket, packet_id: int, addr: tuple) -> None:
    """
    Send an acknowledgment packet to the sender.
    
    ACK Packet Structure:
    ┌──────────────────────────────┐
    │    ACK_TYPE (2) | PACKET_ID (2)    │
    └──────────────────────────────┘
    
    Args:
        sock: UDP socket
        packet_id: ID of the packet being acknowledged
        addr: Address tuple (ip, port) of the sender
    """
    ack_packet = struct.pack("!HH", 0, packet_id)
    sock.sendto(ack_packet, addr)


def receive_file() -> None:
    """
    Start the UDP server and receive a file.
    
    The server listens for incoming packets, verifies packet ordering,
    writes data to a file, and sends acknowledgments.
    """
    # Create UDP socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((RECEIVER_IP, RECEIVER_PORT))
    
    print("=" * 60)
    print("UDP File Transfer Server")
    print("=" * 60)
    print(f"Listening on {RECEIVER_IP}:{RECEIVER_PORT}")
    print("Waiting for incoming file transfer...")
    print("-" * 60)
    
    expected_packet_id = 0
    total_bytes = 0
    
    # Create output file
    with open(OUTPUT_FILE, "wb") as f:
        while True:
            # Receive packet (MSS + header + trailer)
            data, addr = sock.recvfrom(MSS + 8)
            
            # Parse the packet
            packet_id, file_id, application_data = parse_packet(data)
            
            # Check if packet is in order
            if packet_id == expected_packet_id:
                # Write data to file
                f.write(application_data)
                total_bytes += len(application_data)
                
                # Send acknowledgment
                send_ack(sock, packet_id, addr)
                
                print(f"Received packet {packet_id}: {len(application_data)} bytes | ACK sent")
                
                expected_packet_id += 1
            else:
                print(f"Out of order packet! Expected: {expected_packet_id}, Got: {packet_id}")
            
            # Check for end of file transmission
            if len(application_data) < MSS:
                break
    
    sock.close()
    
    print("-" * 60)
    print("Transfer complete!")
    print(f"Total packets received: {expected_packet_id}")
    print(f"Total bytes received: {total_bytes}")
    print(f"File saved as: {OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    receive_file()
