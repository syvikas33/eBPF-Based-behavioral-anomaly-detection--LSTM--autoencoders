#!/usr/bin/env python3

import os
import csv
from bcc import BPF

bpf_text = """
#include <uapi/linux/ptrace.h>
#include <linux/sched.h>

struct data_t {
    u64 ts;
    u32 pid;
    u32 uid;
    u32 syscall_id;
    char comm[TASK_COMM_LEN];
};

BPF_PERF_OUTPUT(events);

TRACEPOINT_PROBE(syscalls, sys_enter_execve) {
    struct data_t data = {};
    data.ts = bpf_ktime_get_ns();
    data.pid = bpf_get_current_pid_tgid() >> 32;
    data.uid = bpf_get_current_uid_gid() & 0xFFFFFFFF;
    data.syscall_id = 1;
    bpf_get_current_comm(&data.comm, sizeof(data.comm));
    events.perf_submit(args, &data, sizeof(data));
    return 0;
}

TRACEPOINT_PROBE(syscalls, sys_enter_openat) {
    struct data_t data = {};
    data.ts = bpf_ktime_get_ns();
    data.pid = bpf_get_current_pid_tgid() >> 32;
    data.uid = bpf_get_current_uid_gid() & 0xFFFFFFFF;
    data.syscall_id = 2;
    bpf_get_current_comm(&data.comm, sizeof(data.comm));
    events.perf_submit(args, &data, sizeof(data));
    return 0;
}
"""

os.makedirs("data", exist_ok=True)

csv_path = "data/training_data.csv"
csv_file = open(csv_path, "a", newline="")
csv_writer = csv.writer(csv_file)

if os.path.getsize(csv_path) == 0:
    csv_writer.writerow(["timestamp", "pid", "uid", "comm", "syscall_id"])
    csv_file.flush()

bpf = BPF(text=bpf_text)

def print_event(cpu, data, size):
    event = bpf["events"].event(data)
    comm = event.comm.decode("utf-8", errors="replace")
    csv_writer.writerow([
        event.ts,
        event.pid,
        event.uid,
        comm,
        event.syscall_id
    ])
    csv_file.flush()

bpf["events"].open_perf_buffer(print_event)

try:
    while True:
        bpf.perf_buffer_poll()
except KeyboardInterrupt:
    csv_file.close()
