# TUGAS PENGAMBILAN BUKTI (SCREENSHOT) — LAPORAN PENGUJIAN SHOPSPHERE

Dokumen ini berisi pembagian tugas untuk dua orang dalam mengumpulkan bukti visual (screenshot) yang diperlukan pada laporan pengujian `laporan_pengujian.md`.

> **Prasyarat:** Aplikasi ShopSphere sudah berjalan di `http://127.0.0.1:5000`.
> Jalankan terlebih dahulu: `python app.py` dari direktori `c:\TCC\UKPL`

---

## 👤 ORANG 1 — Penguji Keamanan (Security Tester)
*Bertanggung jawab atas Seksi 5 (Security Testing) dan Seksi 8 (Ringkasan)*

---

### 📸 SS-1: SQL Injection — Login Bypass via Browser

**Tujuan:** Membuktikan bahwa sistem bisa ditembus tanpa password.

**Langkah-langkah:**
1. Buka browser, akses `http://127.0.0.1:5000`
2. Di kolom **Username**, ketik persis: `admin' --`
3. Di kolom **Password**, ketik apapun (contoh: `salah123`)
4. Klik tombol **Masuk**
5. Screenshot seluruh halaman dashboard yang muncul (membuktikan login berhasil sebagai `admin`)

**Lokasi di laporan:** Seksi 5.1

---

### 📸 SS-2: Stored XSS — Script Alert di Browser

**Tujuan:** Membuktikan script berbahaya dieksekusi oleh browser.

**Langkah-langkah:**
1. Login normal menggunakan akun `customer` / `customer123`
2. Scroll ke bagian **Forum & Testimoni**
3. Di kolom komentar, ketik persis:
   ```
   <script>alert("StoredXSS-Audit")</script>
   ```
4. Klik **Kirim Komentar**
5. Screenshot popup alert yang muncul di browser (judul: "StoredXSS-Audit")
6. Screenshot lagi setelah menutup alert, menunjukkan komentar tersimpan di feed

**Lokasi di laporan:** Seksi 5.2

---

### 📸 SS-3: Directory Traversal — Unduh File Server via URL

**Tujuan:** Membuktikan file di luar folder yang diizinkan dapat diunduh.

**Langkah-langkah:**
1. Pastikan sudah login (gunakan akun manapun)
2. Di address bar browser, ketik URL berikut persis:
   ```
   http://127.0.0.1:5000/download?file=../../app.py
   ```
3. Tekan Enter
4. Screenshot dialog download yang muncul **atau** buka file yang terunduh dan screenshot isinya
5. Konfirmasi bahwa isi file adalah kode Python Flask (`app = Flask(__name__)`)

**Lokasi di laporan:** Seksi 5.3

---

### 📸 SS-4: Output Terminal — Menjalankan test_security.py

**Tujuan:** Membuktikan semua security test PASS secara otomatis.

**Langkah-langkah:**
1. Buka terminal/Command Prompt
2. Masuk ke direktori proyek: `cd c:\TCC\UKPL`
3. Jalankan perintah:
   ```bash
   python -m unittest tests/test_security.py -v
   ```
4. Tunggu hingga selesai
5. Screenshot seluruh output terminal yang menampilkan:
   - `test_directory_traversal_exploit ... ok`
   - `test_sql_injection_exploit ... ok`
   - `test_stored_xss_exploit ... ok`
   - `Ran 3 tests in X.XXXs`
   - `OK`

**Lokasi di laporan:** Seksi 5.4

---

### 📸 SS-5: Ringkasan — Semua Test Pass Sekaligus

**Tujuan:** Membuktikan seluruh suite pengujian lulus 100%.

**Langkah-langkah:**
1. Di terminal yang sama, jalankan:
   ```bash
   python -m unittest tests/test_whitebox.py tests/test_blackbox.py tests/test_integration.py tests/test_security.py -v
   ```
2. Tunggu semua test selesai
3. Screenshot output akhir yang menampilkan:
   - `Ran 17 tests in X.XXXs`
   - `OK`

**Lokasi di laporan:** Seksi 8 (Ringkasan)

---

---

## 👤 ORANG 2 — Penguji Fungsional & Kinerja
*Bertanggung jawab atas Seksi 3 (Whitebox), Seksi 4 (Blackbox), Seksi 6 (Integration) dan Seksi 7 (Performance)*

---

### 📸 SS-6: Output Terminal — Menjalankan test_whitebox.py

**Tujuan:** Membuktikan semua whitebox test (6 basis paths) PASS secara otomatis.

**Langkah-langkah:**
1. Buka terminal/Command Prompt
2. Masuk ke direktori proyek: `cd c:\TCC\UKPL`
3. Jalankan perintah:
   ```bash
   python -m unittest tests/test_whitebox.py -v
   ```
4. Tunggu hingga selesai
5. Screenshot seluruh output terminal yang menampilkan:
   - `test_path_1_invalid_types ... ok`
   - `test_path_2_belanja_out_of_bounds ... ok`
   - `test_path_3_member_tier_out_of_bounds ... ok`
   - `test_path_4_gold_tier ... ok`
   - `test_path_5_silver_tier ... ok`
   - `test_path_6_bronze_tier ... ok`
   - `Ran 6 tests in X.XXXs`
   - `OK`

**Lokasi di laporan:** Seksi 3.8

---

### 📸 SS-7: Output Terminal — Menjalankan test_blackbox.py

**Tujuan:** Membuktikan semua blackbox test (ECP, BVA, State Transition) PASS secara otomatis.

**Langkah-langkah:**
1. Di terminal yang sama, jalankan:
   ```bash
   python -m unittest tests/test_blackbox.py -v
   ```
