import paho.mqtt.client as mqtt
import influxdb_client
import json
from influxdb_client.client.write_api import SYNCHRONOUS
import os
from dotenv import load_dotenv

load_dotenv()
# --- 1. DATABASE SETUP ---
token = os.getenv("INFLUXDB_TOKEN")
org = "Factory"  
url = "http://127.0.0.1:8086"
bucket = "Motor_01"  

db_client = influxdb_client.InfluxDBClient(url=url, token=token, org=org)
write_api = db_client.write_api(write_options=SYNCHRONOUS)


def on_message(client, userdata, msg):
    try:
        # Crack open the incoming JSON package
        data = json.loads(msg.payload.decode())
        
        device_id = data["device_id"]
        metrics = data["metrics"]
        
        print(f"\n Received complex payload from {device_id}...")

        # Map all three metrics into a single multi-field database point
        point = (
            influxdb_client.Point("motor_telemetry")
            .tag("asset_id", device_id)
            .field("temperature", float(metrics["temperature"]))
            .field("vibration", float(metrics["vibration"]))
            .field("rpm", float(metrics["rpm"]))
        )
        
        # Ship it off to InfluxDB
        write_api.write(bucket=bucket, org=org, record=point)
        print(f"✅ Saved to Database -> Temp: {metrics['temperature']}°C | Vib: {metrics['vibration']}mm/s | RPM: {metrics['rpm']}")
        
    except Exception as e:
        print(f"❌ Error parsing payload: {e}")

# --- 3. THE NETWORK ---
mqtt_client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqtt_client.on_message = on_message
mqtt_client.connect("broker.hivemq.com", 1883)
mqtt_client.subscribe("digital_twin/test/motor1")

print("Upgraded Ingestion Brain Online. Waiting for structured data...")
mqtt_client.loop_forever()