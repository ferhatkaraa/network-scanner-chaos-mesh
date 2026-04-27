from flask import Flask, render_template, request, jsonify, session
import socket
import time
import threading
import json
import csv
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'local_network_scanner_secret_key'

# CSV verilerini yükle
mock_devices = {}
try:
    if os.path.exists('mock_devices.csv'):
        with open('mock_devices.csv', 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                mock_devices[row['ip']] = int(row['disopened'])
        print(f"Mock devices loaded: {len(mock_devices)} entries")
    else:
        print("mock_devices.csv not found, using fallback")
except Exception as e:
    print(f"Error loading mock_devices.csv: {e}")
    mock_devices = {}

# Global değişkenler için thread-safe storage
scan_results = {}
active_scans = {}
paused_scans = set()  # Duraklatılmış taramalar

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/get_local_ip")
def get_local_ip():
    try:
        # Docker ortamında çalışıp çalışmadığımızı kontrol et
        import os
        if os.path.exists('/.dockerenv'):
            # Docker container içindeyiz
            # Host IP'yi almak için farklı yöntem dene
            try:
                # Docker host IP'sini almak için
                import subprocess
                result = subprocess.run(['hostname', '-I'], capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    # İlk IP'yi al
                    ips = result.stdout.strip().split()
                    if ips:
                        # Docker network IP'si olabilir, host IP'yi tahmin et
                        ip_parts = ips[0].split('.')
                        if len(ip_parts) == 4:
                            # Muhtemelen 172.17.x.x gibi Docker network IP'si
                            # Host local IP'yi 192.168.1.x olarak varsay
                            return jsonify({"local_ip": "192.168.1.0"})
            except:
                pass

        # Normal yöntem (host veya Docker host network mode)
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return jsonify({"local_ip": local_ip})
    except Exception as e:
        # Fallback
        return jsonify({"local_ip": "192.168.1.0"})

def scan_network_thread(session_id, base_ip, scan_type='full', start_range=1, end_range=254):
    """Thread içinde ağ tarama işlemi"""
    try:
        total_ips = end_range - start_range + 1

        active_scans[session_id] = {
            'status': 'running',
            'start_time': datetime.now().isoformat(),
            'current_ip': '',
            'progress': 0,
            'results': [],
            'scan_type': scan_type,
            'start_range': start_range,
            'end_range': end_range,
            'total_ips': total_ips
        }

        ip_parts = base_ip.split('.')
        results = []
        checked_count = 0

        for i in range(start_range, end_range + 1):
            if session_id not in active_scans:
                break  # Tarama durduruldu

            # Duraklatılmış ise bekle
            while session_id in paused_scans:
                time.sleep(1.0)  # 1 saniye bekle ve tekrar kontrol et
                if session_id not in active_scans:
                    break

            if session_id not in active_scans:
                break  # Tarama durduruldu

            test_ip = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.{i}"
            active_scans[session_id]['current_ip'] = test_ip

            checked_count += 1
            progress = (checked_count / total_ips) * 100
            active_scans[session_id]['progress'] = progress

            # IP kontrolü - Direkt CSV dosyasından değer oku
            docker_error = True  # Her zaman CSV kullanıldığını işaretle

            if test_ip in mock_devices:
                mock_status = mock_devices[test_ip]
                status = 'available' if mock_status == 1 else 'unavailable'
                print(f"CSV direct: {test_ip} -> {'Cihaz Bulundu' if mock_status == 1 else 'Cihaz Yok'} (CSV)")
            else:
                # CSV'de bulunamazsa (normalde olmaz) cihaz yok kabul et
                status = 'unavailable'
                print(f"CSV not found: {test_ip} -> Cihaz Yok")

            result_item = {
                'ip': test_ip,
                'status': status,
                'timestamp': datetime.now().isoformat()
            }

            # CSV fallback kullanıldığını işaretle
            if docker_error and test_ip in mock_devices:
                result_item['csv_fallback'] = True
                result_item['csv_value'] = mock_devices[test_ip]

            results.append(result_item)
            active_scans[session_id]['results'] = results

            time.sleep(1)  # 1 saniye bekle

        # Tarama tamamlandı
        active_scans[session_id]['status'] = 'completed'
        active_scans[session_id]['end_time'] = datetime.now().isoformat()

    except Exception as e:
        if session_id in active_scans:
            active_scans[session_id]['status'] = 'error'
            active_scans[session_id]['error'] = str(e)

@app.route("/start_scan", methods=["POST"])
def start_scan():
    data = request.get_json()
    base_ip = data.get("base_ip")
    scan_type = data.get("scan_type", "full")
    start_range = data.get("start_range", 1)
    end_range = data.get("end_range", 254)

    if not base_ip:
        return jsonify({"error": "Base IP gerekli"}), 400

    # Validasyon
    if scan_type == "range":
        if start_range < 1 or start_range > 254 or end_range < 1 or end_range > 254:
            return jsonify({"error": "IP aralığı 1-254 arası olmalı"}), 400
        if start_range >= end_range:
            return jsonify({"error": "Başlangıç IP bitiş IP'den küçük olmalı"}), 400

    # Session ID oluştur
    session_id = str(time.time()).replace('.', '')

    # Eğer zaten bir tarama varsa durdur
    if hasattr(session, 'scan_session_id') and session.scan_session_id in active_scans:
        del active_scans[session.scan_session_id]

    session.scan_session_id = session_id

    # Thread başlat
    thread = threading.Thread(target=scan_network_thread, args=(session_id, base_ip, scan_type, start_range, end_range))
    thread.daemon = True
    thread.start()

    return jsonify({"session_id": session_id, "status": "started"})

@app.route("/scan_status")
def scan_status():
    # Önce session'dan, sonra query parameter'dan al
    session_id = getattr(session, 'scan_session_id', None)
    if not session_id:
        session_id = request.args.get('session_id')

    print(f"scan_status çağrıldı, session_id: {session_id}")
    print(f"active_scans keys: {list(active_scans.keys())}")

    if not session_id or session_id not in active_scans:
        print("Tarama bulunamadı")
        return jsonify({"status": "no_scan"})

    scan_data = active_scans[session_id].copy()
    print(f"Tarama verisi: status={scan_data.get('status')}, progress={scan_data.get('progress')}")

    # Sonuçları JSON serializable hale getir
    if 'results' in scan_data:
        scan_data['results'] = scan_data['results']  # Tüm sonuçları döndür
        print(f"Sonuç sayısı: {len(scan_data['results'])}")

    return jsonify(scan_data)

@app.route("/pause_scan", methods=["POST"])
def pause_scan():
    session_id = getattr(session, 'scan_session_id', None)
    if not session_id:
        session_id = request.args.get('session_id')

    if session_id and session_id in active_scans:
        paused_scans.add(session_id)
        active_scans[session_id]['status'] = 'paused'
        return jsonify({"status": "paused"})

    return jsonify({"error": "Tarama bulunamadı"}), 404

@app.route("/resume_scan", methods=["POST"])
def resume_scan():
    session_id = getattr(session, 'scan_session_id', None)
    if not session_id:
        session_id = request.args.get('session_id')

    if session_id and session_id in active_scans:
        paused_scans.discard(session_id)
        active_scans[session_id]['status'] = 'running'
        return jsonify({"status": "resumed"})

    return jsonify({"error": "Tarama bulunamadı"}), 404

@app.route("/stop_scan", methods=["POST"])
def stop_scan():
    session_id = getattr(session, 'scan_session_id', None)
    if not session_id:
        session_id = request.args.get('session_id')

    if session_id:
        if session_id in active_scans:
            del active_scans[session_id]
        if session_id in paused_scans:
            paused_scans.discard(session_id)

    return jsonify({"status": "stopped"})

@app.route("/check_ip", methods=["POST"])
def check_ip():
    """IP adresi kontrolü için endpoint"""
    try:
        data = request.get_json()
        if not data or 'ip' not in data:
            return jsonify({"error": "IP adresi gerekli", "status": "error"}), 400

        ip = data['ip']
        print(f"IP kontrolü isteniyor: {ip}")

        # CSV'den kontrol et (şimdiki mantığa uygun)
        if ip in mock_devices:
            mock_status = mock_devices[ip]
            status = 'available' if mock_status == 1 else 'unavailable'
            response = {
                "ip": ip,
                "status": status,
                "source": "csv",
                "message": f"IP {'bulundu' if status == 'available' else 'bulunamadı'} (CSV verisi)"
            }
        else:
            # CSV'de yoksa unavailable kabul et
            response = {
                "ip": ip,
                "status": "unavailable",
                "source": "default",
                "message": "IP bulunamadı (varsayılan)"
            }

        return jsonify(response)

    except Exception as e:
        return jsonify({
            "ip": data.get('ip', 'unknown') if 'data' in locals() else 'unknown',
            "status": "error",
            "error": str(e),
            "message": "IP kontrolü sırasında hata oluştu"
        }), 500

@app.route("/test_session")
def test_session():
    session['test'] = 'working'
    session_id = getattr(session, 'scan_session_id', 'none')
    return jsonify({
        "session_id": session_id,
        "active_scans_count": len(active_scans),
        "active_scans_keys": list(active_scans.keys()),
        "session_test": session.get('test', 'not_set')
    })

@app.route("/health")
def health():
    """Health check endpoint for Kubernetes"""
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})

@app.route("/ready")
def ready():
    """Readiness probe endpoint for Kubernetes"""
    return jsonify({"status": "ready", "active_scans": len(active_scans)})

@app.route("/metrics")
def metrics():
    """Basic metrics endpoint"""
    return jsonify({
        "total_scans": len(active_scans),
        "paused_scans": len(paused_scans),
        "mock_devices_count": len(mock_devices),
        "uptime": "simulated"
    })

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
