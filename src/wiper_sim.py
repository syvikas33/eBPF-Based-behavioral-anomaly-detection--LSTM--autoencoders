










import os
import time
import signal
import sys
import subprocess

def edr_intervention(signum, frame):
    print("\n[FATAL ERROR] KERNEL CONNECTION SEVERED!")
    print("[!] CHRONO-SENTINEL INTERVENTION DETECTED.")
    print("[!] WIPER THREADS PURGED. MASTER BOOT RECORD SECURED.")
    sys.exit(1)

signal.signal(signal.SIGTERM, edr_intervention)

print("\n[!] =========================================")
print("[!] THREAT CLASS: DESTRUCTIVE DATA WIPER")
print("[!] BEHAVIORAL PROFILE: HERMETIC-WIPER")
print("[!] =========================================\n")

os.makedirs("/tmp/wiper_target/docs", exist_ok=True)
print("[*] Stage 1: Disabling Shadow Copies & Corrupting Data...")

try:
    counter = 0
    while True:
        target_file = f"/tmp/wiper_target/docs/financial_data_{counter}.enc"
        
        # 1. System Destruction Commands (execve syscalls)
        if counter % 10 == 0:
            subprocess.run(["echo", "vssadmin delete shadows /all /quiet"], shell=True, stdout=subprocess.DEVNULL)
        
        # 2. Cryptographic Overwrite (openat syscalls)
        # Using urandom is how real wipers permanently destroy files
        with open(target_file, "wb") as f:
            f.write(os.urandom(4096)) 
            
        # 3. Access Denial (fchmodat syscalls - The Tripwire)
        os.chmod(target_file, 0o000)
        
        counter += 1
        time.sleep(0.02) 

except KeyboardInterrupt:
    print("\n[-] Wiper simulation aborted manually.")
