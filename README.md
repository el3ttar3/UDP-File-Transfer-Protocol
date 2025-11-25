# UDP File Transfer Protocol

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Protocol-UDP-orange?style=for-the-badge" alt="UDP"/>
  <img src="https://img.shields.io/badge/Course-Computer_Networks-green?style=for-the-badge" alt="Course"/>
</p>

<p align="center">
  <strong>A reliable file transfer implementation over UDP with custom packet structure, acknowledgment mechanism, and data segmentation</strong>
</p>

---

## 📋 Overview

This project implements a **reliable file transfer protocol** over UDP (User Datagram Protocol). Since UDP is inherently unreliable (no guaranteed delivery, no ordering), this implementation adds a custom reliability layer on top of UDP to ensure successful file transmission.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              SENDER (Client)                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────┐    ┌──────────────┐    ┌─────────────┐    ┌─────────────────┐ │
│  │  File   │───▶│ Segmentation │───▶│   Packet    │───▶│   UDP Socket    │ │
│  │  Data   │    │  (1024 MSS)  │    │  Creation   │    │   sendto()      │ │
│  └─────────┘    └──────────────┘    └─────────────┘    └────────┬────────┘ │
└─────────────────────────────────────────────────────────────────┼──────────┘
                                                                  │
                                    ┌─────────────────────────────▼──────────┐
                                    │            NETWORK (UDP)                │
                                    │   ┌───────────────────────────────┐    │
                                    │   │  Packet: [Header][Data][Trailer]│   │
                                    │   └───────────────────────────────┘    │
                                    └─────────────────────────────────┬──────┘
                                                                      │
┌─────────────────────────────────────────────────────────────────────▼──────┐
│                              RECEIVER (Server)                              │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌─────────────┐    ┌──────────┐    ┌─────────────┐ │
│  │   UDP Socket    │───▶│   Packet    │───▶│  Order   │───▶│    File     │ │
│  │   recvfrom()    │    │   Parsing   │    │  Check   │    │   Writer    │ │
│  └─────────────────┘    └─────────────┘    └────┬─────┘    └─────────────┘ │
│                                                  │                          │
│                                            ┌─────▼─────┐                    │
│                                            │  Send ACK │                    │
│                                            └───────────┘                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📦 Packet Structure

Each packet consists of three parts:

```
┌────────────────────────────────────────────────────────────────┐
│                         PACKET FORMAT                           │
├──────────────┬──────────────────────────────┬──────────────────┤
│    HEADER    │       APPLICATION DATA       │     TRAILER      │
│   (4 bytes)  │      (up to 1024 bytes)      │    (4 bytes)     │
├──────────────┼──────────────────────────────┼──────────────────┤
│ Packet ID(2) │                              │   End Marker     │
│ File ID  (2) │         File Chunk           │  0x0000 / 0xFFFF │
└──────────────┴──────────────────────────────┴──────────────────┘
```

### Header Fields (4 bytes)
| Field | Size | Description |
|-------|------|-------------|
| Packet ID | 2 bytes | Sequential packet number (0, 1, 2, ...) |
| File ID | 2 bytes | Hash of filename for identification |

### Trailer Fields (4 bytes)
| Value | Meaning |
|-------|---------|
| `0x0000` | More packets to follow |
| `0xFFFF` | Last packet (EOF) |

---

## 🔄 Protocol Flow

