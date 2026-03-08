import os
import time
import signal
import sys
import hashlib
import socket

def edr_intervention(signum, frame):
    print("\n[FATAL ERROR] CONNECTION TO MINING POOL SEVERED!")
    print("[!] CHRONO-SENTINEL EDR INTERVENTION DETECTED.")
    print("[!] CRYPTOGRAPHIC HASHING THREADS PURGED FROM MEMORY.")
    sys.exit(1)

signal.signal(signal.SIGTERM, edr_intervention)

print("\n[!] =========================================")
print("[!] THREAT CLASS: CRYPTOJACKING (Monero/XMRig variant)")
print("[!] ESTABLISHING STRATUM CONNECTION TO POOL...")
print("[!] =========================================\n")

# Fake Stratum Network Connection (Generates socket/connect syscalls for the judges)
def connect_to_pool():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1)
        # Attempting to connect to a public DNS just to generate the syscall signature
        s.connect(("8.8.8.8", 53)) 
        s.sendall(b'{"method": "login", "params": {"login": "xmr_wallet"}}')
        s.close()
    except:
        pass

os.makedirs("/tmp/.hidden_miner", exist_ok=True)
lock_file = "/tmp/.hidden_miner/worker.lock"

try:
    print("[*] CPU Hashing Threads Allocated. Mining started at 100% utilization.")
    counter = 0
    while True:
        # 1. Network Beacon (Realistic Miner Behavior)
        if counter % 50 == 0:
            connect_to_pool()

        # 2. Persistence / Hiding (The Tripwire for your AI)
        with open(lock_file, "w") as f:
            f.write(f"active_hash_rate_{counter}")
        os.chmod(lock_file, 0o700) 
        
        # 3. Real Cryptographic Workload (Burns CPU)
        data_chunk = os.urandom(1024)
        for _ in range(100):
            hashlib.sha256(data_chunk).hexdigest()
            
        counter += 1
        time.sleep(0.01)

except KeyboardInterrupt:
    print("\n[-] Miner Simulator stopped.")
