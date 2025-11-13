import os
from flask import Flask, request, jsonify, render_template
from models import db, Crop, IrrigationLog, SensorData
from logic import decide_irrigation, save_sensor_data
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='../dashboard', template_folder='../dashboard')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.route('/')
def index():
    return render_template('index.html')

# API para o ESP32 enviar dados
@app.route('/api/data', methods=['POST'])
def receive_data():
    data = request.json
    crop_id = data.get('crop_id', 1) # Por padrão, cultura 1
    moisture = data.get('moisture')

    if moisture is None:
        return jsonify({"status": "error", "message": "Missing moisture data"}), 400

    crop = Crop.query.get(crop_id)
    if not crop:
        return jsonify({"status": "error", "message": "Crop not found"}), 404

    save_sensor_data(crop_id, moisture)
    
    should_irrigate, duration, reason = decide_irrigation(crop, moisture)

    if should_irrigate:
        print(f"Irrigando cultura '{crop.name}' por {duration}s. Motivo: {reason}")
        return jsonify({"irrigate": True, "duration": duration, "reason": reason})
    else:
        print(f"Não irrigar. Motivo: {reason}")
        return jsonify({"irrigate": False, "reason": reason})

# APIs para o Dashboard
@app.route('/api/crops', methods=['GET'])
def get_crops():
    crops = Crop.query.all()
    return jsonify([{'id': c.id, 'name': c.name} for c in crops])

@app.route('/api/crops', methods=['POST'])
def add_crop():
    data = request.json
    new_crop = Crop(
        name=data['name'],
        min_moisture=data['min_moisture'],
        ideal_moisture=data['ideal_moisture'],
        check_frequency_hours=data['check_frequency_hours'],
        irrigation_duration_seconds=data['irrigation_duration_seconds']
    )
    db.session.add(new_crop)
    db.session.commit()
    return jsonify({"status": "success", "id": new_crop.id})

@app.route('/api/status/<int:crop_id>')
def get_status(crop_id):
    crop = Crop.query.get_or_404(crop_id)
    last_data = SensorData.query.filter_by(crop_id=crop_id).order_by(SensorData.timestamp.desc()).first()
    last_irrigation = IrrigationLog.query.filter_by(crop_id=crop_id).order_by(IrrigationLog.timestamp.desc()).first()
    
    status = {
        "crop_name": crop.name,
        "last_moisture": last_data.moisture if last_data else 'N/A',
        "last_reading_time": last_data.timestamp.isoformat() if last_data else 'N/A',
        "last_irrigation": {
            "time": last_irrigation.timestamp.isoformat() if last_irrigation else 'N/A',
            "duration": last_irrigation.duration_seconds if last_irrigation else 'N/A',
            "reason": last_irrigation.reason if last_irrigation else 'N/A'
        }
    }
    return jsonify(status)

if __name__ == '__main__':
    with app.app_context():
        db.create_all() # Cria o banco de dados e as tabelas
    app.run(debug=True, host='0.0.0.0')