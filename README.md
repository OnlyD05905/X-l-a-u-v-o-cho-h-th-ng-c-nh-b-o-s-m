# Real-time Multi-Input S.O.C System

> Hệ thống giám sát an ninh mạng thời gian thực xử lý đa nguồn dữ liệu (Log, Network Flow, Process).

## Giới thiệu
Dự án mô phỏng một trung tâm S.O.C (Security Operations Center) thu nhỏ. Hệ thống có khả năng tiếp nhận luồng dữ liệu khổng lồ (Big Data) từ dataset LANL Cyber-Security, đồng bộ hóa thời gian thực và phát hiện các cuộc tấn công mạng.

## Tính năng chính
* **Multi-Input Handling:** Xử lý đồng bộ 4 nguồn dữ liệu: Auth, Process, DNS, Flows.
* **High Performance:** Core xử lý ~80.000 sự kiện/giây trên máy cá nhân nhờ kỹ thuật Chunking.
* **Detection Engine:** Hệ thống phát hiện tấn công dạng Plugin (Signature & Anomaly).
* **Alert Storage:** Lưu trữ lịch sử cảnh báo vĩnh viễn với SQLite (`alerts.db`).
* **Live Dashboard:** Giao diện Web (Dark Mode) hiển thị cảnh báo **Real-time 100% bằng WebSocket**, không cần tải lại trang.
* **Smart AI & Config:** Tích hợp AI có khả năng lưu trữ mô hình (Persistence) và bộ luật linh hoạt định nghĩa ngoài (`rules.json`).
* **1-Click Deployment:** Toàn bộ hệ thống được đóng gói hoàn chỉnh bằng **Docker & Docker Compose**, loại bỏ hoàn toàn rắc rối về môi trường hay cài đặt phụ thuộc.

## 📂 Tài liệu dự án (Documentation)
Để tránh thông tin quá tải, chi tiết kỹ thuật được chia nhỏ tại thư mục `docs/`:

1.  [ **Architecture:**](./docs/architecture.md) Sơ đồ luồng dữ liệu và thiết kế hệ thống.
2.  [ **Dataset Schema:**](./docs/dataset_schema.md) Chi tiết về bộ dữ liệu LANL (Metadata, ý nghĩa các cột).
3.  [ **Project Plan:**](./docs/plan.md) Lộ trình phát triển 30 Tasks và tiến độ hiện tại.
4.  [ **Changelog:**](./CHANGELOG.md) Nhật ký thay đổi và cập nhật phiên bản.

## Cài đặt & Sử dụng (Quick Start)

### 1. Yêu cầu
* Python 3.8+

### 2. Cài đặt
```bash
# Clone dự án
git clone [https://github.com/OnlyD05905/Multi-Input_handle.git](https://github.com/OnlyD05905/Multi-Input_handle.git)
cd Multi-Input_handle

# Tạo môi trường ảo (Khuyến nghị)
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Cài đặt thư viện
pip install -r requirements.txt
```
### 3. Chạy hệ thống
```bash
python src/main.py
```

### Cách chạy dự án siêu tốc (Khuyên dùng)
Yêu cầu hệ thống đã cài đặt sẵn [Docker Desktop](https://www.docker.com/products/docker-desktop/).
Mở Terminal tại thư mục gốc và chạy lệnh duy nhất:
```bash
docker compose up --build

## Cấu trúc thư mục
```text

MULTI-INPUT_HANDLE/
├── docker-compose.yml      # [MỚI] File điều phối khởi chạy hệ thống
├── Dockerfile              # [MỚI] Bản thiết kế môi trường Linux & Python
├── .dockerignore           # [MỚI] Bộ lọc tối ưu hóa dung lượng Build
├── alert.db                # Database lưu trữ cảnh báo (SQLite)
├── rules.json              # [MỚI] File cấu hình luật linh hoạt
├── ai_model.pkl            # [MỚI] Trí nhớ của AI (Isolation Forest)
├── data/raw/               # Nơi chứa dataset (.gz)
├── docs/                   # Tài liệu kỹ thuật
├── src/                    # Source code chính
│   ├── templates/          # Giao diện HTML cho Dashboard
│   │   └── dashboard.html
│   ├── alert.py            # Quản lý Database
│   ├── config.py           # Cấu hình hệ thống
│   ├── dashboard.py        # Web Server (Flask)
│   ├── detection.py        # Engine phát hiện tấn công
│   ├── main.py             # File khởi chạy luồng chính
│   ├── preprocess.py       # Module làm sạch dữ liệu
│   ├── streamer.py         # Engine đọc dữ liệu đa luồng
│   └── utils.py            # Tiện ích chung
├── notebooks/              # Code thử nghiệm (Jupyter)
├── requirements.txt        # Danh sách thư viện
└── README.md               # Hướng dẫn sử dụng
```
