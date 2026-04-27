# Python altyapısını kullan
FROM python:3.9-slim

# Çalışma klasörünü ayarla
WORKDIR /app

# Gereksinimleri yükle
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Tüm kodları kopyala
COPY . .

# Uygulamayı başlat (app.py dosyasını çalıştırır)
CMD ["python", "app.py"]