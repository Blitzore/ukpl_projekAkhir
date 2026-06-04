import threading
import time
import urllib.request
import urllib.parse
import http.cookiejar
import sys
import os
from concurrent.futures import ThreadPoolExecutor, as_completed

# Ensure UKPL directory is in Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, init_app

BASE_URL = 'http://localhost:5001'

# ─── Start test server on port 5001 ────────────────────────────────
def run_server():
    init_app()
    app.run(port=5001, debug=False, use_reloader=False)

# ─── Login ONCE and return the session cookie string ────────────────
def get_session_cookie_string():
    """
    Login once using a CookieJar opener, then extract the raw session cookie
    string so it can be shared among concurrent workers efficiently.
    """
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(jar),
        urllib.request.HTTPRedirectHandler()
    )
    login_url = f'{BASE_URL}/login'
    data = urllib.parse.urlencode({
        'username': 'customer',
        'password': 'customer123'
    }).encode('utf-8')
    try:
        with opener.open(login_url, data, timeout=10):
            pass
    except Exception as e:
        print(f"  [WARN] Login failed: {e}")
        return None

    # Extract cookie header string from the jar
    cookies = '; '.join(f'{c.name}={c.value}' for c in jar)
    return cookies if cookies else None

# ─── Execute a single /calculate request using the cookie string ────
def execute_request(cookie_str):
    url = f'{BASE_URL}/calculate'
    data = urllib.parse.urlencode({
        'belanja': '1500000',
        'member_tier': '2'
    }).encode('utf-8')
    req = urllib.request.Request(url, data=data)
    if cookie_str:
        req.add_header('Cookie', cookie_str)
    start_time = time.time()
    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            status = response.getcode()
            response.read()
            success = (status == 200)
    except Exception:
        success = False
    duration = time.time() - start_time
    return success, duration

# ─── Performance test runner ────────────────────────────────────────
def run_performance_test(name, num_users, reqs_per_user, cookie_str):
    print(f"\n==========================================")
    print(f" Running: {name}")
    print(f" Parameters: {num_users} Pengguna Bersamaan, {reqs_per_user} Permintaan/Pengguna")
    print(f"==========================================")

    total_requests = num_users * reqs_per_user
    durations = []
    success_count = 0

    start_test = time.time()
    with ThreadPoolExecutor(max_workers=num_users) as executor:
        futures = [executor.submit(execute_request, cookie_str) for _ in range(total_requests)]
        for future in as_completed(futures):
            success, duration = future.result()
            durations.append(duration)
            if success:
                success_count += 1

    total_duration = time.time() - start_test

    avg_response = sum(durations) / len(durations) if durations else 0
    max_response = max(durations) if durations else 0
    min_response = min(durations) if durations else 0
    throughput   = total_requests / total_duration if total_duration > 0 else 0
    success_rate = (success_count / total_requests) * 100 if total_requests > 0 else 0

    print(f"  Total Permintaan Dikirim : {total_requests}")
    print(f"  Permintaan Berhasil      : {success_count} ({success_rate:.2f}%)")
    print(f"  Total Waktu Eksekusi     : {total_duration:.2f} detik")
    print(f"  Rata-rata Waktu Respons  : {avg_response*1000:.2f} ms")
    print(f"  Waktu Respons Minimum    : {min_response*1000:.2f} ms")
    print(f"  Waktu Respons Maksimum   : {max_response*1000:.2f} ms")
    print(f"  Throughput               : {throughput:.2f} req/detik")
    print(f"==========================================")

    return {
        'name': name,
        'total': total_requests,
        'success': success_count,
        'success_rate': success_rate,
        'total_duration': round(total_duration, 2),
        'avg_ms': round(avg_response * 1000, 2),
        'min_ms': round(min_response * 1000, 2),
        'max_ms': round(max_response * 1000, 2),
        'throughput': round(throughput, 2),
    }


if __name__ == '__main__':
    # 1. Start server in background
    print("Memulai server uji di port 5001...")
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    time.sleep(2)  # wait for server to boot

    # 2. Login ONCE and share the session cookie
    print("Mengautentikasi sesi penguji...")
    cookie_str = get_session_cookie_string()
    if cookie_str:
        print(f"  Session cookie diperoleh: {cookie_str[:40]}...")
    else:
        print("  [WARN] Cookie tidak diperoleh, test mungkin menghasilkan 302 redirect.")

    # 3. Load Testing: 10 concurrent users, 5 requests each (50 total)
    load_result = run_performance_test(
        "LOAD TESTING (Beban Normal)",
        num_users=10,
        reqs_per_user=5,
        cookie_str=cookie_str
    )

    # 4. Stress Testing: 50 concurrent users, 8 requests each (400 total)
    stress_result = run_performance_test(
        "STRESS TESTING (Beban Tinggi)",
        num_users=50,
        reqs_per_user=8,
        cookie_str=cookie_str
    )

    print("\nPengujian kinerja selesai.")
