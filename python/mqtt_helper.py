import paho.mqtt.client as mqtt
import json
import time

BROKER = "localhost"
PORT = 1883
COMMAND_TOPIC = "visionguard/command"
STATUS_TOPIC = "visionguard/status"
SENSOR_TOPIC = "visionguard/sensor"

client = mqtt.Client()
person_present = False
gate_open = False

def on_connect(c, userdata, flags, rc):
    if rc == 0:
        print("MQTT connected")
        c.subscribe(STATUS_TOPIC)
        c.subscribe(SENSOR_TOPIC)

def on_message(c, userdata, msg):
    global person_present, gate_open
    try:
        data = json.loads(msg.payload.decode())
        if msg.topic == SENSOR_TOPIC:
            person_present = data.get("person_present", False)
            gate_open = data.get("gate_open", False)
    except:
        pass

def init_mqtt():
    try:
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect(BROKER, PORT, 60)
        client.loop_start()
        time.sleep(1)
        print("MQTT initialized")
        return True
    except Exception as e:
        print(f"MQTT error: {e}")
        return False

def send_command(command):
    payload = json.dumps({"command": command})
    client.publish(COMMAND_TOPIC, payload)
    print(f"Sent: {command}")

def is_person_present():
    return person_present

def stop():
    client.loop_stop()