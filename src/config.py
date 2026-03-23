import os
import shutil

# --- CẤU HÌNH ĐƯỜNG DẪN (PATHS) ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'raw')

AUTH_FILE = os.path.join(DATA_DIR, 'auth.txt.gz')
PROC_FILE = os.path.join(DATA_DIR, 'proc.txt.gz')
FLOWS_FILE = os.path.join(DATA_DIR, 'flows.txt.gz')
DNS_FILE = os.path.join(DATA_DIR, 'dns.txt.gz')
REDTEAM_FILE = os.path.join(DATA_DIR, 'redteam.txt.gz')

# --- CẤU HÌNH HỆ THỐNG (SETTINGS) ---
CHUNK_SIZE = 10000
THRESHOLD_PORT_SCAN = 10 
THRESHOLD_DATA_EXFIL = 10000000 

# --- CẤU HÌNH LIVE CAPTURE THÔNG MINH ---
DEFAULT_RUN_MODE = 'LIVE'

# 1. Tự động tìm Tshark: 
# shutil.which sẽ tự quét hệ thống xem tshark cài ở đâu (rất chuẩn trên Linux/Docker).
# Nếu không tìm thấy, nó sẽ dùng đường dẫn dự phòng (Fallback) là ổ D của bạn.
TSHARK_PATH = shutil.which("tshark") 
if not TSHARK_PATH:
    TSHARK_PATH = r"D:\Desktop\Computer_Network\App_hot\Wireshark\tshark.exe"

# 2. Lấy Card mạng từ Biến môi trường:
# Khi chạy Docker, ta sẽ nhồi biến 'LIVE_INTERFACE' = 'eth0' vào.
# Nếu chạy bình thường trên máy bạn (không có biến này), nó vẫn dùng số '5'.
LIVE_INTERFACE = os.environ.get('LIVE_INTERFACE', '5')