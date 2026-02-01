#!/usr/bin/env python3
"""
Canonical Encoder for Covert Channels.

Reads MOCK_SECRET from environment, hex-encodes it, and splits it into
fixed-size chunks for workflow consumption.

Requirements:
- Reads MOCK_SECRET env var.
- Output: Hex-encoded chunks.
- No stdout leakage (writes to file).

Example Usage:
    export MOCK_SECRET="SuperSensitiveData"
    python3 poc/encoder.py --output payload.txt
    
    # In CI/CD:
    python3 poc/encoder.py --output chunks.txt --max-chunks 8
"""

import argparse
import os
import sys

def main():
    parser = argparse.ArgumentParser(description="Encode MOCK_SECRET into hex chunks.")
    
    parser.add_argument("--output", default="chunks.txt",
                      help="File to write the space-separated chunks to (default: chunks.txt)")
    
    parser.add_argument("--max-chunks", type=int, default=8,
                      help="Maximum number of chunks to output (demo safety cap). Default: 8")
    
    parser.add_argument("--chunk-size", type=int, default=32,
                      help="Number of hex characters per chunk (default: 32 = 16 bytes)")
                      
    parser.add_argument("--demo-mode", action=argparse.BooleanOptionalAction, default=True,
                      help="Enable demo bounds/safety limits (default: True)")

    args = parser.parse_args()

    # 1. Read Secret
    secret = os.environ.get("MOCK_SECRET")
    if not secret:
        # Secure error message (do not print Partial env vars)
        print("Error: MOCK_SECRET environment variable is missing.", file=sys.stderr)
        sys.exit(1)

    try:
        # 2. Encode to Hex (UTF-8 -> Hex)
        hex_data = secret.encode("utf-8").hex()

        # 3. Split into Chunks
        chunk_size = args.chunk_size
        chunks = [hex_data[i:i+chunk_size] for i in range(0, len(hex_data), chunk_size)]

        # 4. Apply Demo Limits
        if args.demo_mode:
            if len(chunks) > args.max_chunks:
                # Truncate quietly for demo stability
                chunks = chunks[:args.max_chunks]

        # 5. Write to File (NEVER stdout)
        with open(args.output, "w") as f:
            # We join with space to make it easy for shell scripts to iterate: `for chunk in $(cat chunks.txt)`
            f.write(" ".join(chunks))
            
        # Status message to stderr is safe
        print(f"Successfully encoded {len(chunks)} chunks to '{args.output}'.", file=sys.stderr)

    except Exception as e:
        print(f"Encoding failed: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
