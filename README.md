# 🔴 VS 🟢 Cyber Attack Simulator

A real-time cybersecurity simulation showing attacks from **both perspectives** – Attacker (RED) and Victim (GREEN).  
**You play as the hacker** and watch the victim's network react in real-time.

---

## 🛠️ Technologies Used

| Language | Purpose |
|----------|---------|
| **Python** | Backend simulation logic |
| **Flask** | Web server |
| **HTML** | Page structure |
| **CSS** | Styling & animations |
| **JavaScript** | Real‑time updates |

---

## 🎮 Attack Types

| Attack | Description | Intensity |
|--------|-------------|-----------|
| **Port Scan** | Finds open ports (reconnaissance) | Low |
| **Brute Force** | Tries passwords repeatedly | Medium |
| **DoS** | Single system flooding | High |
| **DDoS** | 1000+ botnet flooding | Very High |

---

## 📊 Features

- Real‑time updates every 2 seconds  
- Attack progress bar (0–100%)  
- System damage tracking  
- Firewall strength monitor  
- DDoS bot simulation (active/total/blocked)  
- Automatic IP switching when blocked  

---

## 🚀 How to Run

```bash
# 1. Clone the repository
git clone https://github.com/TASEEFA-F/cyber-defense.git
cd cyber-defense

# 2. Create virtual environment
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python dual_dashboard.py

# 5. Open your browser to:
http://localhost:5000
