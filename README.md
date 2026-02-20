# SIYI UniGCS UDP RC Reader

Minimal Python tool to read RC channel data from SIYI controllers using the UniGCS Remote Control SDK (UDP).

This project provides a lightweight way to access raw RC channels without relying on proprietary SDKs, intended for robotics and embedded development workflows.

---

## Tested setup

This project has been validated in a real hardware environment:

- Controller: SIYI UniRC7 Pro
- Link: SIYI RF transmitter connected via LAN
- Application: UniGCS  
  System → Remote control SDK connection method → UDP
- Operating system: Ubuntu

---

## Expected compatibility

This tool uses the UniGCS Remote Control SDK channel streaming workflow (CMD 0x42).

It is expected to work with other SIYI controllers that expose RC channels via UniGCS UDP, although only UniRC7 Pro has been fully validated.

If tested on other models, consider sharing:
- Controller model
- Firmware version
- UniGCS version

---

## Network requirements

- The PC must be on the same network as the SIYI ground station or transmitter (RF, LAN, or hotspot).
- Default endpoint (per manual): 192.168.144.20:19856

Note: The IP may change depending on network configuration.

---

## Usage

python src/reader.py --ip 192.168.144.20 --freq 7

### Frequency codes

Code | Rate
-----|------
0 | OFF
1 | 2 Hz
2 | 4 Hz
3 | 5 Hz
4 | 10 Hz
5 | 20 Hz
6 | 50 Hz
7 | 100 Hz

---

## Example output

[RC] Connected to 192.168.144.20:19856
00:1502 | 01:1498 | 02:1510 | 03:1489 | 04:1000 | 05:2000 | ...

Each value represents a raw channel (CH1–CH16).  
Channel indexing is 0-based, consistent with UniGCS internal channel IDs.

---

## Use cases

- Robotics teleoperation
- Custom ground control stations
- ROS or ROS2 bridges
- Embedded systems prototyping

---

## Notes

- This project is not affiliated with SIYI.
- Tested on Linux. Behavior on Windows may vary depending on firewall or network configuration.

---
## References

Protocol behavior based on publicly available SIYI documentation:

- UniRC 7 Series Handheld Ground Station User Manual v1.1  
  https://siyi.biz/siyi_file/UniRC%207/UniRC%207%20Series%20Handheld%20Ground%20Station%20User%20Manual%20v1.1.pdf

This project implements the Remote Control SDK channel data message (CMD 0x42) as described in the manual.

## License

MIT License