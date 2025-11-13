from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Crop(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    # Umidade mínima (%) - irriga de qualquer jeito se estiver abaixo
    min_moisture = db.Column(db.Float, nullable=False) 
    # Frequência de verificação (em horas)
    check_frequency_hours = db.Column(db.Integer, nullable=False)
    # Duração da irrigação (em segundos)
    irrigation_duration_seconds = db.Column(db.Integer, nullable=False)
    # Umidade ideal (%) - irriga se estiver abaixo e não for chover
    ideal_moisture = db.Column(db.Float, nullable=False)

class IrrigationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    crop_id = db.Column(db.Integer, db.ForeignKey('crop.id'), nullable=False)
    duration_seconds = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(100), nullable=False) # Ex: "Umidade Crítica", "Irrigação Programada"

class SensorData(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, nullable=False, server_default=db.func.now())
    crop_id = db.Column(db.Integer, db.ForeignKey('crop.id'), nullable=False)
    moisture = db.Column(db.Float, nullable=False)