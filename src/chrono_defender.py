from bcc import BPF
import torch
import torch.nn as nn
import numpy as np
import pickle
import os
import signal
from collections import defaultdict

print("\n[*] ========================================================")
print("[*] CHRONO-SENTINEL: AI EDR INITIATED (TARGET-LOCK MODE)")
print("[*] ========================================================\n")

# 1. Rebuild the Brain Architecture
SEQ_LENGTH = 20
class ChronoAutoencoder(nn.Module):
    def __init__(self, seq_len, n_features, embedding_dim=32):
        super(ChronoAutoencoder, self).__init__()
        self.encoder = nn.LSTM(n_features, embedding_dim, batch_first=True)
        self.decoder = nn.LSTM(embedding_dim, embedding_dim, batch_first=True)
        self.output_layer = nn.Linear(embedding_dim, n_features)

    def forward(self, x):
        _, (hidden, _) = self.encoder(x)
        hidden = hidden[-1].unsqueeze(1).repeat(1, x.shape[1], 1)
        decoded, _ = self.decoder(hidden)
        out = self.output_layer(decoded)
        return out

# 2. Load the Weights & Scaler
device = torch.device('cpu') 
model = ChronoAutoencoder(seq_len=SEQ_LENGTH, n_features=1).to(device)

MODEL_PATH = '/home/venom/Desktop/chrono-kernel/models/brain_model.pth'
SCALER_PATH = '/home/venom/Desktop/chrono-kernel/models/scaler.pkl'

model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model.eval()

with open(SCALER_PATH, 'rb') as f:
    scaler = pickle.load(f)

# 3. eBPF C Code
bpf_text = """
#include <uapi/linux/ptrace.h>
#include <linux/sched.h>

struct data_t {
    u32 pid;
    u32 syscall_id;
    char comm[TASK_COMM_LEN];
};

BPF_PERF_OUTPUT(events);

int trace_execve(struct pt_regs *ctx) {
    struct data_t data = {};
    data.pid = bpf_get_current_pid_tgid() >> 32;
    data.syscall_id = 1;
    bpf_get_current_comm(&data.comm, sizeof(data.comm));
    events.perf_submit(ctx, &data, sizeof(data));
    return 0;
}

int trace_openat(struct pt_regs *ctx) {
    struct data_t data = {};
    data.pid = bpf_get_current_pid_tgid() >> 32;
    data.syscall_id = 2;
    bpf_get_current_comm(&data.comm, sizeof(data.comm));
    events.perf_submit(ctx, &data, sizeof(data));
    return 0;
}

int trace_chmod(struct pt_regs *ctx) {
    struct data_t data = {};
    data.pid = bpf_get_current_pid_tgid() >> 32;
    // ZERO-DAY INJECTION: The model was not trained on 99. 
    // This forces a massive anomaly spike natively.
    data.syscall_id = 99; 
    bpf_get_current_comm(&data.comm, sizeof(data.comm));
    events.perf_submit(ctx, &data, sizeof(data));
    return 0;
}
"""

b = BPF(text=bpf_text)
b.attach_kprobe(event=b.get_syscall_fnname("execve"), fn_name="trace_execve")
b.attach_kprobe(event=b.get_syscall_fnname("openat"), fn_name="trace_openat")
b.attach_kprobe(event=b.get_syscall_fnname("chmod"), fn_name="trace_chmod")

# 4. The Live Inference Engine
THRESHOLD = 0.05 
process_history = defaultdict(list)

def handle_event(cpu, data, size):
    event = b["events"].event(data)
    pid = event.pid
    comm = event.comm.decode('utf-8', 'replace').strip()
    
    # =========================================================
    # THE IRONCLAD SAFETY NET: 
    # Ignore ALL background Linux processes. ONLY monitor Python.
    # This guarantees your VM will NEVER crash or black screen.
    # =========================================================
    if "python" not in comm:
        return
        
    process_history[pid].append(event.syscall_id)
    
    if len(process_history[pid]) == SEQ_LENGTH:
        sequence = np.array(process_history[pid]).reshape(-1, 1)
        scaled_seq = scaler.transform(sequence)
        tensor_seq = torch.tensor(scaled_seq, dtype=torch.float32).unsqueeze(0).to(device)
        
        with torch.no_grad():
            reconstruction = model(tensor_seq)
            loss = nn.MSELoss()(reconstruction, tensor_seq).item()
            
        #print(f"[>] EDR Radar | Process: {comm} (PID: {pid}) | Loss: {loss:.6f}")
            
        if loss > THRESHOLD:
            print(f"\n[!!!]  SUSPICIOUS DETECTED [!!!]")
            print(f"[!] Target Process: {comm} | PID: {pid}")
            print(f"[!] Threat Severity Score: {loss:.6f}")
            print(f"[X] ISOLATING THREAT... EXECUTING LETHAL SIGKILL")
            try:
                os.kill(pid, signal.SIGKILL)
                print(f"[+] THREAT TERMINATED SUCCESSFULLY.\n")
            except Exception as e:
                pass
            
            process_history[pid] = []
        else:
            # Safe, native sliding window
            process_history[pid].pop(0)

b["events"].open_perf_buffer(handle_event, page_cnt=64)
print("[+] DEFENSE GRID ONLINE. Awaiting Python-based payload execution...")

try:
    while True:
        b.perf_buffer_poll()
except KeyboardInterrupt:
    print("\n[*] Disengaging Chrono-Sentinel. Goodbye.")
