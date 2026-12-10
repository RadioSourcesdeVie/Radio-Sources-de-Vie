# -*- coding: utf-8 -*-
"""Test unique : resume creole de la semaine, voix clonee de Souvenan."""
import sys
from pathlib import Path
# racine du projet = dossier parent de test_creole/
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
import os
os.chdir(BASE)  # pour que rsdv_voix trouve .env et ma_voix/voice_id.txt
import rsdv_voix

texte = (BASE / "test_creole" / "test_creole_semaine.txt").read_text(encoding="utf-8")
sortie = str(BASE / "test_creole" / "test_creole_ma_voix.mp3")

print("Generation du test creole avec ta voix clonee...")
moteur, ko, sec = rsdv_voix.parler(texte, "sermon", sortie, repli_gtts=False)
print(f"\nOK -> {sortie}")
print(f"Moteur: {moteur} | Taille: {ko} Ko | Duree: {sec:.1f}s")
