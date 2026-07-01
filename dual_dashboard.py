# dual_dashboard.py
from flask import Flask, render_template, jsonify
import threading
import time
import random
from datetime import datetime

app = Flask(__name__)

# ============================================
# SIMULATION DATA (GLOBAL VARIABLES)
# ============================================

# Attacker's view
attacker_log = []
attacker_actions = []
attacker_success = False
attacker_current_ip = "45.133.89.227"  # Starting IP
attacker_ip_history = []  # Track IP changes

# Victim's view
victim_alerts = []
victim_traffic = []
victim_blocked_ips = []
victim_damage_level = 0
victim_firewall_strength = 100

# Attack state
current_attack = None
attack_active = False
attack_stage = 0
attack_intensity = 1  # For DDoS vs DoS

# DDoS specific variables
bot_network = []  # List of bot IPs
active_bots = 0
total_bots = 0
blocked_bots = 0

# Fake network (victim side)
victim_network = [
    {"name": "Web Server", "ip": "10.0.0.10", "status": "online", "critical": True, "services": "HTTP/HTTPS"},
    {"name": "Database", "ip": "10.0.0.20", "status": "online", "critical": True, "services": "MySQL"},
    {"name": "Mail Server", "ip": "10.0.0.30", "status": "online", "critical": True, "services": "SMTP/IMAP"},
    {"name": "DNS Server", "ip": "10.0.0.5", "status": "online", "critical": True, "services": "DNS"},
    {"name": "Employee PC-1", "ip": "10.0.0.101", "status": "online", "critical": False, "user": "john.doe"},
    {"name": "Employee PC-2", "ip": "10.0.0.102", "status": "online", "critical": False, "user": "jane.smith"},
    {"name": "Firewall", "ip": "10.0.0.1", "status": "online", "critical": True, "model": "Palo Alto"},
]

# Attacker tools with descriptions
attacker_tools = {
    "port_scan": {
        "name": "Nmap Port Scanner",
        "desc": "Reconnaissance - Finding open ports",
        "icon": "🔍",
        "intensity": 1
    },
    "brute_force": {
        "name": "Hydra Password Cracker",
        "desc": "Credential stuffing - Trying passwords",
        "icon": "🔑", 
        "intensity": 2
    },
    "dos": {
        "name": "LOIC (DoS Tool)",
        "desc": "Single system Denial of Service",
        "icon": "💥",
        "intensity": 3
    },
    "ddos": {
        "name": "💀 BOTNET ATTACK",
        "desc": "1000+ infected systems attacking!",
        "icon": "💀",
        "intensity": 5
    }
}

# Fake VPN/Proxy list (for IP switching)
proxy_list = [
    "185.165.29.101",
    "103.152.152.0",
    "45.155.205.233", 
    "5.188.206.0",
    "149.28.0.0",
    "193.201.9.0"
]

