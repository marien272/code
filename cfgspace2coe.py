#!/usr/bin/env python3
"""
cfgspace2coe.py - Convertit le dump lspci -xxx en pcileech_cfgspace.coe
Usage: python3 cfgspace2coe.py
"""

import os

# Config space dump de ton RTL8125 (0c:00.0) - copié depuis lspci -xxx
# Format: offset: b0 b1 b2 b3 b4 b5 b6 b7 b8 b9 ba bb bc bd be bf
RAW_DUMP = """
00: ec 10 25 81 07 04 10 00 05 00 02 10 00 00 00 00
10: 01 c0 00 00 00 00 00 00 04 00 50 f4 00 00 00 00
20: 04 00 51 f4 00 00 00 00 00 00 00 00 62 14 78 7d
30: 00 00 00 00 40 00 00 00 00 00 00 00 ff 01 00 00
40: 01 50 c3 ff 08 00 00 00 00 00 00 00 00 00 00 00
50: 05 70 80 01 00 00 00 00 00 00 00 00 00 00 00 00
60: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
70: 10 b0 02 02 c1 8c 68 00 1f 50 10 00 12 7c 47 00
80: 00 00 12 10 00 00 00 00 00 00 00 00 00 00 00 00
90: 00 00 00 00 1f 18 0c 00 04 00 00 06 00 00 00 00
a0: 02 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
b0: 11 d6 1f 80 04 00 00 04 08 00 00 00 00 00 00 00
c0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
d0: 03 00 00 80 00 00 00 00 00 00 00 00 00 00 00 00
e0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
f0: 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
"""

OUTPUT_COE    = "ip/pcileech_cfgspace.coe"
OUTPUT_SHADOW = "ip/pcileech_cfgspace.coe"

def parse_dump(raw):
    bytes_list = []
    for line in raw.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        # Format: "00: b0 b1 ..."
        parts = line.split(':')
        if len(parts) < 2:
            continue
        hex_bytes = parts[1].strip().split()
        for b in hex_bytes:
            bytes_list.append(int(b, 16))
    return bytes_list

def bytes_to_dwords(bytes_list):
    """Convertit une liste de bytes en mots 32-bit little-endian"""
    dwords = []
    for i in range(0, len(bytes_list), 4):
        chunk = bytes_list[i:i+4]
        while len(chunk) < 4:
            chunk.append(0)
        dword = chunk[0] | (chunk[1] << 8) | (chunk[2] << 16) | (chunk[3] << 24)
        dwords.append(dword)
    return dwords

def write_coe(dwords, path, total_words=1024):
    """Écrit un fichier .coe Xilinx"""
    # Padding jusqu'à total_words
    while len(dwords) < total_words:
        dwords.append(0x00000000)

    # Backup
    if os.path.exists(path):
        with open(path, 'r') as f:
            orig = f.read()
        with open(path + '.backup', 'w') as f:
            f.write(orig)
        print(f"[INFO] Backup : {path}.backup")

    with open(path, 'w') as f:
        f.write("memory_initialization_radix=16;\n")
        f.write("memory_initialization_vector=\n")
        per_line = 4
        for i, dw in enumerate(dwords):
            is_last = (i == len(dwords) - 1)
            sep = ";" if is_last else ","
            f.write(f"{dw:08x}{sep}")
            if (i + 1) % per_line == 0:
                f.write("\n")

    print(f"[SUCCÈS] COE écrit : {path} ({len(dwords)} mots)")

def main():
    print("=== cfgspace2coe.py - Config Space 1:1 RTL8125 ===\n")

    bytes_list = parse_dump(RAW_DUMP)
    print(f"[INFO] Bytes parsés : {len(bytes_list)}")

    # Afficher les IDs pour vérification
    vendor = bytes_list[0] | (bytes_list[1] << 8)
    device = bytes_list[2] | (bytes_list[3] << 8)
    subsys_v = bytes_list[0x2c] | (bytes_list[0x2d] << 8)
    subsys_d = bytes_list[0x2e] | (bytes_list[0x2f] << 8)
    print(f"[INFO] Vendor ID    : 0x{vendor:04X}")
    print(f"[INFO] Device ID    : 0x{device:04X}")
    print(f"[INFO] Subsystem VID: 0x{subsys_v:04X}")
    print(f"[INFO] Subsystem ID : 0x{subsys_d:04X}\n")

    dwords = bytes_to_dwords(bytes_list)
    write_coe(dwords, OUTPUT_COE)

    print("\nEtapes suivantes :")
    print("1. Zippe et transfere le dossier sur Windows")
    print("2. Dans Vivado TCL : source vivado_generate_project_captain_75T.tcl -notrace")
    print("3. Generate Bitstream")
    print("4. Flashe le nouveau .bin")

if __name__ == "__main__":
    main()
