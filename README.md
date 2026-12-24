# Lhabia

A small Python port scanner with TCP connect and SYN (half-open) modes.
This is a 2026 rebuild of an earlier project whose code I no longer have.

## Usage

    python3 lhabia.py scanme.nmap.org -p 22,80,443
    pip install scapy
    sudo python3 lhabia.py 192.168.1.1 -p 1-1024 --syn

SYN mode needs root. "Stealth" only means the handshake is never completed;
firewalls and IDS tools can still detect it.

Only scan systems you own or have permission to test.
