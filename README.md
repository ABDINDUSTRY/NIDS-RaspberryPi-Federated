# 🛡️Network Intrusion Detection System on edge (Raspberry Pi)

## 📌 Overview
This project implements a Network Intrusion Detection System (NIDS) designed for Edge computing, specifically deployed on a Raspberry Pi 4. It leverages a two-level machine learning pipeline to analyze network traffic in real-time and identify modern cyber threats using the UNSW-NB15 dataset.

The system also integrates **Federated Learning** (via the Flower framework) to enable collaborative model training across multiple IDS nodes while ensuring raw data privacy.

<img width="2056" height="1154" alt="image" src="https://github.com/user-attachments/assets/76e642eb-a7f0-435c-88e7-af9ab3f59bca" />

## ✨ Key Features
* **Two-Level Cascade Architecture:** 
  * *Level 1 (Binary):* A lightweight Random Forest model filters normal traffic from malicious flows.
  * *Level 2 (Multi-class):* An XGBoost model classifies the detected attacks into 9 distinct categories (DoS, Fuzzers, Exploits, etc.).
* **Edge Deployment:** Fully optimized to run on resource-constrained hardware (Raspberry Pi 4) using TCP Sockets.
* **Privacy-Preserving AI:** Uses Federated Learning (`FedAvg` strategy) to improve detection capabilities without centralizing sensitive network logs.

## 🛠️ Tech Stack
* **Language:** Python 3
* **Machine Learning:** Scikit-Learn, XGBoost, Imbalanced-learn (SMOTETomek)
* **Federated Learning:** Flower (`flwr`)
* **Deployment:** TCP Sockets, Bash, Raspberry Pi OS (64-bit)

## 🚀 Installation & Setup

1. Clone the repository:
   ```bash
   git clone [https://github.com/ABDINDUSTRY/NIDS-RaspberryPi-Federated.git](https://github.com/ABDINDUSTRY/NIDS-RaspberryPi-Federated.git)
   cd NIDS-RaspberryPi-Federated
   ```

2. Run the setup script to install system dependencies and set up the Python virtual environment:

```bash
bash scripts/install_deps_for_raspberry.sh
```



## 💻 Usage

**1. Start the IDS Server (on Raspberry Pi)**
Run the cascade NIDS which listens on TCP port 5000:

```bash
bash scripts/start_ids.sh

```

**2. Start the Traffic Simulator (on Client Machine)**
Inject realistic network flows from the UNSW-NB15 test set:

```bash
bash scripts/start_client.sh

```

## 🎥 Demonstration & Documentation
* **Demonstration Videos:** Watch the system in action in the [`docs_and_media/`](docs_and_media/) folder (`ids_cascade.mp4` and `IDS_federated.mp4`).
* **Project Report:** For a deep dive into the architecture, dataset analysis, and Federated Learning implementation, you can read or download the [Project Report (PDF)](docs_and_media/PRES2026_Project_7_Fittipaldi_Flandenmuller_IDS_system.pdf)
## 👨‍💻 Author

* **Abdoul-Hakim SACKO** - *M1 Network, Cybersecurity & Cloud Architecture (Sorbonne Université)* - [LinkedIn Profile](www.linkedin.com/in/abdoul-hakim-sacko)
