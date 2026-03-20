import os
import pickle # Thư viện dùng để đóng gói object Python ra file
import numpy as np
from sklearn.ensemble import IsolationForest
from interfaces import BaseDetector

class AnomalyDetector(BaseDetector):
    def __init__(self, training_size=1000, contamination=0.1, model_path='ai_model.pkl'):
        self.training_size = training_size
        self.model_path = model_path
        self.training_data = []
        
        self.features = ['Byte_Count']

        # --- LOGIC KHÔI PHỤC TRÍ NHỚ ---
        if os.path.exists(self.model_path):
            # Nếu đã có file model từ lần chạy trước -> Load lên não
            try:
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                self.is_trained = True
                print(f"[AI] Đã khôi phục mô hình từ {self.model_path} (Sẵn sàng dự đoán).")
            except Exception as e:
                print(f"[AI] Lỗi khi đọc model cũ: {e}. Sẽ tạo model mới.")
                self._init_new_model(contamination)
        else:
            # Nếu là lần chạy đầu tiên -> Tạo model mới hoàn toàn
            self._init_new_model(contamination)

    def _init_new_model(self, contamination):
        """Hàm phụ trợ để tạo model IsolationForest mới"""
        print("[AI] Khởi tạo mô hình mới (Chưa được train).")
        self.model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
        self.is_trained = False

    def _extract_features(self, log):
        if log.get('Log_Source') != 'flows':
            return None
        try:
            byte_count = int(log.get('Byte_Count', 0))
            return [byte_count] 
        except:
            return None

    def detect(self, log):
        alerts = []
        features = self._extract_features(log)
        if not features:
            return []

        # --- GIAI ĐOẠN HỌC (TRAINING PHASE) ---
        if not self.is_trained:
            self.training_data.append(features)
            
            # Đủ dữ liệu thì tiến hành Train
            if len(self.training_data) >= self.training_size:
                print(f"\n[AI] Đang huấn luyện Isolation Forest với {self.training_size} mẫu...")
                self.model.fit(self.training_data)
                self.is_trained = True
                
                # [MỚI] LƯU MODEL XUỐNG Ổ CỨNG SAU KHI HỌC XONG
                try:
                    with open(self.model_path, 'wb') as f:
                        pickle.dump(self.model, f)
                    print(f"[AI] Huấn luyện xong! Đã lưu não bộ vào {self.model_path}.")
                except Exception as e:
                    print(f"[AI] Lỗi khi lưu model: {e}")
                
                self.training_data = [] # Xóa RAM
            return []

        # --- GIAI ĐOẠN DỰ ĐOÁN (PREDICTION PHASE) ---
        prediction = self.model.predict([features])
        if prediction[0] == -1:
            score = self.model.decision_function([features])[0]
            alerts.append({
                'title': 'Traffic Anomaly Detected (AI)',
                'severity': 'MEDIUM',
                'description': f"Unusual data volume detected by AI. Anomaly Score: {score:.4f}",
                'log_data': log
            })
            
        return alerts