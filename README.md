# VisionGuard 🛡️ — AI-Powered Safety Compliance System

![VisionGuard Logo](docs/images/logo.png)

VisionGuard is a state-of-the-art **IoT-integrated AI system** designed to monitor and enforce Personal Protective Equipment (PPE) compliance in industrial environments. By leveraging computer vision and real-time sensor data, VisionGuard ensures that workers are equipped with essential safety gear like helmets and vests before accessing restricted areas.

---

## 🌟 Key Features

- **Real-time PPE Detection**: Uses the Roboflow Inference API to detect hardhats, safety vests, and violations with high precision.
- **IoT Gate Control**: Automatically commands an ESP32-powered gate to open for compliant personnel and remain closed for violations.
- **Live Admin Dashboard**: A sleek, web-based interface for monitoring real-time events, analytics, and compliance rates.
- **Automated Logging**: All events, violations, and compliance statistics are synced to a Firebase Realtime Database.
- **Evidence Collection**: Saves snapshots of every detection/violation for audit trails.

---

## 🏗️ System Architecture

```mermaid
graph TD
    A[Webcam / IP Camera] -->|Video Feed| B(Python Backend)
    B -->|Inference Request| C{Roboflow AI}
    C -->|Detections| B
    B -->|Sync Data| D[(Firebase DB)]
    B -->|Commands| E[MQTT Broker]
    E -->|Gate Control| F[ESP32 / IoT Hardware]
    D -->|Real-time Updates| G[Web Dashboard]
    G -->|Manual Override| E
```

---

## 🛠️ Tech Stack

- **Computer Vision**: Python, OpenCV, Roboflow Inference SDK
- **Backend**: Python (Firebase Admin SDK, Paho MQTT)
- **IoT Firmware**: ESP32 (C++/Arduino)
- **Database**: Firebase Realtime Database
- **Frontend**: HTML5, Vanilla CSS3, JavaScript (ES6+), Chart.js
- **Communication**: MQTT Protocol (Mosquitto)

---

## 📄 Research Paper

This project is backed by a comprehensive research paper exploring the integration of IoT and AI for industrial safety.

- **Title**: *VisionGuard: An IoT-Integrated AI System for Real-time PPE Compliance Monitoring*
- **Location**: [`docs/RESEARCHPAPER_IOT.docx`](docs/RESEARCHPAPER_IOT.docx)

---

## 🚀 Getting Started

### Prerequisites

1.  **Python 3.8+**
2.  **Mosquitto MQTT Broker** (installed and running)
3.  **Firebase Project**: Add your `serviceAccountKey.json` to the `python/` directory.
4.  **Roboflow API Key**: Update the `ROBOFLOW_API_KEY` in `python/detect.py`.

### Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/supriyamulik/VisionGuard.git
    cd VisionGuard
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Start the MQTT Broker**:
    ```bash
    # On Windows (default path)
    cd "C:\Program Files\mosquitto"
    mosquitto -v -c mosquitto.conf
    ```

4.  **Run the detection system**:
    ```bash
    cd python
    python detect.py
    ```

5.  **Open the Dashboard**:
    Simply open `dashboard/index.html` in any modern web browser.

---

## 📂 Project Structure

```text
VisionGuard/
├── dashboard/          # Web-based Admin Dashboard
├── docs/               # Research paper and documentation images
├── esp32/              # Arduino firmware for IoT gate control
├── extra/              # Additional algorithms and extra files
├── python/             # Core AI detection logic and helpers
├── LICENSE             # MIT License
├── requirements.txt    # Python dependencies
└── README.md           # Project documentation
```

---

## 📜 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Supriya Mulik** - *Lead Developer & Researcher* - [GitHub Profile](https://github.com/supriyamulik)
