#!/bin/bash
cd "$(dirname "$0")/.." || exit 1
export PYTHONUTF8=1
echo "===== NEWS lancé le $(date) — copie démarrée =====" >> "journal_taches.log"
source .env
echo "📰 Nouvelles — $(date '+%Hh%M')"
# --api-key : traduit en francais les depeches des sources anglophones
# (Morning Star News) avant qu'elles partent sur le site et dans le journal.
python fetch_news.py --api-key "$ANTHROPIC_KEY"
python generate_resumes.py --api-key "$ANTHROPIC_KEY"
python generate_rss.py --type news
cp "audio/resumes/haiti_$(date '+%Y-%m-%d').mp3" "Nouvelles/Radio SDV Nouvelle Haïti/resume_haiti.mp3" 2>/dev/null || true
cp "audio/resumes/monde_$(date '+%Y-%m-%d').mp3" "Nouvelles/Radio SDV Nouvelle du Monde/resume_monde.mp3" 2>/dev/null || true
cp "audio/resumes/chretien_$(date '+%Y-%m-%d').mp3" "Nouvelles/Radio SDV Nouvelle Chretienne/resume_chretien.mp3" 2>/dev/null || true
cp "audio/resumes/sport_$(date '+%Y-%m-%d').mp3" "Nouvelles/Radio SDV Nouvelle Sport/resume_sport.mp3" 2>/dev/null || true
git pull origin main --no-edit
git add -A
git commit -m "News $(date '+%Hh%M')"
git push origin main
echo "✅ Nouvelles OK"

# --- Vandredi 17h : lanse Rezime Nouvèl Semèn nan apre nouvèl yo (nouvèl vandredi ladan) ---
if [ "$(date +%u)" = "5" ] && [ "$(date +%H)" -ge 17 ]; then
  bash scripts/run_resume_creole.sh
fi
