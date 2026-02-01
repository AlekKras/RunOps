#!/bin/bash
# DEF CON Singapore Demo Helper Script
# Usage: ./demo.sh [channel_type] [run_id/url]

set -e

print_help() {
    echo "Usage: ./demo.sh <command> [args...]"
    echo ""
    echo "Commands:"
    echo "  --help          Show this help"
    echo "  artifact        Run the Artifact Decoder"
    echo "  cache           Run the Cache Oracle Recovery"
    echo "  timing          Run the Timing Decoder"
    echo "  check-entropy   Run Entropy Guard against a file"
    echo ""
    echo "Examples:"
    echo "  ./demo.sh artifact --repo user/repo --run-id 12345"
    echo "  ./demo.sh cache --repo user/repo --run-id 12345"
}

if [ "$1" == "--help" ] || [ -z "$1" ]; then
    print_help
    exit 0
fi

MODE=$1
shift

case $MODE in
    artifact)
        echo "[*] Running Artifact Decoder..."
        python3 poc/decoder_artifacts.py "$@"
        ;;
    cache)
        echo "[*] Running Cache Oracle Recovery..."
        python3 poc/cache_oracle_recover.py "$@"
        ;;
    timing)
        echo "[*] Running Timing Decoder..."
        python3 poc/decoder_timing.py "$@"
        ;;
    check-entropy)
        echo "[*] Running Entropy Guard..."
        python3 defender/entropy_guard.py "$@"
        ;;
    *)
        echo "Error: Unknown command '$MODE'"
        print_help
        exit 1
        ;;
esac
