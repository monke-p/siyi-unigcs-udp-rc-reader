import argparse
import socket
import struct
import time
from typing import List


# ----------------------------
# CRC-16/XMODEM (poly 0x1021, init 0x0000)
# ----------------------------
def crc16_xmodem(data: bytes, init: int = 0x0000) -> int:
    crc = init
    for b in data:
        crc ^= (b << 8)
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) & 0xFFFF) ^ 0x1021
            else:
                crc = (crc << 1) & 0xFFFF
    return crc & 0xFFFF


def build_enable_packet(freq_code: int, seq: int = 0) -> bytes:
    """
    Build CMD 0x42 enable packet:
    55 66 | CTRL=01 | LEN=0001 | SEQ=xxxx | CMD=42 | DATA=freq | CRC16(LE)
    """
    if not (0 <= freq_code <= 7):
        raise ValueError("freq_code must be in [0..7].")

    stx = b"\x55\x66"
    ctrl = b"\x01"  # need_ack=1 (como en el ejemplo del manual)
    data_len = (1).to_bytes(2, "little")
    seq_le = int(seq & 0xFFFF).to_bytes(2, "little")
    cmd_id = b"\x42"
    data = bytes([freq_code])

    frame_wo_crc = stx + ctrl + data_len + seq_le + cmd_id + data
    crc = crc16_xmodem(frame_wo_crc).to_bytes(2, "little")
    return frame_wo_crc + crc


def parse_channels(pkt: bytes) -> List[int] | None:
    """
    Returns list of 16 channel int16 values if pkt is a valid 0x42 frame, else None.
    """
    if len(pkt) < 10:
        return None
    if pkt[0] != 0x55 or pkt[1] != 0x66:
        return None

    cmd_id = pkt[7]
    if cmd_id != 0x42:
        return None

    data_len = int.from_bytes(pkt[3:5], "little")
    if data_len < 32:
        return None

    payload = pkt[8:8 + data_len]
    if len(payload) < 32:
        return None

    ch = struct.unpack("<16h", payload[:32])
    return list(ch)


def main():
    ap = argparse.ArgumentParser(description="Read SIYI UniRC channel data over UDP (CMD 0x42).")
    ap.add_argument("--ip", default="192.168.144.20", help="Server IP (default: 192.168.144.20)")
    ap.add_argument("--port", type=int, default=19856, help="Server port (default: 19856)")
    ap.add_argument("--freq", type=int, default=7, choices=range(0, 8),
                    help="0=OFF,1=2Hz,2=4Hz,3=5Hz,4=10Hz,5=20Hz,6=50Hz,7=100Hz (default: 7)")
    ap.add_argument("--keepalive", type=float, default=1.0,
                    help="Seconds between re-sending enable packet (default: 1.0)")
    ap.add_argument("--timeout", type=float, default=0.2, help="UDP recv timeout seconds (default: 0.2)")
    args = ap.parse_args()

    # UDP socket: bind to ephemeral local port to avoid conflicts with 19856
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(args.timeout)
    sock.bind(("0.0.0.0", 0))
    sock.connect((args.ip, args.port))

    print(f"[RC] Connected to {args.ip}:{args.port} | local={sock.getsockname()[0]}:{sock.getsockname()[1]}")
    print(f"[RC] Requesting channel stream freq_code={args.freq} (0=OFF..7=100Hz)")
    print("[RC] Press Ctrl+C to exit.\n")

    seq = 0
    last_enable = 0.0

    def send_enable_3x():
        nonlocal seq
        pkt = build_enable_packet(args.freq, seq=seq)
        # Manual: must be sent 3 times consecutively
        for _ in range(3):
            sock.send(pkt)
            time.sleep(0.01)
        seq = (seq + 1) & 0xFFFF

    # initial enable
    send_enable_3x()
    last_enable = time.time()

    while True:
        now = time.time()

        # keepalive / re-enable
        if now - last_enable >= args.keepalive:
            send_enable_3x()
            last_enable = now

        try:
            data = sock.recv(1024)
        except socket.timeout:
            continue

        ch = parse_channels(data)
        if ch is None:
            continue

        # Print CH1..CH16 in one line (show indices 0..15 for 0-based mapping)
        # Format: i:val
        line = " | ".join(f"{i:02d}:{v:4d}" for i, v in enumerate(ch))
        print(line)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting.")