def simulation_loop():
    """Run the dual-side simulation"""
    global attack_active, current_attack, attack_stage
    global victim_damage_level, attacker_success
    global victim_traffic, victim_alerts, victim_blocked_ips
    global attacker_log, attacker_actions, attacker_current_ip
    global attack_intensity, victim_firewall_strength
    global bot_network, active_bots, total_bots, blocked_bots
    
    while True:
        time.sleep(2)
        
        # ============================================
        # VICTIM SIDE - Normal traffic
        # ============================================
        if not attack_active:
            # Normal victim traffic
            for _ in range(random.randint(3, 6)):
                src = random.choice(victim_network)
                dst = random.choice([d for d in victim_network if d != src])
                victim_traffic.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "src": src["name"],
                    "dst": dst["name"],
                    "protocol": random.choice(["HTTPS", "DNS", "SMB", "SSH", "SMTP"]),
                    "status": "normal",
                    "bytes": f"{random.randint(100, 5000)}KB"
                })
            
            # Gradual firewall recovery
            if victim_firewall_strength < 100:
                victim_firewall_strength = min(100, victim_firewall_strength + 2)
            
            # Reset bot network when idle
            bot_network = []
            active_bots = 0
            total_bots = 0
            blocked_bots = 0
            
        # ============================================
        # ATTACK ACTIVE - BOTH SIDES UPDATE
        # ============================================
        if attack_active and current_attack:
            attack_stage += 1
            
            # Get attack tool info
            tool_info = attacker_tools.get(current_attack, {"name": "Unknown", "icon": "⚠️", "intensity": 1})
            attack_intensity = tool_info["intensity"]
            
            # ========== DDoS BOT NETWORK SIMULATION ==========
            if current_attack == "ddos":
                # Initialize bot network if starting new attack
                if not bot_network:
                    total_bots = random.randint(800, 2500)
                    active_bots = total_bots
                    blocked_bots = 0
                    # Generate bot IPs (simplified - just for display)
                    bot_network = [f"10.0.{random.randint(100,200)}.{random.randint(1,254)}" for _ in range(20)]
                    
                    attacker_actions.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "action": f"🤖 BOTNET ACTIVATED: {total_bots} bots ready to attack!",
                        "status": "success",
                        "icon": "🤖"
                    })
                
                # Check if command & control IP is blocked
                if attacker_current_ip in victim_blocked_ips:
                    old_ip = attacker_current_ip
                    # Switch to new C2 IP
                    available_ips = [ip for ip in proxy_list if ip not in victim_blocked_ips]
                    if available_ips:
                        attacker_current_ip = random.choice(available_ips)
                    else:
                        attacker_current_ip = f"45.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}"
                    
                    attacker_actions.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "action": f"🔄 Command & Control IP {old_ip} blocked! Switching to {attacker_current_ip}",
                        "status": "warning",
                        "icon": "🔄"
                    })
                
                # Some bots get blocked, but attack continues
                if active_bots > 0:
                    newly_blocked = random.randint(5, 30)  # Block 5-30 bots per cycle
                    newly_blocked = min(newly_blocked, active_bots)
                    active_bots -= newly_blocked
                    blocked_bots += newly_blocked
                    
                    # Add some bot IPs to blocked list
                    if bot_network:
                        block_sample = random.sample(bot_network, min(2, len(bot_network)))
                        for bot_ip in block_sample:
                            if bot_ip not in victim_blocked_ips:
                                victim_blocked_ips.append(bot_ip)
                    
                    attacker_actions.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "action": f"⚠️ {newly_blocked} bots blocked! {active_bots} bots still attacking",
                        "status": "warning",
                        "icon": "⚠️"
                    })
            
            # Pick a target (critical servers for intense attacks)
            if attack_intensity >= 3:
                target = random.choice([d for d in victim_network if d["critical"]])
            else:
                target = random.choice(victim_network)
            
            # ========== ATTACKER SIDE ACTIONS ==========
            if attack_stage == 1:
                attacker_actions.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "action": f"{tool_info['icon']} Selected {tool_info['name']}",
                    "status": "preparing",
                    "icon": "🔧"
                })
            elif attack_stage == 2:
                attacker_actions.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "action": f"🎯 Targeting {target['name']} ({target['ip']})",
                    "status": "scanning",
                    "icon": "🎯"
                })
            elif attack_stage >= 3:
                if current_attack == "port_scan":
                    ports = random.sample([21,22,80,443,445,3389,1433,3306], 4)
                    attacker_actions.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "action": f"✅ Open ports on {target['name']}: {', '.join(map(str, ports))}",
                        "status": "success",
                        "icon": "🔍"
                    })
                    
                elif current_attack == "brute_force":
                    if random.random() > 0.7:
                        attacker_actions.append({
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "action": f"🔓 PASSWORD CRACKED! Access to {target['name']}",
                            "status": "success",
                            "icon": "🔓"
                        })
                        attacker_success = True
                        victim_damage_level = min(100, victim_damage_level + 25)
                    else:
                        attacker_actions.append({
                            "time": datetime.now().strftime("%H:%M:%S"),
                            "action": f"⏳ Brute force in progress... (60% complete)",
                            "status": "attacking",
                            "icon": "⏳"
                        })
                        
                elif current_attack == "dos":
                    attacker_actions.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "action": f"💥 DoS Attack - Single source flooding {target['name']}",
                        "status": "attacking",
                        "icon": "💥"
                    })
                    
                elif current_attack == "ddos":
                    attacker_actions.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "action": f"💀 DDoS ATTACK - {active_bots} bots flooding {target['name']}",
                        "status": "critical",
                        "icon": "💀"
                    })
            
            # Attacker's log
            log_entry = {
                "time": datetime.now().strftime("%H:%M:%S"),
                "target": target['name'],
                "tool": tool_info['name'],
                "ip": attacker_current_ip,
                "status": "executing"
            }
            if current_attack == "ddos":
                log_entry["bots"] = f"{active_bots}/{total_bots}"
            attacker_log.append(log_entry)
            
            # ========== VICTIM SIDE ==========
            
            # Calculate damage based on attack type and bot count
            if current_attack == "ddos":
                # DDoS damage based on active bots
                if active_bots > 0:
                    damage_factor = active_bots / 100  # More bots = more damage
                    damage_increase = int(damage_factor * random.randint(2, 5))
                    victim_damage_level = min(100, victim_damage_level + damage_increase)
                    
                    # Firewall takes massive damage from DDoS
                    victim_firewall_strength = max(0, victim_firewall_strength - random.randint(3, 8))
                    
                    # System alerts about ongoing DDoS
                    victim_alerts.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "level": "critical",
                        "title": "🚨 DDoS ATTACK IN PROGRESS",
                        "message": f"{active_bots} bots still attacking! {blocked_bots} blocked so far",
                        "icon": "💀"
                    })
            else:
                damage_increase = attack_intensity * random.randint(3, 8)
                victim_damage_level = min(100, victim_damage_level + damage_increase)
                victim_firewall_strength = max(0, victim_firewall_strength - (attack_intensity * 2))
            
            # Generate attack traffic
            if current_attack == "ddos" and active_bots > 0:
                # Multiple sources for DDoS
                num_traffic = min(8, active_bots // 100 + 2)
                for i in range(num_traffic):
                    bot_ip = random.choice(bot_network) if bot_network else f"10.0.{random.randint(1,254)}.{random.randint(1,254)}"
                    victim_traffic.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "src": f"BOT{i+1} ({bot_ip})",
                        "dst": target["name"],
                        "protocol": "DDoS",
                        "status": "attack",
                        "bytes": f"{random.randint(10000, 100000)}KB"
                    })
            elif current_attack == "dos":
                # Single source for DoS
                for _ in range(3):
                    victim_traffic.append({
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "src": f"ATTACKER ({attacker_current_ip})",
                        "dst": target["name"],
                        "protocol": "DoS",
                        "status": "attack",
                        "bytes": f"{random.randint(5000, 20000)}KB"
                    })
            
            # Attack-specific alerts
            if current_attack != "ddos":  # DDoS alerts already added above
                alert_configs = {
                    "port_scan": {"level": "medium", "msg": f"Port scan detected from {attacker_current_ip}", "icon": "🔍"},
                    "brute_force": {"level": "high", "msg": f"Multiple failed logins - Brute force from {attacker_current_ip}", "icon": "🔑"},
                    "dos": {"level": "critical", "msg": f"DoS attack detected! Single source flooding", "icon": "💥"}
                }
                
                alert = alert_configs.get(current_attack, {"level": "medium", "msg": "Attack detected", "icon": "⚠️"})
                
                victim_alerts.append({
                    "time": datetime.now().strftime("%H:%M:%S"),
                    "level": alert["level"],
                    "title": f"{current_attack.upper()} ATTACK DETECTED",
                    "message": alert["msg"],
                    "icon": alert["icon"],
                    "target": target["name"]
                })
        
        # Keep logs manageable
        if len(attacker_actions) > 25:
            attacker_actions = attacker_actions[-25:]
        if len(victim_alerts) > 20:
            victim_alerts = victim_alerts[-20:]
        if len(victim_traffic) > 40:
            victim_traffic = victim_traffic[-40:]

