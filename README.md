# Local Ağ Tarayıcı 🏠🔍

Modern ve kullanıcı dostu bir local ağ tarama uygulaması. Thread desteği ile arka planda çalışan, sayfa yenilemelerinden etkilenmeyen ağ tarayıcı.

## 🚀 Özellikler

### 🖥️ **Akıllı Ağ Tarama**
- Local IP'yi otomatik tespit eder
- İki tarama modu: Tüm ağ veya özel aralık
- Gerçek zamanlı ping testi
- Thread desteği ile arka plan çalışması

### 🔄 **Sayfa Yenileme Dayanıklılığı**
- Tarama sayfayı yenileseniz bile devam eder
- Kaldığı yerden otomatik devam
- Tüm sonuçlar korunur
- Session yönetimi

### 📊 **Detaylı İlerleme Takibi**
- Yüzde tamamlanma oranı
- Geçen süre (gerçek zamanlı)
- Kalan süre tahmini
- Anlık durum güncellemeleri

### 🎨 **Modern Arayüz**
- Responsive tasarım
- Gradient backgrounds
- Animasyonlar ve geçişler
- Renk kodlu durum göstergeleri

## 📋 Gereksinimler

- Python 3.8+
- Flask
- Modern web tarayıcısı

## 🛠️ Kurulum

### Local Çalıştırma
```bash
# Gerekli paketleri yükleyin
pip install -r requirements.txt

# Uygulamayı çalıştırın
python app.py
```

### Docker ile Çalıştırma
```bash
# Image oluştur
docker build -t network-scanner .

# Host network mode ile çalıştır (IP tarama için ZORUNLU)
docker run --network host network-scanner

# Veya port mapping ile (sınırlı erişim, ping hataları olabilir)
docker run -p 5000:5000 network-scanner
```

**Önemli:** IP tarama özelliği için `--network host` parametresi zorunludur. Bu sayede container host machine'in network'üne erişebilir ve ping/socket işlemleri doğru çalışır.

## 🌐 Kullanım

1. **Tarayıcıda açın**: http://localhost:5000
2. **Local IP'yi görün**: Otomatik tespit edilir
3. **Tarama modunu seçin**:
   - **Tüm Ağı Tara**: 1-254 arası tüm IP'ler
   - **Özel Aralık**: İstediğiniz IP aralığı
4. **Başlatın**: "Local Ağ Tarama Başlat" butonuna tıklayın
5. **İzleyin**: Gerçek zamanlı ilerleme ve sonuçlar
6. **Durdurun**: İstenirse "Durdur" butonu ile

## 📊 Sonuç Kodları

- 🟢 **Cihaz Bulundu**: IP adresi aktif ve yanıt veriyor
- 🔴 **Cihaz Yok**: IP adresi kullanılmıyor
- ⚠️ **Hata**: Bağlantı veya ping hatası

## 🔧 Teknik Detaylar

### Backend (Flask)
- Thread-safe işlemler
- Session-based state management
- Cross-platform ping support
- CORS enabled

### Frontend (Vanilla JS)
- AJAX ile gerçek zamanlı güncellemeler
- Responsive UI components
- Form validation
- Error handling

### Güvenlik
- Local network only
- No external data transmission
- Session isolation

## 📝 API Endpoints

- `GET /` - Ana sayfa
- `GET /get_local_ip` - Local IP tespiti
- `POST /start_scan` - Tarama başlatma
- `GET /scan_status` - Tarama durumu
- `POST /stop_scan` - Tarama durdurma

## 🎯 Kullanım Örnekleri

### Hızlı Ağ Tarama
```
Başlangıç: 192.168.1.1
Bitiş: 192.168.1.50
```

### Tam Ağ Tarama
```
Tüm ağı tara (1-254)
```

### Özel Cihaz Tarama
```
Başlangıç: 192.168.1.100
Bitiş: 192.168.1.120
```

## 🐛 Sorun Giderme

### Uygulama Başlamıyor
- Python sürümünü kontrol edin (3.8+)
- requirements.txt paketlerini yükleyin

### IP'ler Görünmüyor
- Local network bağlantınızı kontrol edin
- Firewall ayarlarını kontrol edin

### Sayfa Yenileme Çalışmıyor
- Tarayıcı cache'ini temizleyin
- Session cookies'i kontrol edin

## 📄 Lisans

Bu proje açık kaynak kodludur ve kişisel kullanım için ücretsizdir.

## 🤝 Katkıda Bulunma

1. Fork edin
2. Feature branch oluşturun
3. Değişikliklerinizi commit edin
4. Push yapın
5. Pull Request oluşturun

---

## 🚀 Kubernetes & Chaos Mesh Kurulumu

### Gereksinimler
- Docker & Kubernetes (Minikube)
- Chaos Mesh operator kurulmuş
- kubectl CLI

### Kurulum Adımları

```bash
# 1. Namespace oluştur
kubectl apply -f namespace-setup.yaml

# 2. Deployment deploy et
kubectl apply -f k8s-deployment.yaml

# 3. Pod durumunu kontrol et
kubectl get pods -n chaos-demo

# 4. Port forward yap
kubectl port-forward -n chaos-demo svc/chaos-demo-service 5000:5000

# 5. Test et
curl http://localhost:5000/health
```

### Chaos Mesh Deneylerini Çalıştır

```bash
# Endpoint'leri test et
chmod +x test-endpoints.sh
./test-endpoints.sh

# Chaos deneylerini test et
chmod +x test-chaos.sh
./test-chaos.sh
```

### Manuel Chaos Test

```bash
# Network Delay
kubectl apply -f chaos-network-delay.yaml

# CPU Stress
kubectl apply -f chaos-cpu-stress.yaml

# HTTP Fault
kubectl apply -f chaos-http-fault.yaml

# Pod Kill
kubectl apply -f chaos-pod-kill.yaml

# Network Partition
kubectl apply -f chaos-network-partition.yaml

# Tüm deneyleri listele
kubectl get chaos -n chaos-demo

# Temizle
kubectl delete networkchaos,podchaos,stresschaos,httpchaos --all -n chaos-demo
```

---

## 📊 CSV Simülasyon Modu

Bu sürümde uygulama gerçek ağ taraması yapmaz, sadece `mock_devices.csv` dosyasındaki verileri kullanarak simülasyon yapar. Bu sayede:

- ⚡ Hızlı test ortamı
- 🔄 Tutarlı sonuçlar
- 🎯 Demo amaçlı kullanım
- 📈 %80 boş %20 dolu dağılım

Gerçek ağ taraması için önceki sürümleri kullanabilirsiniz.

---

**Geliştirici**: AI Assistant
**Sürüm**: 2.0
**Tarih**: 2024

---

## 🚀 Hızlı Başlangıç

### Otomatik Test Script'leri

#### Windows Batch (.bat):
```cmd
run_flask_and_chaos.bat
```

#### PowerShell (.ps1):
```powershell
.\run_flask_and_chaos.ps1
```

### Manuel Test Komutları

#### Flask Endpoint'leri:
```bash
# Local IP al
curl http://localhost:5000/get_local_ip

# IP kontrolü
curl -X POST -H "Content-Type: application/json" \
  -d '{"ip":"192.168.1.1"}' \
  http://localhost:5000/check_ip

# Scan durumu
curl http://localhost:5000/scan_status
```

#### Chaos Mesh:
```bash
# PodChaos uygula
kubectl apply -f podchaos-example.yaml

# Chaos kaynaklarını listele
kubectl get chaos -n chaos-demo

# Temizle
kubectl delete podchaos pod-kill-example -n chaos-demo
```
