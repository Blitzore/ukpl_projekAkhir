from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
import os
import database
import discount

app = Flask(__name__)
app.secret_key = 'shopsphere_s3cr3t_k3y_2026'

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MATERIALS_DIR = os.path.join(BASE_DIR, 'static', 'materials')

def init_app():
    # Make sure materials directory exists
    os.makedirs(MATERIALS_DIR, exist_ok=True)
    
    # Create downloadable catalog files for members
    catalog_path = os.path.join(MATERIALS_DIR, 'product_catalog.txt')
    if not os.path.exists(catalog_path):
        with open(catalog_path, 'w', encoding='utf-8') as f:
            f.write("ShopSphere - Katalog Produk 2026\n")
            f.write("=" * 40 + "\n\n")
            f.write("1. Wireless Headphones Premium  - Rp 1.200.000\n")
            f.write("2. Mechanical Keyboard RGB      - Rp 850.000\n")
            f.write("3. Smart Watch Series 5         - Rp 2.100.000\n")
            f.write("4. Portable Charger 20000mAh    - Rp 350.000\n")
            f.write("5. Bluetooth Speaker Mini       - Rp 450.000\n\n")
            f.write("Harga berlaku untuk member terdaftar.\n")

    member_guide_path = os.path.join(MATERIALS_DIR, 'panduan_member.txt')
    if not os.path.exists(member_guide_path):
        with open(member_guide_path, 'w', encoding='utf-8') as f:
            f.write("ShopSphere - Panduan Program Keanggotaan\n")
            f.write("=" * 40 + "\n\n")
            f.write("LEVEL KEANGGOTAAN:\n")
            f.write("  Bronze (0) : Diskon 0% (belanja < 1jt) / 10% (belanja >= 1jt)\n")
            f.write("  Silver (1) : Diskon 5% (belanja < 1jt) / 15% (belanja >= 1jt)\n")
            f.write("  Gold   (2) : Diskon 10% (belanja < 1jt) / 20% (belanja >= 1jt)\n\n")
            f.write("Upgrade level dengan bertransaksi lebih banyak setiap bulan!\n")
            
    database.init_db()

@app.route('/')
def index():
    user = session.get('user')
    comments = database.get_comments()
    
    # List files available in materials folder for normal download
    files = []
    if os.path.exists(MATERIALS_DIR):
        files = [f for f in os.listdir(MATERIALS_DIR) if os.path.isfile(os.path.join(MATERIALS_DIR, f))]
        
    return render_template('index.html', user=user, comments=comments, files=files)

@app.route('/register', methods=['POST'])
def register():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    
    if not username or not password:
        return render_template('index.html', error="Username and password are required for registration.")
        
    success = database.register_user(username, password)
    if success:
        return render_template('index.html', msg="Registration successful! Please login.")
    else:
        return render_template('index.html', error="Username already exists.")

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    
    user, err = database.login_user(username, password)
        
    if user:
        session['user'] = user
        return redirect(url_for('index'))
    else:
        comments = database.get_comments()
        files = os.listdir(MATERIALS_DIR) if os.path.exists(MATERIALS_DIR) else []
        return render_template('index.html', error=err or "Invalid credentials.", comments=comments, files=files)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('index'))

@app.route('/calculate', methods=['POST'])
def calculate():
    if 'user' not in session:
        return redirect(url_for('index'))
        
    belanja_raw = request.form.get('belanja', '').strip()
    member_tier_raw = request.form.get('member_tier', '').strip()
    
    # Process belanja input
    try:
        if '.' in belanja_raw:
            belanja = float(belanja_raw)
        else:
            belanja = int(belanja_raw)
    except ValueError:
        belanja = belanja_raw

    # Process member_tier input - comes as string '0', '1', or '2' from select
    try:
        member_tier = int(member_tier_raw)
    except ValueError:
        member_tier = member_tier_raw
        
    discount_tier = discount.calculate_discount(belanja, member_tier)
    
    # Get discount percentage for this tier
    pct = discount.get_discount_pct(discount_tier)

    # Compute nominal discount and final price (only if valid)
    if discount_tier != 'ERROR' and isinstance(belanja, (int, float)):
        belanja_val = float(belanja)
        nominal_diskon = belanja_val * pct / 100
        harga_final = belanja_val - nominal_diskon
    else:
        belanja_val = None
        nominal_diskon = None
        harga_final = None

    # Human-readable description map
    discount_desc_map = {
        'GOLD_HIGH':   'Gold Member – diskon 20% (belanja ≥ Rp 1.000.000)',
        'GOLD_LOW':    'Gold Member – diskon 10% (belanja < Rp 1.000.000)',
        'SILVER_HIGH': 'Silver Member – diskon 15% (belanja ≥ Rp 1.000.000)',
        'SILVER_LOW':  'Silver Member – diskon 5% (belanja < Rp 1.000.000)',
        'BRONZE_HIGH': 'Bronze Member – diskon 10% (belanja ≥ Rp 1.000.000)',
        'BRONZE_LOW':  'Bronze Member – diskon 0% (belanja < Rp 1.000.000)',
        'ERROR':       'Input tidak valid atau di luar batas yang diizinkan.',
    }
    discount_desc = discount_desc_map.get(discount_tier, 'Kesalahan pemrosesan.')

    result_data = {
        'belanja':       belanja_raw,
        'member_tier':   member_tier_raw,
        'discount_tier': discount_tier,
        'discount_desc': discount_desc,
        'pct':           pct,
        'nominal_diskon': f"{nominal_diskon:,.0f}" if nominal_diskon is not None else None,
        'harga_final':    f"{harga_final:,.0f}" if harga_final is not None else None,
    }
    
    user = session.get('user')
    comments = database.get_comments()
    files = os.listdir(MATERIALS_DIR) if os.path.exists(MATERIALS_DIR) else []
    return render_template('index.html', user=user, result=result_data, comments=comments, files=files)

@app.route('/comment', methods=['POST'])
def post_comment():
    if 'user' not in session:
        return redirect(url_for('index'))
        
    username = session['user']['username']
    content = request.form.get('content', '')
    
    if content.strip():
        database.add_comment(username, content)
        
    return redirect(url_for('index'))

@app.route('/clear_comments', methods=['POST'])
def clear_comments():
    database.clear_comments()
    return redirect(url_for('index'))

@app.route('/download')
def download():
    filename = request.args.get('file', '')
    
    # VULNERABLE: Direct file inclusion without path verification
    file_path = os.path.join(MATERIALS_DIR, filename)
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return f"File not found: {file_path}", 404

if __name__ == '__main__':
    init_app()
    app.run(debug=True, port=5000)
