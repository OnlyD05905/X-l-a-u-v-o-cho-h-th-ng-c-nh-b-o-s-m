

# System Architecture (V2.0)

## 1. High-Level Overview
Hệ thống được thiết kế theo mô hình **Pipeline (Đường ống)** và **Decoupled (Tách biệt)**, đảm bảo khả năng mở rộng dễ dàng cho AI và Real-time sau này.

```mermaid
graph LR
    A1[Dataset LANL] --> B{Streamer Selector}
    A2[Live Network] --> B
    B -->|Offline| C1[LogStreamer]
    B -->|Real-time| C2[LivePacketStreamer]
    C1 & C2 --> D(Preprocessor/Normalizer)
    
    R[(rules.json)] -.-> E
    
    D --> E{Detection Engine}
    E -->|Stateful| F1[Signature Detector]
    
    M[(ai_model.pkl)] <--> F2
    E -->|AI/ML| F2[Anomaly Detector]
    
    F1 & F2 --> G[Alert Manager]
    G --> H[(SQLite Database)]
    H -.->|Background Watcher| W(Flask SocketIO)
    W ==>|WebSocket Real-time| I[Web Dashboard]
```
## 2. Chi tiết các Module

### A. Streamer Layer

**A.1 LogStreamer:** Xử lý file log tĩnh (Chunking, Merge Sort).(Future).

**A.2 LivePacketStreamer (``src/live_streamer.py``):**

1.  Sử dụng Tshark/PyShark để bắt gói tin trực tiếp từ Interface mạng.

2.  Bộ lọc BPF: Chỉ bắt các gói TCP/UDP quan trọng để tối ưu hiệu năng.


## B. Preprocessing Layer (src/preprocess.py)

**TCP Analysis:** rích xuất cờ TCP (Flags: SYN, ACK, FIN, PSH) để phục vụ phân tích hành vi.

## C. Detection Engine (Stateful Upgrade)



1. SignatureBasedDetector (V2 - Stateful):

 - Stateless Rules: Phát hiện dựa trên mẫu gói tin đơn lẻ (Null Scan, Xmas Scan, Malicious Payload).

- Stateful Memory: Sử dụng bộ nhớ tạm (In-memory tracking) để đếm tần suất gói tin theo thời gian thực (Rate Limiting).

- Ứng dụng: Phát hiện tấn công DoS/SYN Flood (Ví dụ: > 100 SYN packets/sec).

2. AnomalyDetector (AI):

- Sử dụng Isolation Forest để phát hiện bất thường phi tuyến tính.

## D. Alert & Storage (src/alert.py)
**Lưu trữ cảnh báo vào SQLite (alert.db) với độ trễ thấp.**


## E. Visualization (src/dashboard.py)
**Dashboard Flask tích hợp SocketIO:** Sử dụng một luồng ngầm (Background Watcher) liên tục giám sát SQLite. Khi có cảnh báo mới, hệ thống bắn sự kiện (emit) qua WebSocket lên Frontend, giúp giao diện chớp sáng và cập nhật cảnh báo ngay lập tức mà không cần F5.

## F. Deployment Architecture (Docker)

Hệ thống được thiết kế theo kiến trúc Microservices cơ bản thông qua **Docker Compose**:
* **Service 1 (`soc-engine`):** Chạy ngầm `main.py`, gắn trực tiếp vào card mạng ảo (network_mode: "host" hoặc map interface) để bắt luồng dữ liệu sống.
* **Service 2 (`soc-dashboard`):** Chạy `dashboard.py` sử dụng Flask-SocketIO, mở cổng 5000 ra môi trường máy chủ vật lý.
* **Shared Volumes:** Hai container giao tiếp với nhau qua Shared Volume (ánh xạ thư mục gốc), cho phép `soc-engine` ghi dữ liệu vào `alert.db` và `soc-dashboard` đọc dữ liệu đó theo thời gian thực để đẩy lên Web.