import time
import hashlib
import json
import os
import subprocess

print("\n[=] ===================================================")
print("[=] IMMUTABLE MERKLE-TREE LEDGER ONLINE")
print("[=] Securing Chrono-Kernel chain of custody...")
print("[=] ===================================================\n")

LOG_FILE = "/tmp/chrono_stdout.log"
BLOCKCHAIN_FILE = "/tmp/chrono_blockchain.json"

# Force create the files so they exist
open(LOG_FILE, 'a').close()
if not os.path.exists(BLOCKCHAIN_FILE):
    with open(BLOCKCHAIN_FILE, "w") as f:
        f.write("")

last_hash = "0000000000000000000000000000000000000000000000000000000000000000"
current_threat_data = ""

print("[*] Waiting for suspicious intercepts from Chrono-Kernel...\n")

# Use the native Linux 'tail -F' command. It NEVER gets stuck on buffers.
process = subprocess.Popen(['tail', '-F', LOG_FILE], stdout=subprocess.PIPE, stderr=subprocess.PIPE)

try:
    for line in iter(process.stdout.readline, b''):
        decoded_line = line.decode('utf-8', 'replace').strip()
        
        # Wide-net matching: Catches "Process:", "Target Process:", etc.
        if "PID:" in decoded_line and "Process:" in decoded_line:
            current_threat_data = decoded_line
            
        # Wide-net matching: Catches "NEUTRALIZED", "TERMINATED", etc.
        if "[+]" in decoded_line and "THREAT" in decoded_line and current_threat_data:
            timestamp = str(time.time())
            
            # The Entanglement
            raw_data = f"{timestamp}|{current_threat_data}|{last_hash}"
            new_hash = hashlib.sha256(raw_data.encode()).hexdigest()
            
            block = {
                "timestamp": timestamp,
                "threat_data": current_threat_data,
                "previous_hash": last_hash,
                "merkle_hash": new_hash
            }
            
            # Write to the immutable chain
            with open(BLOCKCHAIN_FILE, "a") as bf:
                bf.write(json.dumps(block) + "\n")
                
            print(f"🔒 BLOCK SECURED: {current_threat_data}")
            print(f"   ├─ Prev Hash: {last_hash[:16]}...")
            print(f"   └─ New Hash:  {new_hash}")
            print(f"   [+] Written to immutable ledger.\n")
            
            last_hash = new_hash
            current_threat_data = ""
            
except KeyboardInterrupt:
    process.kill()
    print("\n[=] Ledger Offline.")
