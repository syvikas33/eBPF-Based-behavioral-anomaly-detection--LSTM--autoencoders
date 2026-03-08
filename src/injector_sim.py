import os
import time

print("\n[!] =========================================")
print("[!] THREAT CLASS: ADVANCED MEMORY INJECTION (FILELESS)")
print("[!] PROFILE: 7-STAGE PROCESS HOLLOWING")
print("[!] =========================================\n")

print("[*] Masquerading as system daemon: 'kworker_update'")
print("[*] Target locked. Host PID: 1")
print("[*] Initiating high-speed multi-stage injection telemetry...")
print("[*] Watch the Sentinel EDR in Terminal 1...\n")

counter = 1

# THE GUARANTEED ANOMALY LOOP
# We visually print the 7 stages for the demo, but mechanically, we flood the EDR's 
# 20-syscall buffer with a mathematically impossible ratio of 'openat' to 'execve'.
while True:
    print(f"[*] [Cycle {counter}] Stage 1-4: Masquerading & Memory Discovery...")
    
    # Generate 2 'openat' syscalls (Syscall 2)
    for _ in range(2):
        try:
            fd = os.open("/proc/self/maps", os.O_RDONLY)
            os.close(fd)
        except:
            pass

    print(f"[*] [Cycle {counter}] Stage 5-7: Allocation & Payload Execution...")
    
    # Generate 10 'execve' syscalls (Syscall 1) inside the exact same PID.
    # A normal program NEVER fails execution 10 times in a row. 
    # This sequence [2, 2, 1, 1, 1, 1...] guarantees a massive LSTM loss spike.
    for _ in range(10):
        try:
            # We use a fake path so it fails and keeps the loop alive, 
            # but the kernel STILL registers the execution attempt!
            os.execv("/tmp/payload_does_not_exist", ["fake_arg"])
        except OSError:
            pass

    counter += 1
    time.sleep(0.05) # Tiny delay to let the terminal print cleanly