# Start simulation
thread = threading.Thread(target=simulation_loop)
thread.daemon = True
thread.start()

@app.route('/')
def index():
    return render_template('dual_dashboard.html')

@app.route('/api/attack/<attack_type>')
def start_attack(attack_type):
    global attack_active, current_attack, attack_stage, victim_damage_level, attacker_success
    global bot_network, active_bots, total_bots, blocked_bots
    attack_active = True
    current_attack = attack_type
    attack_stage = 0
    victim_damage_level = 0
    attacker_success = False
    # Reset DDoS variables for new attack
    bot_network = []
    active_bots = 0
    total_bots = 0
    blocked_bots = 0
    return jsonify({"status": "started", "type": attack_type})

@app.route('/api/stop')
def stop_attack():
    global attack_active, current_attack
    attack_active = False
    current_attack = None
    return jsonify({"status": "stopped"})

@app.route('/api/block/<ip>')
def manual_block(ip):
    global victim_blocked_ips
    if ip not in victim_blocked_ips:
        victim_blocked_ips.append(ip)
    return jsonify({"status": "blocked"})

@app.route('/api/data')
def get_data():
    global active_bots, total_bots, blocked_bots
    
    return jsonify({
        "attacker": {
            "log": attacker_log[-15:],
            "actions": attacker_actions[-15:],
            "tool": attacker_tools.get(current_attack, {"name": "Idle", "icon": "💤"}),
            "active": attack_active,
            "attack": current_attack,
            "success": attacker_success,
            "current_ip": attacker_current_ip,
            "ip_history": attacker_ip_history[-3:],
            "bot_stats": {
                "active": active_bots,
                "total": total_bots,
                "blocked": blocked_bots
            } if current_attack == "ddos" else None
        },
        "victim": {
            "traffic": victim_traffic[-20:],
            "alerts": victim_alerts[-15:],
            "blocked_ips": victim_blocked_ips,
            "damage": victim_damage_level,
            "firewall": victim_firewall_strength,
            "network": victim_network,
            "under_attack": attack_active
        }
    })

if __name__ == '__main__':
    print("="*70)
    print("🔴 DUAL-SIDED CYBER ATTACK SIMULATOR")
    print("="*70)
    print("🌐 http://localhost:5000")
    print("🎮 You are the ATTACKER (left side)")
    print("🛡️ Watch VICTIM react (right side)")
    print("="*70)
    print("🔥 DoS: Single system attack - Stops when IP blocked")
    print("💀 DDoS: Botnet attack - Continues even after blocking IPs")
    print("🤖 DDoS bots get blocked gradually - Attack weakens over time")
    print("="*70)
    app.run(debug=True, port=5000)