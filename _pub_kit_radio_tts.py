import sys
sys.path.insert(0, '.')
from rsdv_voix import parler

texte = """Voici comment fonctionne mon système. Une radio qui travaille toute seule, jour et nuit. Mon système génère automatiquement les nouvelles, la météo, les prières — chaque segment, chaque jour, sans intervention humaine.

Et au même moment, tout ça apparaît directement sur mon site web, mis à jour tout seul.

Et ça ne s'arrête pas là. Regarde : six heures quatre du matin, le contenu généré est déjà en train de jouer en direct sur ma station.

C'est exactement le système que j'ai mis dans le Kit Radio IA — maintenant disponible pour ta propre station."""

moteur, ko, sec = parler(texte, "sermon", "Kit Radio IA/promo_pub_kit_radio_ia.mp3")
print("RESULTAT:", moteur, ko, "Ko", round(sec,1), "s")
