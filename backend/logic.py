from models import IrrigationLog, SensorData, db
from weather import will_rain_soon
from datetime import datetime, timedelta

def decide_irrigation(crop, current_moisture):
    # 1. REGRA DE OURO: Umidade Crítica (Ignora chuva)
    if current_moisture < crop.min_moisture:
        reason = "Umidade Crítica"
        duration = crop.irrigation_duration_seconds
        log_irrigation(crop.id, duration, reason)
        return True, duration, reason

    # 2. REGRA: Previsão de Chuva
    if will_rain_soon():
        reason = "Chuva Prevista, Irrigação Cancelada"
        return False, 0, reason

    # 3. REGRA: Frequência e Umidade Ideal
    last_irrigation = IrrigationLog.query.filter_by(crop_id=crop.id).order_by(IrrigationLog.timestamp.desc()).first()
    
    time_since_last = datetime.now() - last_irrigation.timestamp if last_irrigation else timedelta(hours=999)

    if time_since_last >= timedelta(hours=crop.check_frequency_hours):
        if current_moisture < crop.ideal_moisture:
            reason = "Irrigação Programada"
            duration = crop.irrigation_duration_seconds
            log_irrigation(crop.id, duration, reason)
            return True, duration, reason
        else:
            reason = "Umidade Ideal, Sem Irrigação Necessária"
            return False, 0, reason
    else:
        reason = "Fora da Janela de Irrigação"
        return False, 0, reason

def log_irrigation(crop_id, duration, reason):
    log = IrrigationLog(crop_id=crop_id, duration_seconds=duration, reason=reason)
    db.session.add(log)
    db.session.commit()

def save_sensor_data(crop_id, moisture):
    data = SensorData(crop_id=crop_id, moisture=moisture)
    db.session.add(data)
    db.session.commit()