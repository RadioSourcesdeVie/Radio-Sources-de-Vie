#!/bin/bash
# Radio Sources de Vie — Rezime Kreyol semen nan (chak vandredi 5h)
cd "$(dirname "$0")/.." || exit 1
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
