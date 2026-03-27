#!/usr/bin/env python3
"""
bin2coe.py - Convertit bar2.bin en fichier .coe pour BRAM Xilinx
Usage: python3 bin2coe.py
"""

import struct
import os

INPUT_BIN  = "/tmp/bar2.bin"
OUTPUT_COE = "ip/pcileech_bar_zero4k.coe"
MAX_WORDS  = 1024  # 4K bytes / 4 bytes par mot = 1024 mots 32-bit

def main():
    print("=== bin2coe.py - Conversion BAR2 -> COE ===\n")

    if not os.path.exists(INPUT_BIN):
        print(f"[ERREUR] {INPUT_BIN} introuvable !")
        print("Lance depuis ~/rtl8125_emulation/")
        return

    with open(INPUT_BIN, 'rb') as f:
        data = f.read()

    print(f"[INFO] bar2.bin : {len(data)} bytes")
    print(f"[INFO] BRAM cible : {MAX_WORDS * 4} bytes ({MAX_WORDS} mots 32-bit)")

    # Padding si nécessaire
    if len(data) < MAX_WORDS * 4:
        data = data + b'\x00' * (MAX_WORDS * 4 - len(data))
        print(f"[INFO] Padding ajouté jusqu'à {MAX_WORDS * 4} bytes")
    else:
        data = data[:MAX_WORDS * 4]
        print(f"[INFO] Tronqué à {MAX_WORDS * 4} bytes")

    # Convertir en mots 32-bit little-endian
    words = []
    for i in range(0, len(data), 4):
        word = struct.unpack_from('<I', data, i)[0]
        words.append(word)

    # Backup du COE original
    if os.path.exists(OUTPUT_COE):
        backup = OUTPUT_COE + ".backup"
        with open(OUTPUT_COE, 'r') as f:
            orig = f.read()
        with open(backup, 'w') as f:
            f.write(orig)
        print(f"[INFO] Backup : {backup}")

    # Écrire le fichier COE
    with open(OUTPUT_COE, 'w') as f:
        f.write("memory_initialization_radix=16;\n")
        f.write("memory_initialization_vector=\n")

        values_per_line = 4
        for i, word in enumerate(words):
            is_last = (i == len(words) - 1)
            sep = ";" if is_last else ","
            f.write(f"{word:08x}{sep}")
            if (i + 1) % values_per_line == 0:
                f.write("\n")

    print(f"\n[SUCCÈS] COE généré : {OUTPUT_COE}")
    print(f"[INFO] {len(words)} mots écrits")
    print("\nEnsuite :")
    print("1. Restaure le backup du bar_controller : cp src/pcileech_tlps128_bar_controller.sv.backup src/pcileech_tlps128_bar_controller.sv")
    print("2. Transfère le dossier sur Windows")
    print("3. Relance Vivado avec le script TCL")

if __name__ == "__main__":
    main()