2. Tunggu hingga selesai
3. Screenshot seluruh output terminal yang menampilkan:
   - `test_bva_belanja_boundaries ... ok`
   - `test_bva_member_tier_boundaries ... ok`
   - `test_ecp_invalid_inputs ... ok`
   - `test_ecp_non_integer_inputs ... ok`
   - `test_ecp_output_classes ... ok`
   - `test_ecp_valid_inputs ... ok`
   - `test_state_transitions ... ok`
   - `Ran 7 tests in X.XXXs`
   - `OK`

**Lokasi di laporan:** Seksi 4.5

---

### 📸 SS-8: Tampilan Aplikasi — Kalkulator Diskon (Hasil Lengkap)

**Tujuan:** Membuktikan fitur kalkulator menampilkan harga akhir dengan benar.

**Langkah-langkah:**
1. Buka browser, akses `http://127.0.0.1:5000`
2. Login dengan akun `customer` / `customer123`
3. Di section **Kalkulator Diskon Member**:
   - Isi **Nominal Belanja**: `1500000`
   - Pilih **Level Member**: `🥇 Gold (Tier 2)`
4. Klik tombol **Hitung Diskon**
5. Screenshot hasil yang muncul, memastikan terlihat:
   - Total Belanja: Rp 1500000
   - Level Member: 🥇 Gold
   - Persentase Diskon: 20%
   - Potongan Harga: – Rp 300,000
   - **Harga yang Dibayar: Rp 1,200,000** (angka besar)
   - Badge: GOLD_HIGH

**Lokasi di laporan:** Seksi 6.3

---

### 📸 SS-9: Tampilan Aplikasi — Halaman Login (Lockout)

**Tujuan:** Membuktikan mekanisme lockout bekerja sesuai state machine.

**Langkah-langkah:**
1. Logout terlebih dahulu jika masih login
2. Di halaman login, gunakan username `customer` dan password **salah** 3 kali berturut-turut
3. Screenshot pesan error setelah:
   - Percobaan ke-1: `"...Percobaan 1/3."`
   - Percobaan ke-2: `"...Percobaan 2/3."`
   - Percobaan ke-3: `"Terlalu banyak percobaan... Akun dikunci selama 30 detik."`
4. Kumpulkan 1-3 screenshot sesuai kebutuhan

**Lokasi di laporan:** Seksi 4.3 (Blackbox State Transition)

---

### 📸 SS-10: Output Terminal — Menjalankan test_integration.py

**Tujuan:** Membuktikan integration test berjalan dan PASS.

**Langkah-langkah:**
1. Buka terminal baru (pastikan Flask di terminal lain tetap berjalan di port 5000)
2. Masuk ke direktori: `cd c:\TCC\UKPL`
3. Jalankan perintah:
   ```bash
   python -m unittest tests/test_integration.py -v
   ```
4. Tunggu hingga selesai
5. Screenshot output terminal yang menampilkan:
   - `test_full_integration_flow ... ok`
   - `Ran 1 test in X.XXXs`
   - `OK`

**Lokasi di laporan:** Seksi 6.3

---

### 📸 SS-11: Output Terminal — Menjalankan test_performance.py

**Tujuan:** Membuktikan load test dan stress test berhasil 100%.

**Langkah-langkah:**
1. Di terminal (pastikan Flask berjalan di terminal lain):
   ```bash
   python tests/test_performance.py
   ```
2. Tunggu proses selesai (~25-30 detik)
3. Screenshot seluruh output terminal yang menampilkan:
   - Blok "LOAD TESTING (Beban Normal)" → `Permintaan Berhasil: 50 (100.00%)`
   - Blok "STRESS TESTING (Beban Tinggi)" → `Permintaan Berhasil: 400 (100.00%)`
   - Baris "Pengujian kinerja selesai."

**Lokasi di laporan:** Seksi 7.5

---

---

## 📋 Checklist Pengumpulan Screenshot

### Orang 1 (Keamanan):
- [ ] SS-1: SQL Injection login bypass di browser
- [ ] SS-2: XSS alert popup di browser
- [ ] SS-3: Directory traversal unduh app.py
- [ ] SS-4: Output terminal `test_security.py -v` → 3 test OK
- [ ] SS-5: Output terminal semua 17 test → OK

### Orang 2 (Fungsional & Kinerja):
- [ ] SS-6: Output terminal `test_whitebox.py -v` → 6 test OK
- [ ] SS-7: Output terminal `test_blackbox.py -v` → 7 test OK
- [ ] SS-8: Tampilan kalkulator diskon dengan harga final Rp 1.200.000
- [ ] SS-9: Pesan lockout login (1/3, 2/3, dikunci)
- [ ] SS-10: Output terminal `test_integration.py -v` → 1 test OK
- [ ] SS-11: Output terminal `test_performance.py` → 100% berhasil

---

## 📁 Format Penyimpanan Screenshot

Simpan semua screenshot di folder:
```
c:\TCC\UKPL\screenshots\
```

Nama file yang direkomendasikan:
- `ss1_sql_injection_browser.png`
- `ss2_xss_alert.png`
- `ss3_directory_traversal.png`
- `ss4_terminal_security_test.png`
- `ss5_terminal_all_17_tests.png`
- `ss6_terminal_whitebox_test.png`
- `ss7_terminal_blackbox_test.png`
- `ss8_kalkulator_diskon_hasil.png`
- `ss9_lockout_login.png`
- `ss10_terminal_integration_test.png`
- `ss11_terminal_performance_test.png`

Setelah screenshot terkumpul, sisipkan gambar ke dalam `laporan_pengujian.md` pada bagian `[SCREENSHOT DIPERLUKAN]` menggunakan format:
```markdown
![Keterangan Screenshot](screenshots/nama_file.png)
```
