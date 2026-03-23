import os
import pickle
import numpy as np
from sklearn.ensemble import IsolationForest
from interfaces import BaseDetector

class AnomalyDetector(BaseDetector):
    # Hạ contamination xuống 0.001 (Chỉ bắt 0.1% dữ liệu quái dị nhất)
    # Giảm training_size xuống 10000 là đủ vì ta đã lọc dữ liệu rác
    def __init__(self, training_size=10000, contamination=0.001, model_path='ai_model.pkl'):
        self.training_size = training_size
        self.model_path = model_path
        self.training_data = []
        
        # Quay về 1D nhưng chất lượng hơn
        self.features = ['Byte_Count']

        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    self.model = pickle.load(f)
                self.is_trained = True
                print(f"[AI] Đã khôi phục mô hình từ {self.model_path} (Sẵn sàng dự đoán).")
            except Exception as e:
                print(f"[AI] Lỗi khi đọc model cũ: {e}")
                self._init_new_model(contamination)
        else:
            self._init_new_model(contamination)

    def _init_new_model(self, contamination):
        print(f"[AI] Khởi tạo mô hình mới - Chưa được train.")
        self.model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
        self.is_trained = False

    def _extract_features(self, log):
        if log.get('Log_Source') != 'flows':
            return None
        try:
            byte_count = int(log.get('Byte_Count', 0))
            
            # [BÍ QUYẾT MỚI] Bỏ qua các gói tin điều khiển bé xíu (ACK, SYN)
            # Chỉ cho AI học và xét duyệt các gói tin có mang dữ liệu (> 100 Bytes)
            if byte_count < 100:
                return None
                
            return [byte_count] 
        except:
            return None

    def detect(self, log):
        alerts = []
        features = self._extract_features(log)
        
        # Nếu là gói tin rác (None), bỏ qua luôn không làm gì cả
        if not features:
            return []

        # --- GIAI ĐOẠN HỌC ---
        if not self.is_trained:
            self.training_data.append(features)
            
            if len(self.training_data) >= self.training_size:
                print(f"\n[AI] Đang huấn luyện mô hình với {self.training_size} gói dữ liệu CHẤT LƯỢNG CAO...")
                self.model.fit(self.training_data)
                self.is_trained = True
                
                try:
                    with open(self.model_path, 'wb') as f:
                        pickle.dump(self.model, f)
                    print(f"[AI] Huấn luyện xong! Đã lưu não bộ vào {self.model_path}.")
                except Exception as e:
                    pass
                
                self.training_data = [] 
            return []

        # --- GIAI ĐOẠN DỰ ĐOÁN ---
        prediction = self.model.predict([features])
        if prediction[0] == -1:
            score = self.model.decision_function([features])[0]
            alerts.append({
                'title': 'Traffic Anomaly Detected (AI)',
                'severity': 'MEDIUM',
                'description': f"Bất thường dữ liệu! Dung lượng: {features[0]} Bytes. Score: {score:.4f}",
                'log_data': log
            })
            
        return alerts