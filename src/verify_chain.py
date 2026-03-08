import json
import hashlib

BLOCKCHAIN_FILE = "/tmp/chrono_blockchain.json"
last_hash = "0000000000000000000000000000000000000000000000000000000000000000"
line_num = 1
tampered = False

print("\n[*] INITIATING CRYPTOGRAPHIC AUDIT OF CHRONO-KERNEL LEDGER...\n")

try:
    with open(BLOCKCHAIN_FILE, "r") as f:
        for line in f:
            if not line.strip(): continue
            block = json.loads(line.strip())
            
            # Rebuild the exact string to test the math
            raw_data = f"{block['timestamp']}|{block['threat_data']}|{block['previous_hash']}"
            expected_hash = hashlib.sha256(raw_data.encode()).hexdigest()
            
            # Check 1: Did someone mess with the chain order?
            if block['previous_hash'] != last_hash:
                print(f"[❌] CRITICAL ERROR AT BLOCK {line_num}: Previous Hash Mismatch!")
                tampered = True
                break
                
            # Check 2: Did someone alter the data inside the block?
            if block['merkle_hash'] != expected_hash:
                print(f"[❌] TAMPERING DETECTED AT BLOCK {line_num}: Cryptographic Signature Invalid!")
                print(f"     Data was altered after the block was secured.")
                tampered = True
                break
            
            print(f"[✅] Block {line_num} Valid: {block['merkle_hash'][:16]}...")
            last_hash = block['merkle_hash']
            line_num += 1

    if not tampered:
        print("\n[+] AUDIT COMPLETE: Chain of custody is 100% intact and cryptographically secure.")
        
except FileNotFoundError:
    print("[-] No blockchain file found. Kill some malware first!")
