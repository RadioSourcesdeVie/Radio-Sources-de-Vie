#!/bin/bash
# Radio Sources de Vie — Rezime Kreyol semen nan (chak vandredi 17h)
cd "$(dirname "$0")/.." || exit 1

# --- Pa janm jenere anvan 17h : nouvèl vandredi yo dwe ladan ---
if [ "$(date +%H)" -lt 17 ]; then
  echo "===== RESUME_CREOLE ignoré à $(date '+%Hh%M') (doit tourner à 17h) =====" >> "journal_taches.log"
  exit 0
fi
# --- Yon sèl fwa pa jou, menm si de tach lanse l an menm tan ---
mkdir -p state
VERROU="state/resume_creole_$(date '+%Y-%m-%d').lock"
if ! mkdir "$VERROU" 2>/dev/null; then
  echo "===== RESUME_CREOLE déjà lancé aujourd'hui — ignoré =====" >> "journal_taches.log"
  exit 0
fi
export PYTHONUTF8=1
source .env
echo "🇭🇹 Rezime Kreyol — $(date '+%Hh%M')"
echo "===== RESUME_CREOLE lancé le $(date) =====" >> "journal_taches.log"

python generate_resume_creole.py --api-key "$ANTHROPIC_KEY"

git pull origin main --no-edit
git add -A
git commit -m "Rezime kreyol $(date '+%Y-%m-%d')"
git push origin main
echo "✅ Rezime Kreyol OK"
