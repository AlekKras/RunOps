#!/usr/bin/env python3
"""
Entropy Guard.

Detects high-entropy strings in file contents or filenames.
High entropy often indicates encrypted data, compressed data, or random keys
used for exfiltration.

Usage:
    python3 defender/entropy_guard.py <file_or_string> [options]

Method:
    Calculates Shannon Entropy (bits per symbol).
    - Text (English/Code): 3.5 - 5.0
    - Hex String (Random): ~4.0 (for hex charset size 16) -> actually depends on implementation.
    - Encrypted/Compressed (Binary): 7.5 - 8.0 (for byte charset size 256)
"""

import math
import argparse
import sys
import os
from collections import Counter

def shannon_entropy(data):
    """Calculates Shannon entropy of a byte string."""
    if not data:
        return 0
    entropy = 0
    length = len(data)
    counts = Counter(data)
    
    for count in counts.values():
        p = count / length
        entropy -= p * math.log2(p)
    return entropy

def check_content(filepath, threshold):
    try:
        with open(filepath, 'rb') as f:
            data = f.read()
            ent = shannon_entropy(data)
            status = "HIGH" if ent > threshold else "OK"
            print(f"[{status}] File: {filepath} | Entropy: {ent:.4f}")
            return ent > threshold
    except Exception as e:
        print(f"[ERR] Could not read {filepath}: {e}", file=sys.stderr)
        return False

def check_string(s, threshold):
    # For strings, we usually treat them as utf-8 bytes
    data = s.encode('utf-8')
    ent = shannon_entropy(data)
    status = "HIGH" if ent > threshold else "OK"
    print(f"[{status}] String: '{s}' | Entropy: {ent:.4f}")
    return ent > threshold

def main():
    parser = argparse.ArgumentParser(description="Scan for high entropy (exfiltration indicator).")
    parser.add_argument("inputs", nargs='+', help="Files or strings to scan")
    parser.add_argument("--string", action="store_true", help="Treat inputs as raw strings, not file paths")
    parser.add_argument("--threshold", type=float, default=6.0, help="Entropy threshold (Default 6.0 for binary)")
    
    args = parser.parse_args()
    
    issues_found = 0
    for item in args.inputs:
        is_high = False
        if args.string:
            is_high = check_string(item, args.threshold)
        else:
            if os.path.exists(item):
                is_high = check_content(item, args.threshold)
            else:
                # Fallback: maybe user meant string but forgot flag?
                print(f"[WARN] File not found: {item}. treating as string...")
                is_high = check_string(item, args.threshold)
        
        if is_high:
            issues_found += 1

    if issues_found > 0:
        print(f"\n[ALERT] {issues_found} high-entropy items detected.")
        sys.exit(1)
    else:
        sys.exit(0)

if __name__ == "__main__":
    main()
