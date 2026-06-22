import os
# pyrefly: ignore [missing-import]
from flask import Flask, render_template, request, jsonify
from datetime import datetime

# ✅ CHANGE 1: Cloudinary Import kiya
# pyrefly: ignore [missing-import]
import cloudinary
# pyrefly: ignore [missing-import]
import cloudinary.uploader

app = Flask(__name__)

# --- CONFIGURATION (Yahan apni details paste karni hain) ---
cloudinary.config( 
  cloud_name = "dqbfwy5uf", 
  api_key = "363977977715599", 
  api_secret = "b3AuJ5_LZKkYksa-o_eue0U6adY",
  secure = True
)

alerts = []

@app.route('/')
def index():
    return render_template('dashboard.html', alerts=alerts)

# --- LOCATION RECEIVER (Ye Same rahega) ---
@app.route('/send_sos', methods=['POST'])
def send_sos():
    try:
        data = request.get_json(force=True)
        lat = data.get('lat')
        lng = data.get('lng')
        
        # Time setup
        now = datetime.now()
        current_date = now.strftime("%d-%m-%Y")
        current_time = now.strftime("%I:%M:%S %p")
        
        print(f"📍 DATA: Lat {lat}, Lng {lng}")

        # Alert save kar rahe hain (Audio abhi None hai)
        alerts.insert(0, {
            'id': len(alerts) + 1,
            'lat': str(lat),
            'lng': str(lng),
            'date': current_date,
            'time': current_time,
            'audio': None  # Audio link baad mein aayega
        })
        return jsonify({"status": "Alert Received"}), 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return "Error", 400

# --- AUDIO RECEIVER (Yahan Bada Change hai) ---
@app.route('/upload_audio', methods=['POST'])
def upload_audio():
    try:
        if 'file' not in request.files:
            return "No file", 400
        
        file = request.files['file']
        if file.filename == '':
            return "No selected file", 400

        print("☁️ Uploading audio to Cloudinary...")

        # ✅ CHANGE 2: File ko Laptop ki jagah Cloud par bheja
        # Note: resource_type="video" rakhna zaroori hai (Cloudinary audio ko video maanta hai)
        upload_result = cloudinary.uploader.upload(file, resource_type="video")
        
        # Wahan se Link (URL) mila
        audio_url = upload_result['secure_url']
        print(f"✅ Uploaded! Link: {audio_url}")

        # Latest alert mein wo Link save kar diya
        if alerts:
            alerts[0]['audio'] = audio_url
            
        return "File Uploaded", 200
    except Exception as e:
        print(f"❌ Upload Error: {e}")
        return "Error", 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)