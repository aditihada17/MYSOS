import os
from flask import Flask, render_template, request, jsonify, send_from_directory
from datetime import datetime

app = Flask(__name__)

# Folder Setup
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
AUDIO_FOLDER = os.path.join(BASE_DIR, 'static', 'audio')
if not os.path.exists(AUDIO_FOLDER):
    os.makedirs(AUDIO_FOLDER)

alerts = []

@app.route('/')
def index():
    return render_template('dashboard.html', alerts=alerts)

# --- LOCATION RECEIVER ---
@app.route('/send_sos', methods=['POST'])
def send_sos():
    try:
        # Android kabhi-kabhi JSON header ke bina bhejta hai, isliye force=True
        data = request.get_json(force=True)
        lat = data.get('lat')
        lng = data.get('lng')
        current_time = datetime.now().strftime("%I:%M:%S %p")
        
        print(f"📍 DATA RECEIVED: Lat {lat}, Lng {lng}") # Terminal mein print karega

        alerts.insert(0, {
            'id': len(alerts) + 1,
            'lat': str(lat),
            'lng': str(lng),
            'time': current_time,
            'audio': None
        })
        return jsonify({"status": "Alert Received"}), 200
    except Exception as e:
        print(f"❌ Error in Location: {e}")
        return "Error", 400

# --- AUDIO RECEIVER ---

@app.route('/upload_audio', methods=['POST'])
def upload_audio():
    try:
        if 'file' not in request.files:
            print("❌ No file part")
            return "No file", 400
        
        file = request.files['file']
        if file.filename == '':
            return "No selected file", 400
            
        filename = f"evidence_{datetime.now().strftime('%H%M%S')}.mp4"
        file.save(os.path.join(AUDIO_FOLDER, filename))
        
        print(f"🎙️ AUDIO SAVED: {filename}")

        # Link audio to latest alert
        if alerts:
            alerts[0]['audio'] = filename
            
        return "File Uploaded", 200
    except Exception as e:
        print(f"❌ Error in Audio: {e}")
        return "Error", 500
# --- AUDIO STREAMING ROUTE (Ye Naya Hai) ---
@app.route('/play_audio/<filename>')
def play_audio(filename):
    # Ye browser ko batata hai ki ye Audio file hai, cache mat karo
    response = send_from_directory(AUDIO_FOLDER, filename)
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Content-Type"] = "audio/mp4"
    return response

if __name__ == '__main__':
    # Debug mode ON aur Port 5001
    app.run(debug=True, port=5001)
    