#  Simple Industrial Digital Twin

A lightweight, event-driven Industrial IoT simulation built in Python. A virtual motor streams real-time physics telemetry over MQTT into an InfluxDB time-series database, where an autonomous controller monitors for anomalies and triggers an emergency shutdown when a fault is detected.

---

## Architecture & Tech Stack

| Layer | Technology |
|---|---|
|  Edge Device | Python (Physics Simulation) |
|  Message Broker | Eclipse Mosquitto / HiveMQ (MQTT) |
|  Data Lake | InfluxDB (Time-Series Database) |
|  Analytics | Python, Math (Standard Deviation / Z-Scores) |
|  Observability | InfluxDB UI, Flux querying language |
