#!/usr/bin/env python3
"""
inject_bars_v2.py - Injection correcte des fragments BAR2/BAR4
Les fichiers bar2.v et bar4.v sont des fragments case, pas des modules complets.
On restaure le backup et on insère aux bonnes positions.
"""

import os
import sys

BAR_CONTROLLER = "src/pcileech_tlps128_bar_controller.sv"
BAR_BACKUP     = "src/pcileech_tlps128_bar_controller.sv.backup"
BAR2_V         = "dump/src/bar2.v"
BAR4_V         = "dump/src/bar4.v"

def check_files():
    missing = []
    for f in [BAR_BACKUP, BAR2_V, BAR4_V]:
        if not os.path.exists(f):
            missing.append(f)
    if missing:
        print("[ERREUR] Fichiers manquants :")
        for f in missing:
            print(f"  - {f}")
        sys.exit(1)

def find_insert_line(lines, marker_module, marker_case):
    """Trouve la ligne après 'default:' dans le bon module bar"""
    in_module = False
    for i, line in enumerate(lines):
        if marker_module in line:
            in_module = True
        if in_module and marker_case in line:
            return i
    return -1

def main():
    print("=== Injection BAR2 / BAR4 (v2 - mode fragment) ===\n")

    check_files()

    # Restaurer depuis le backup original
    print("[INFO] Restauration depuis le backup original...")
    with open(BAR_BACKUP, 'r') as f:
        content = f.read()

    lines = content.split('\n')
    print(f"[INFO] Fichier original : {len(lines)} lignes")

    # Lire les fragments
    with open(BAR2_V, 'r') as f:
        bar2_lines = f.read().strip().split('\n')

    with open(BAR4_V, 'r') as f:
        bar4_lines = f.read().strip().split('\n')

    print(f"[INFO] bar2.v : {len(bar2_lines)} lignes")
    print(f"[INFO] bar4.v : {len(bar4_lines)} lignes\n")

    # Trouver le point d'insertion BAR2
    # On cherche "module pcileech_bar_impl_bar2" puis "default:"
    bar2_module_line = -1
    bar2_insert_line = -1
    bar4_module_line = -1
    bar4_insert_line = -1

    for i, line in enumerate(lines):
        if 'module pcileech_bar_impl_bar2' in line:
            bar2_module_line = i
            print(f"[INFO] Module BAR2 trouvé à la ligne {i+1}")
        if bar2_module_line != -1 and bar2_insert_line == -1 and 'default' in line and i > bar2_module_line:
            bar2_insert_line = i + 1
            print(f"[INFO] Point d'insertion BAR2 : ligne {i+2}")

        if 'module pcileech_bar_impl_bar4' in line:
            bar4_module_line = i
            print(f"[INFO] Module BAR4 trouvé à la ligne {i+1}")
        if bar4_module_line != -1 and bar4_insert_line == -1 and 'default' in line and i > bar4_module_line:
            bar4_insert_line = i + 1
            print(f"[INFO] Point d'insertion BAR4 : ligne {i+2}")

    if bar2_insert_line == -1 or bar4_insert_line == -1:
        print("[ERREUR] Points d'insertion non trouvés !")
        print("  Vérifie que le backup contient bien les modules originaux.")
        sys.exit(1)

    # Injecter BAR4 en premier (ligne plus haute = index plus grand, on fait en ordre inverse)
    print(f"\n[INFO] Injection BAR4 à la ligne {bar4_insert_line+1}...")
    for j, bar_line in enumerate(bar4_lines):
        lines.insert(bar4_insert_line + j, '                ' + bar_line)
    print(f"[OK] BAR4 injecté ({len(bar4_lines)} lignes)")

    # Injecter BAR2 (l'index de BAR2 n'a pas changé car BAR4 est après)
    print(f"[INFO] Injection BAR2 à la ligne {bar2_insert_line+1}...")
    for j, bar_line in enumerate(bar2_lines):
        lines.insert(bar2_insert_line + j, '                ' + bar_line)
    print(f"[OK] BAR2 injecté ({len(bar2_lines)} lignes)")

    # Sauvegarder
    result = '\n'.join(lines)
    with open(BAR_CONTROLLER, 'w') as f:
        f.write(result)

    print(f"\n[SUCCÈS] Fichier mis à jour : {BAR_CONTROLLER}")
    print(f"[INFO] Nombre de lignes final : {len(lines)}")
    print("\nTransfère le dossier sur Windows et relance Vivado !")

if __name__ == "__main__":
    main()
