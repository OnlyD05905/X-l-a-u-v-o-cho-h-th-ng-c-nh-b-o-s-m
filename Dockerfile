# 1. Sử dụng hệ điều hành Linux siêu nhẹ có sẵn Python 3.9
FROM python:3.9-slim

# 2. Tắt các thông báo hỏi đáp tương tác khi cài đặt phần mềm trên Linux
ENV DEBIAN_FRONTEND=noninteractive

# 3. Cài đặt công cụ Tshark (cốt lõi để bắt gói tin mạng)
RUN apt-get update && \
    apt-get install -y tshark && \
    apt-get clean

# 4. Tạo thư mục làm việc tên là /app bên trong máy ảo
WORKDIR /app

# 5. Copy file danh sách thư viện (requirements) vào trước và cài đặt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy toàn bộ mã nguồn dự án của bạn từ máy thật vào máy ảo
COPY . .