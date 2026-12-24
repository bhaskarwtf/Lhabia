#!/usr/bin/env python3
"""Lhabia: a small TCP port scanner. Scan only hosts you own or may test."""
import argparse
import socket
from concurrent.futures import ThreadPoolExecutor


def connect_scan(host, port, timeout):
    """Full TCP handshake; needs no special privileges."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(timeout)
        return s.connect_ex((host, port)) == 0


def syn_scan(host, port, timeout):
    """Half-open (stealth) scan: send SYN, read SYN-ACK, never finish."""
    from scapy.all import IP, TCP, sr1
    reply = sr1(IP(dst=host) / TCP(dport=port, flags="S"),
                timeout=timeout, verbose=0)
    # The kernel sends the RST itself, closing the half-open connection.
    return bool(reply and reply.haslayer(TCP)
                and int(reply[TCP].flags) & 0x12 == 0x12)


def parse_ports(text):
    ports = set()
    for part in text.split(","):
        start, _, end = part.partition("-")
        ports.update(range(int(start), int(end or start) + 1))
    if not ports or min(ports) < 1 or max(ports) > 65535:
        raise argparse.ArgumentTypeError("ports must be 1-65535")
    return sorted(ports)


def service(port):
    try:
        return socket.getservbyport(port, "tcp")
    except OSError:
        return "unknown"


def main():
    p = argparse.ArgumentParser(prog="lhabia", description=__doc__)
    p.add_argument("target")
    p.add_argument("-p", "--ports", type=parse_ports, default="1-1024")
    p.add_argument("-s", "--syn", action="store_true", help="SYN scan (root)")
    p.add_argument("-t", "--timeout", type=float, default=1.0)
    args = p.parse_args()

    host = socket.gethostbyname(args.target)
    scan = syn_scan if args.syn else connect_scan
    workers = 1 if args.syn else 100  # scapy is unreliable across threads

    with ThreadPoolExecutor(workers) as pool:
        results = pool.map(lambda n: (n, scan(host, n, args.timeout)), args.ports)
        for port, is_open in results:
            if is_open:
                print(f"{port}/tcp open {service(port)}")


if __name__ == "__main__":
    main()
