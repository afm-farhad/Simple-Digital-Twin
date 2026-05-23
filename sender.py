import paho.mqtt.client as mqtt
import time
import random
import json
import sys
import os
# --- Emergency System ---
def on_command(client, userdata, msg):
    command = msg.payload.decode()
    if command == "EMERGENCY_STOP":
        print("\ FATAL: EMERGENCY STOP SIGNAL RECEIVED FROM AI")
        print("🔌 Cutting power to the motor immediately...")
        os._exit(0)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_command
client.connect("broker.hivemq.com", 1883)

# Subscribing to the exact lowercase channel the AI uses
client.subscribe("digital_twin/test/command")
client.loop_start()

print("Simulation_starts")

base_rpm = 1500
temperature = 65.0
time_counter = 0

while True:
    time_counter += 1

    if time_counter % 40 in range(15, 25):
        rpm = base_rpm + random.uniform(300, 400)
        vibration = random.uniform(4.5, 6.0)
        temperature += random.uniform(0.5, 1.5)
    else:
        rpm = base_rpm + random.uniform(-20, 20)
        vibration = random.uniform(1.2, 2.5) # Fixed 'unifrom' typo here
        
        if temperature > 65.0:
            temperature -= random.uniform(0.1, 0.4)
        else:
            temperature += random.uniform(-0.2, 0.2)
    
    if random.random() < 0.03:
        vibration += random.uniform(3.0, 5.0)

    payload = {
        "device_id": "motor_01",
        "timestamp": time.time(),
        "metrics": {
           "rpm": round(rpm, 2),
           "vibration": round(vibration, 2),
           "temperature": round(temperature, 2)
       }
    }
    
    # Fixed json.dump to json.dumps
    client.publish("digital_twin/test/motor1", json.dumps(payload))
    print(f"Broadcasted Factory Payload : \n{json.dumps(payload, indent=2)}\n")
    
    time.sleep(2)