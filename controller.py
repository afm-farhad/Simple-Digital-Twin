import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS
import paho.mqtt.client as mqtt
import time
import math
import os
from dotenv import load_dotenv

# --- 1. DATABASE & NETWORK CONNECTION ---
load_dotenv()
token = os.getenv("INFLUXDB_TOKEN")
org = "Factory" 
url = "http://127.0.0.1:8086"
bucket = "Motor_01" 

# Connect to Database
client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)
query_api = client.query_api()
write_api = client.write_api(write_options=SYNCHRONOUS) 

# Connect to MQTT to send commands
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.connect("broker.hivemq.com", 1883)
mqtt_client.loop_start() 



while True:
    query = f'''
    from(bucket:"{bucket}") 
        |> range(start: -2m) 
        |> filter(fn: (r) => r._measurement == "motor_telemetry" and r._field == "vibration")
    '''
    result = query_api.query(org=org, query=query)

    vibrations = []
    for table in result:
        for record in table.records:
            vibrations.append(record.get_value())

    if len(vibrations) > 10:
        current_vib = vibrations[-1]
        mean = sum(vibrations) / len(vibrations)
        variance = sum((x - mean) ** 2 for x in vibrations) / len(vibrations)
        std_dev = math.sqrt(variance)
        
        if std_dev > 0:
            z_score = (current_vib - mean) / std_dev
        else:
            z_score = 0.0

        print(f"Live Vibration: {current_vib:.2f} mm/s | Baseline Avg: {mean:.2f} | Z-Score: {z_score:+.2f}")

       
        if z_score > 2.5:
            print(" STATISTICAL ANOMALY DETECTED! ")
            
            # 1. Write the STRUCTURED incident report to the database
            point = (
                influxdb_client.Point("system_alerts")
                .tag("asset_id", "motor_01")
                .field("action_taken", " EMERGENCY STOP EXECUTED VIA CLOUD")
                .field("fault_type", "Critical Bearing Micro-Slip")
                .field("z_score", float(z_score))
                .field("vibration_mm_s", float(current_vib))
            )
            write_api.write(bucket=bucket, org=org, record=point)
            print("📝 Structured incident report permanently logged.")

            # 2. Fire the Kill-Switch
            print(" FIRING EMERGENCY STOP COMMAND OVER THE CLOUD\n")
            mqtt_client.publish("digital_twin/test/command", "EMERGENCY_STOP")
            
            time.sleep(10)
            
    else:
        print(f"⌛ Gathering baseline... ({len(vibrations)}/11 data points collected)")
        
    time.sleep(3)