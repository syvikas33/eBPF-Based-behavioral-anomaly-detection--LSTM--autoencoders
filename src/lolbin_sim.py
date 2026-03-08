import os
import time

print("\n[!] =========================================")
print("[!] THREAT CLASS: LIVING OFF THE LAND (LOLBins)")
print("[!] PROFILE: NATIVE BINARY ABUSE & EXFILTRATION")
print("[!] =========================================\n")

print("[*] Simulating malicious use of native system tools (find, tar, curl)...")
print("[*] Watch the Sentinel EDR in Terminal 1...\n")

counter = 1

while True:
    print(f"[*] [Chain {counter}] Executing Recon: 'grep -r password /etc/'")
    for _ in range(5):
        try:
            fd = os.open("/etc/passwd", os.O_RDONLY)
            os.close(fd)
        except OSError:
            pass

    print(f"[*] [Chain {counter}] Executing Exfil: 'curl -X POST [Stolen_Data] -> C2'")
    for _ in range(15):
        try:
            os.execv("/usr/bin/curl_trigger_sim", ["-s"])
        except OSError:
            pass

    counter += 1
    time.sleep(0.1)