```
    CLIENT                                           SERVER
      │                                                │
      │  ──────────── Packet 0 ────────────────────▶  │
      │                                                │ ✓ Store data
      │  ◀──────────── ACK 0 ─────────────────────    │
      │                                                │
      │  ──────────── Packet 1 ────────────────────▶  │
      │                                                │ ✓ Store data
      │  ◀──────────── ACK 1 ─────────────────────    │
      │                                                │
      │  ──────────── Packet 2 ────────────────────▶  │
      │                                                │ ✓ Store data
      │  ◀──────────── ACK 2 ─────────────────────    │
      │                                                │
      │               ...                              │
      │                                                │
      │  ──────── Packet N (EOF) ──────────────────▶  │
      │                                                │ ✓ File complete
      │  ◀──────────── ACK N ─────────────────────    │
      │                                                │
      ▼                                                ▼
   DONE                                             DONE
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- Two machines on the same network (or localhost for testing)

### Installation

```bash
# Clone the repository
git clone https://github.com/el3ttar3/UDP-File-Transfer-Protocol.git
cd UDP-File-Transfer-Protocol
```

### Configuration

Edit the IP addresses in both files:

**server.py:**
```python
receiver_ip = '192.168.1.6'    # Your server IP
receiver_port = 65534          # Port to listen on
```

**client.py:**
```python
filename = 'path/to/your/file.jpeg'  # File to send
receiver_ip = '192.168.1.6'          # Server IP
receiver_port = 65534                 # Server port
```

### Running

**Terminal 1 - Start the Server:**
```bash
python server.py
```

**Terminal 2 - Send a File:**
```bash
python client.py
```

---

## 📁 Project Structure

```
UDP-File-Transfer-Protocol/
├── client.py              # UDP sender implementation
├── server.py              # UDP receiver implementation
├── assets/
│   ├── small_file.jpeg    # Test file (~10 KB)
│   ├── medium_file.jpeg   # Test file (~100 KB)
│   └── large_file.jpeg    # Test file (~1 MB)
└── README.md
```

---

## 🧪 Test Files

The project includes test images of varying sizes to verify the protocol:

| File | Size | Purpose |
|------|------|---------|
| `small_file.jpeg` | ~10 KB | Quick transmission test |
| `medium_file.jpeg` | ~100 KB | Medium load test |
| `large_file.jpeg` | ~1 MB | Stress test with many packets |

---

## ⚙️ Technical Details

### Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `MSS` | 1024 bytes | Maximum Segment Size |
| `HEADER_SIZE` | 4 bytes | Packet ID + File ID |
| `TRAILER_SIZE` | 4 bytes | End-of-file marker |
| `MAX_PACKET` | 1032 bytes | MSS + Header + Trailer |

### Key Features

- ✅ **Segmentation**: Large files split into 1024-byte chunks
- ✅ **Sequencing**: Packet IDs for ordering
- ✅ **Acknowledgments**: Server confirms each packet
- ✅ **File Identification**: Hash-based file ID
- ✅ **EOF Detection**: Special trailer marks last packet

---

## 🔧 How It Works

### Client (Sender)

1. **Open file** and read in chunks of 1024 bytes
2. **Create packet** with header (packet_id, file_id) + data + trailer
3. **Send packet** via UDP socket
4. **Repeat** until entire file is sent
5. **Send EOF packet** with `0xFFFF` trailer

### Server (Receiver)

1. **Listen** on specified IP and port
2. **Receive packet** and parse header/data/trailer
3. **Check packet order** against expected ID
4. **Write data** to output file
5. **Send ACK** back to client
6. **Detect EOF** when data length < MSS

---

## 📊 Performance Considerations

| Factor | Impact | Solution |
|--------|--------|----------|
| Packet Loss | Data corruption | ACK mechanism |
| Out-of-order | File corruption | Sequence numbers |
| Network congestion | Slow transfer | Configurable MSS |

---

## 🎓 Learning Outcomes

This project demonstrates:

- **Socket Programming** in Python
- **UDP Protocol** characteristics
- **Reliable Data Transfer** over unreliable networks
- **Protocol Design** (headers, trailers, ACKs)
- **Binary Data Handling** with `struct` module

---

## 🏛️ Institution

<p align="center">
  <a href="https://www.zewailcity.edu.eg/">
    <strong>Zewail City of Science and Technology</strong>
  </a>
  <br/>
  <em>University of Science and Technology</em>
</p>

<p align="center">
  <a href="https://www.zewailcity.edu.eg/">
    <img src="https://img.shields.io/badge/Official_Website-zewailcity.edu.eg-blue?style=for-the-badge" alt="Zewail City"/>
  </a>
</p>

---

## 👤 Author

**Abdelrahman Elattar**  
Computer Science Program  
Computer Networks Course Project

---

## 📄 License

This project is for educational purposes as part of the Computer Networks course curriculum.

---

## 🔮 Future Enhancements

- [ ] Implement timeout and retransmission
- [ ] Add sliding window protocol
- [ ] Implement congestion control
- [ ] Add checksum verification
- [ ] Support multiple concurrent file transfers

