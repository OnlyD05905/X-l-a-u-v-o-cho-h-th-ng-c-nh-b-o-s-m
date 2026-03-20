import time
import json
import os
from ai_engine import AnomalyDetector 
from interfaces import BaseDetector

# --- 2. Signature Detector (Bộ phát hiện theo luật - Nâng cấp V3 - TCP Analysis) ---
class SignatureBasedDetector(BaseDetector):
    def __init__(self, rule_path='rules.json'):
        # 1. Đường dẫn tới file luật
        self.rule_path = rule_path
        
        # 2. Gọi hàm load luật
        self.rules = self._load_rules()

        # [MỚI] Bộ nhớ tạm để đếm gói tin (Stateful Memory)
        self.syn_tracker = {}
    def _load_rules(self):
        """Hàm đọc file JSON và chuẩn hóa kiểu dữ liệu"""
        default_rules = {
            'suspicious_auth': {'ANONYMOUS LOGON', 'guest', 'administrator'},
            'red_team_tools': {'mimikatz', 'nmap'},
            'critical_ports': {22: 'SSH', 3389: 'RDP'},
            'exfiltration_threshold': 10485760,
            'scan_signatures': {0: 'Null Scan', 41: 'Xmas Scan'},
            'syn_flood_threshold': 100
        }

        # Nếu file không tồn tại, dùng mặc định
        if not os.path.exists(self.rule_path):
            print(f"[WARNING] Không tìm thấy {self.rule_path}. Sử dụng luật mặc định.")
            return default_rules

        try:
            with open(self.rule_path, 'r') as f:
                raw_rules = json.load(f)

            # --- CHUẨN HÓA DỮ LIỆU (Type Casting) ---
            processed_rules = {}
            
            # Chuyển List thành Set để tăng tốc độ tìm kiếm (O(1) thay vì O(n))
            processed_rules['suspicious_auth'] = set(raw_rules.get('suspicious_auth', []))
            processed_rules['red_team_tools'] = set(raw_rules.get('red_team_tools', []))
            
            processed_rules['exfiltration_threshold'] = raw_rules.get('exfiltration_threshold', 10485760)
            processed_rules['syn_flood_threshold'] = raw_rules.get('syn_flood_threshold', 100)

            # Chuyển Key của chuỗi thành số nguyên (int) để so khớp với code bên dưới
            processed_rules['critical_ports'] = {
                int(k): v for k, v in raw_rules.get('critical_ports', {}).items()
            }
            processed_rules['scan_signatures'] = {
                int(k): v for k, v in raw_rules.get('scan_signatures', {}).items()
            }

            print(f"[INFO] Đã load cấu hình luật thành công từ {self.rule_path}")
            return processed_rules

        except Exception as e:
            print(f"[ERROR] Lỗi đọc file JSON: {e}. Chuyển về luật mặc định.")
            return default_rules

    def detect(self, log):
        source = log.get('Log_Source')
        if source == 'auth': return self._check_auth(log)
        elif source == 'proc': return self._check_process(log)
        elif source == 'flows': return self._check_network(log)
        return []

    # --- CÁC HÀM LOGIC CHI TIẾT ---

    def _check_auth(self, log):
        alerts = []
        src_user = log.get('Source_User', '')
        if src_user in self.rules['suspicious_auth']:
            alerts.append({'title': 'Suspicious Auth', 'severity': 'HIGH', 'description': f"Blacklist: {src_user}", 'log_data': log})
        return alerts

    def _check_process(self, log):
        alerts = []
        proc_name = str(log.get('Process_Name', '')).lower()
        for tool in self.rules['red_team_tools']:
            if tool in proc_name:
                alerts.append({'title': 'Malicious Tool', 'severity': 'CRITICAL', 'description': f"Tool: {proc_name}", 'log_data': log})
        return alerts

    def _check_network(self, log):
        alerts = []
        try:
            dst_port = int(log.get('Dest_Port', 0))
            byte_count = int(log.get('Byte_Count', 0))
            tcp_flags_hex = log.get('TCP_Flags')
        except ValueError:
            return []

        # 1. Port Security
        if dst_port in self.rules['critical_ports']:
            alerts.append({'title': 'Sensitive Service Access', 'severity': 'MEDIUM', 'description': f"Port {dst_port} accessed", 'log_data': log})

        # 2. Volume Security
        if byte_count > self.rules['exfiltration_threshold']:
            alerts.append({'title': 'Data Exfiltration', 'severity': 'HIGH', 'description': f"Large file sent", 'log_data': log})

        # 3. TCP Flag Analysis
        if tcp_flags_hex:
            try:
                flags_int = int(tcp_flags_hex, 16)
                
                # [A] Phát hiện Scan (Null/Xmas)
                if flags_int in self.rules['scan_signatures']:
                    scan_type = self.rules['scan_signatures'][flags_int]
                    alerts.append({
                        'title': 'Network Scan Activity',
                        'severity': 'HIGH',
                        'description': f"DETECTED: {scan_type}",
                        'log_data': log
                    })

                # [B - MỚI] Phát hiện SYN Flood (DoS)
                # 0x002 là cờ SYN
                if flags_int == 0x002: 
                    flood_alert = self._check_syn_flood(log)
                    if flood_alert:
                        alerts.append(flood_alert)

            except ValueError:
                pass
        return alerts

    # [MỚI - NGÀY 5] Hàm logic đếm gói tin
    def _check_syn_flood(self, log):
        src_ip = log.get('Source_IP')
        current_time = time.time()
        
        # Nếu IP này chưa từng gặp, tạo hồ sơ mới
        if src_ip not in self.syn_tracker:
            self.syn_tracker[src_ip] = {'count': 1, 'start_time': current_time}
            return None
        
        # Lấy hồ sơ cũ ra
        tracker = self.syn_tracker[src_ip]
        
        # Nếu đã qua 1 giây -> Reset đếm lại từ đầu (Sang trang mới)
        if current_time - tracker['start_time'] > 1.0:
            tracker['count'] = 1
            tracker['start_time'] = current_time
        else:
            # Nếu vẫn trong 1 giây -> Tăng biến đếm
            tracker['count'] += 1
            
            # Kiểm tra ngưỡng (Threshold)
            if tracker['count'] == self.rules['syn_flood_threshold']:
                return {
                    'title': 'DoS Attack Detected (SYN Flood)',
                    'severity': 'CRITICAL', # Mức Nguy Hiểm Nhất
                    'description': f"High volume of SYN packets from {src_ip} (> {self.rules['syn_flood_threshold']}/sec)",
                    'log_data': log
                }
        
        return None

# --- 3. Main Engine Wrapper ---
class DetectionEngine:
    def __init__(self):
        self.detectors = [
            SignatureBasedDetector(),
            AnomalyDetector()
        ]

    def analyze(self, log):
        all_alerts = []
        for detector in self.detectors:
            try:
                alerts = detector.detect(log)
                if alerts:
                    all_alerts.extend(alerts)
            except Exception as e:
                pass 
        return all_alerts