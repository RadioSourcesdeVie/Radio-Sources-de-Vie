#!/usr/bin/env python3
"""
generate_sweepers.py — Sweepers "Le saviez-vous ?" avec versets bibliques
Radio Sources de Vie Chrétienne
Texte: Claude (généré automatiquement, thème + verset différents à chaque lot).
Audio: Edge TTS (Microsoft, gratuit, sans clé API).

Règle de cadence (donnée par Souvenan) :
  - Lot de 3 sweepers  → régénérer CHAQUE SEMAINE (BATCH_SIZE = 3 ci-dessous)
  - Lot de 10+ sweepers → régénérer CHAQUE MOIS
Actuellement configuré pour un lot de 3 (cadence hebdomadaire). Pour passer à
un lot mensuel de 10+, changer BATCH_SIZE et reprogrammer la tâche planifiée.

Génère à chaque exécution :
  1) De nouveaux textes (FR + EN), verset différent des lots précédents
     (historique lu dans content/sweepers/index.json)
  2) Un fichier audio individuel par sweeper dans Nouvelles/Radio SDV SweepersFR/
     et Nouvelles/Radio SDV SweepersEN/
     (RadioDJ les fait tourner au hasard entre les segments)
  3) Un fichier "batch" combiné par langue dans audio/sweepers/ (aperçu)
  4) Mise à jour de content/sweepers/index.json (historique anti-répétition)
"""
import anthropic, asyncio, json, argparse, re, random
from datetime import datetime, date, timedelta
from pathlib import Path
import shutil
import edge_tts

def _claude_text(msg):
    """Retourne le texte d'une reponse Claude, en ignorant un eventuel bloc 'thinking' (Sonnet/Opus 5.5)."""
    for b in msg.content:
        if getattr(b, "type", None) == "text" and getattr(b, "text", "").strip():
            return b.text
    for b in msg.content:
        if getattr(b, "text", "").strip():
            return b.text
    return ""


TODAY = datetime.now().strftime("%Y-%m-%d")
BATCH_SIZE = 3  # 3 => cadence hebdomadaire ; 10+ => cadence mensuelle (voir en-tête)

VOICE_FR = "fr-FR-HenriNeural"   # Henri — voix chaleureuse déjà utilisée pour le sermon
VOICE_EN = "en-US-GuyNeural"     # Guy — voix anglaise décontractée, ton léger

OUT_FR_DIR = Path("Nouvelles/Radio SDV SweepersFR")
OUT_EN_DIR = Path("Nouvelles/Radio SDV SweepersEN")
BATCH_DIR  = Path("audio/sweepers")
LIB_DIR    = Path("Sweepers_Bibliotheque")  # bibliotheque permanente (depuis 2026-12-21) : jamais videe
INDEX_PATH = Path("content/sweepers/index.json")

SYSTEM_FR = ("Tu écris des sweepers radio pour Radio Sources de Vie, une radio chrétienne "
             "francophone pour les Haïtiens du monde entier — en Haïti comme dans la diaspora (Canada, États-Unis, France, République dominicaine, Chili, Brésil, Antilles). Ne suppose jamais que l'auditeur vit au Canada. Ton style: léger, chaleureux et plaisant, "
             "une petite observation du quotidien qui fait sourire, puis une chute vers un vrai verset biblique (Louis Segond) en lien "
             "avec le thème. Jamais moqueur envers la foi elle-même — l'humour porte sur la "
             "vie de tous les jours, pas sur la Bible. Le texte s'adresse à tous les chrétiens, "
             "sans jamais citer de dénomination, de jour de la semaine ni de café.")

SYSTEM_EN = ("You write radio sweepers for Radio Sources de Vie, a French-language Christian "
             "station for the Haitian diaspora in Canada, but these specific sweepers air in "
             "English. Style: light, warm and pleasant, "
             "a small everyday observation that makes people smile, landing on a real Bible verse (any standard English "
             "translation) related to the theme. Never mock the faith itself — the humor is "
             "about everyday life, not the Bible. Speak to all Christians, "
             "never naming a denomination, a day of the week or coffee.")

PROMPT_TEMPLATE_FR = """Écris {n} sweepers radio différents pour Radio Sources de Vie.

Un thème est imposé à chaque sweeper, dans l'ordre :
{themes}

Chaque sweeper doit :
- Faire 8 à 12 secondes à l'oral (environ 25 à 32 mots, référence biblique incluse)
- Commencer par une accroche chaleureuse et plaisante sur son thème (une petite observation qui fait sourire, jamais moqueuse). Varier les ouvertures : « Le saviez-vous... » n'est qu'une possibilité parmi d'autres (une question, une petite scène, une phrase surprenante)
- Enchaîner sur un verset biblique (Louis Segond) lié au thème, avec sa référence
- Se terminer EXACTEMENT par : "Vous écoutez Radio Sources de Vie, le chemin du salut."
- Utiliser un verset biblique DIFFÉRENT des versets suivants déjà utilisés récemment :
{avoid}
- S'adresser à tous les chrétiens : aucune dénomination (ni baptiste, adventiste, catholique, témoin de Jéhovah, etc.), aucun jour de la semaine (ni dimanche, ni samedi, ni sabbat : dire « chaque jour » ou « cette semaine »), aucun café ni boisson chaude, aucun nom de pays ou de ville

Réponds UNIQUEMENT en JSON, une liste de {n} objets :
[{{"slug":"identifiant-court-sans-accents","reference":"Livre Ch:V","text":"texte complet du sweeper"}}, ...]"""

PROMPT_TEMPLATE_EN = """Write {n} different radio sweepers for Radio Sources de Vie (airing in English).

A theme is imposed on each sweeper, in order:
{themes}

Each sweeper must:
- Run 8 to 12 seconds spoken (about 25 to 32 words, including the Bible reference)
- Open with a warm, pleasant hook about its theme (a small observation that makes people smile, never mocking). Vary the openings: "Did you know..." is only one option among others (a question, a tiny scene, a surprising sentence)
- Move on to a Bible verse (any standard English translation) tied to the theme, with its reference
- End EXACTLY with: "You're listening to Radio Sources de Vie — the way to salvation."
- Always write the station name exactly as "Radio Sources de Vie" (it is spoken in French, never translated)
- Use a Bible verse DIFFERENT from these already used recently:
{avoid}
- Speak to all Christians: no denomination (no Baptist, Adventist, Catholic, Jehovah's Witness, etc.), no day of the week (no Sunday, Saturday or Sabbath: say "every day" or "this week"), no coffee or hot drinks, no country or city names

Respond ONLY in JSON, a list of {n} objects:
[{{"slug":"short-id-no-accents","reference":"Book Ch:V","text":"full sweeper text"}}, ...]"""

# Thèmes (FR, EN) — un thème imposé par sweeper, jamais le même d'un lot à l'autre.
THEMES = [
    ("un sourire d'enfant", "a child's smile"),
    ("la pluie qui arrive après une longue chaleur", "rain arriving after a long heat"),
    ("une bonne nouvelle reçue par message", "good news arriving by text message"),
    ("un voisin qui vous salue", "a neighbor who greets you"),
    ("le repas partagé en famille", "a meal shared with family"),
    ("la chanson qui remet de bonne humeur", "the song that lifts your mood"),
    ("la patience dans les embouteillages", "patience in a traffic jam"),
    ("un coup de fil d'un vieil ami", "a phone call from an old friend"),
    ("le lever du soleil", "the sunrise"),
    ("un cadeau inattendu", "an unexpected gift"),
    ("le rire en famille", "laughing together as a family"),
    ("un ami fidèle", "a faithful friend"),
    ("dormir en paix après une longue journée", "sleeping in peace after a long day"),
    ("un travail bien fait", "a job well done"),
    ("dire merci", "saying thank you"),
    ("le pardon qui allège le coeur", "forgiveness that lightens the heart"),
    ("la clé qu'on cherche partout", "the key you search everywhere for"),
    ("un enfant qui pose mille questions", "a child with a thousand questions"),
    ("le téléphone presque déchargé", "the phone at one percent battery"),
    ("un jardin qui pousse lentement", "a garden growing slowly"),
    ("une porte qui s'ouvre au bon moment", "a door that opens at just the right moment"),
    ("la main tendue à un inconnu", "a hand held out to a stranger"),
    ("le calme après la tempête", "calm after the storm"),
    ("l'attente d'une réponse", "waiting for an answer"),
    ("la joie de rentrer à la maison", "the joy of coming home"),
    ("une petite lumière dans le noir", "a small light in the dark"),
    ("le sourire qui change une journée", "the smile that changes a day"),
    ("une promesse tenue", "a promise kept"),
]

# Mots interdits dans les textes (règle de Souvenan, 2026-12-20) : pas de café,
# pas de jour de la semaine / sabbat, aucune dénomination précise.
BANNED = re.compile(
    r"caf[eé]|coffee|no[eë]l|christmas|p[aâ]ques|easter|dimanche|samedi|sabbat|sabbath|sunday|saturday|"
    r"lundi|mardi|mercredi|jeudi|vendredi|monday|tuesday|wednesday|thursday|friday|"
    r"baptiste|adventiste|jehovah|jéhovah|catholique|pentecôtiste|pentecotiste|"
    r"protestant|méthodiste|methodiste|baptist|adventist|catholic|pentecostal|methodist",
    re.IGNORECASE)


def _paques(y):
    """Date de Pâques (algorithme grégorien) — sert seulement à repérer la saison."""
    a=y%19; b,c=divmod(y,100); d,e=divmod(b,4); f=(b+8)//25; g=(b-f+1)//3
    h=(19*a+b-d-g+15)%30; i,k=divmod(c,4); l=(32+2*e+2*i-h-k)%7
    m=(a+11*h+22*l)//451; mo,da=divmod(h+l-7*m+114,31)
    return date(y,mo,da+1)


def season_hint(lang, today=None):
    """Souhait de saison (règle de Souvenan, 2026-12-20). On souhaite sans jamais
    nommer Noël ni Pâques. Renvoie '' hors saison."""
    t = today or datetime.now().date()
    p = _paques(t.year)
    if t.month == 12:
        k = "fin"
    elif t.month == 1 and t.day <= 15:
        k = "an"
    elif p - timedelta(days=14) <= t <= p + timedelta(days=7):
        k = "renouveau"
    else:
        return ""
    fr = {
        "fin": "la fin de l'année et le temps de fête (souhaiter une belle fin d'année, de la paix, de la joie, dire merci pour l'année écoulée)",
        "an": "le nouvel an qui commence ou qui approche (souhaiter une bonne année, un nouveau départ, de la confiance pour l'année qui vient)",
        "renouveau": "un temps de renouveau et d'espérance (souhaiter un cœur renouvelé et une grande joie), sans citer le nom de la fête",
    }
    en = {
        "fin": "the end of the year and the festive season (wish a good end of year, peace, joy, give thanks for the year gone by)",
        "an": "the new year starting or coming soon (wish a happy new year, a fresh start, trust for the year ahead)",
        "renouveau": "a season of renewal and hope (wish a renewed heart and great joy), without naming the holiday",
    }
    if lang == "fr":
        return ("\nSAISON : au moins un sweeper sur deux (le n°1 et, s'il y en a trois, le n°2) doit "
                f"glisser un petit souhait sur {fr[k]}, en plus de son thème. "
                "Ne JAMAIS écrire les mots Noël ni Pâques.\n")
    return ("\nSEASON: at least the first sweeper (and the second one, if there are three) must "
            f"slip in a short wish about {en[k]}, on top of its theme. "
            "NEVER write the words Christmas or Easter.\n")


def recent_themes(index, limit=20):
    return [e["theme"] for e in index if e.get("theme")][-limit:]


def choose_themes(index, n):
    recent = set(recent_themes(index))
    pool = [t for t in THEMES if t[0] not in recent]
    if len(pool) < n:
        pool = list(THEMES)
    return random.sample(pool, n)


def load_index():
    if INDEX_PATH.exists():
        return json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    return []


def save_index(index):
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")


def recent_references(index, lang, limit=40):
    refs = [e["reference"] for e in index if e.get("language") == lang]
    return refs[-limit:] if refs else []


def gen_sweepers(client, lang, n, avoid_refs, themes):
    system = SYSTEM_FR if lang == "fr" else SYSTEM_EN
    template = PROMPT_TEMPLATE_FR if lang == "fr" else PROMPT_TEMPLATE_EN
    avoid_text = "\n".join(f"  - {r}" for r in avoid_refs) if avoid_refs else "  (aucun / none)"
    idx = 0 if lang == "fr" else 1
    themes_text = "\n".join(f"  {i + 1}. {t[idx]}" for i, t in enumerate(themes))
    prompt = template.format(n=n, avoid=avoid_text, themes=themes_text) + season_hint(lang)
    best = []
    for attempt in range(3):
        try:
            msg = client.messages.create(
                model="claude-haiku-5-5",
                max_tokens=16000,
                system=system,
                messages=[{"role": "user", "content": prompt}],
            )
            raw = _claude_text(msg).strip()
            print(f"   ({lang}) stop={getattr(msg, 'stop_reason', '?')} tokens_sortie={getattr(getattr(msg, 'usage', None), 'output_tokens', '?')} texte={len(raw)} car.")
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            start = raw.find("[")
            data, _ = json.JSONDecoder().raw_decode(raw[start:])
        except Exception as e:
            print(f"⚠️  essai {attempt + 1}/3 ({lang}) : {e}")
            continue
        good = []
        for i, sw in enumerate(data):
            sw["theme"] = themes[i][0] if i < len(themes) else ""
            if BANNED.search(sw.get("text", "") + " " + sw.get("slug", "")):
                print(f"⚠️  sweeper écarté (mot interdit) : {sw.get('text', '')[:70]}...")
                continue
            good.append(sw)
        if len(good) > len(best):
            best = good
        if len(best) >= n:
            break
    if not best:
        raise RuntimeError(f"aucun sweeper valide généré ({lang})")
    return best[:n]


STATION_NAME_FR = "Radio Sources de Vie"

def clean_reference_fr(text: str) -> str:
    """"Philippiens 4:6" -> "Philippiens 4 verset 6" (sinon Edge TTS lit ça comme une heure)."""
    text = re.sub(r'(\d+):(\d+)-(\d+)', r'\1 verset \2 à \3', text)
    text = re.sub(r'(\d+):(\d+)', r'\1 verset \2', text)
    return text

def clean_reference_en(text: str) -> str:
    """"Philippians 4:6" -> "Philippians 4 verse 6" (otherwise Edge TTS reads it as a time)."""
    text = re.sub(r'(\d+):(\d+)-(\d+)', r'\1 verse \2 to \3', text)
    text = re.sub(r'(\d+):(\d+)', r'\1 verse \2', text)
    return text

async def _synth_bytes(text: str, voice: str) -> bytes:
    communicate = edge_tts.Communicate(text, voice)
    audio = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
    return bytes(audio)

def synth_with_station_name(text: str, main_voice: str) -> bytes:
    """Synthétise le texte avec main_voice, mais toujours avec l'accent
    français correct pour "Radio Sources de Vie", peu importe la langue
    de la voix principale (utile pour les sweepers en anglais)."""
    # Le nom de la station doit toujours être dit en français, même dans un sweeper
    # anglais : on uniformise d'abord les variantes d'écriture (casse, "Source", etc.).
    text = re.sub(r"radio\s+sources?\s+de\s+vie", STATION_NAME_FR, text, flags=re.IGNORECASE)
    if STATION_NAME_FR not in text or main_voice == VOICE_FR:
        return asyncio.run(_synth_bytes(text, main_voice))
    parts = text.split(STATION_NAME_FR)
    audio = bytearray()
    for i, part in enumerate(parts):
        if part.strip():
            audio.extend(asyncio.run(_synth_bytes(part, main_voice)))
        if i < len(parts) - 1:
            audio.extend(asyncio.run(_synth_bytes(STATION_NAME_FR, VOICE_FR)))
    return bytes(audio)


def synth_sweeper(text, lang, voice, out_file):
    """Voix des sweepers (choix de Souvenan, 2026-12-21) :
      - FR : sa voix clonée via Gemini (rsdv_voix, clé "sweeper_fr");
             si Gemini échoue -> edge-tts (Henri).
      - EN : edge-tts (Guy, nom de la station en français);
             si Microsoft échoue -> Gemini (voix Iapetus), pour ne jamais laisser un dossier vide."""
    if lang == "fr":
        try:
            import rsdv_voix
            moteur, ko, _ = rsdv_voix.parler(text, "sweeper_fr", str(out_file), repli_gtts=False)
            print(f"   moteur: {moteur}")
            return out_file.read_bytes()
        except Exception as e:
            print(f"   ⚠️ Gemini indisponible ({str(e)[:80]}) -> edge-tts")
            audio = synth_with_station_name(text, voice)
            out_file.write_bytes(audio)
            return audio
    try:
        audio = synth_with_station_name(text, voice)
        out_file.write_bytes(audio)
        print("   moteur: edge-tts")
        return audio
    except Exception as e:
        print(f"   ⚠️ edge-tts indisponible ({str(e)[:80]}) -> Gemini")
        import rsdv_voix
        moteur, ko, _ = rsdv_voix.parler(text, "Iapetus", str(out_file), repli_gtts=False)
        print(f"   moteur: {moteur}")
        return out_file.read_bytes()


def slugify(s):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s or "sweeper"


def clear_radiodj_folder(out_dir):
    """Vide le dossier RadioDJ (Nouvelles/Radio SDV Sweepers{FR,EN}) avant d'y
    déposer le nouveau lot — RadioDJ ne doit jamais avoir un mélange d'anciens
    et de nouveaux sweepers, sinon rotation confuse. L'archive (audio/sweepers)
    n'est JAMAIS vidée, elle garde tout l'historique."""
    if not out_dir.exists():
        return
    removed = 0
    for f in out_dir.glob("*.mp3"):
        f.unlink()
        removed += 1
    if removed:
        print(f"🗑️  {removed} ancien(s) fichier(s) retiré(s) de {out_dir}")


def synth_language(sweepers, lang, voice, out_dir, index):
    out_dir.mkdir(parents=True, exist_ok=True)
    clear_radiodj_folder(out_dir)
    clips = []
    for sw in sweepers:
        slug = slugify(sw.get("slug") or sw["reference"])
        out_file = out_dir / f"sweeper_{lang}_{TODAY}_{slug}.mp3"
        print(f"🎤 {lang} — {sw['reference']}...")
        clean_text = clean_reference_fr(sw["text"]) if lang == "fr" else clean_reference_en(sw["text"])
        audio = synth_sweeper(clean_text, lang, voice, out_file)
        print(f"✅ → {out_file} ({out_file.stat().st_size//1024} KB)")
        index.append({
            "language": lang,
            "slug": slug,
            "reference": sw["reference"],
            "theme": sw.get("theme", ""),
            "text": sw["text"],
            "audio_file": str(out_file).replace("\\", "/"),
            "date_added": TODAY,
        })
        clips.append(out_file)
    return clips


def copy_backup_clips(clips, out_dir):
    """Copie chaque clip individuellement (pas de fichier combiné) dans le
    dossier de sauvegarde audio/sweepers/FR ou EN — mêmes fichiers que
    Nouvelles/Radio SDV Sweepers{FR,EN}, juste une deuxième copie."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for c in clips:
        dest = out_dir / Path(c).name
        shutil.copy2(c, dest)
    print(f"✅ Copie de sauvegarde ({len(clips)} fichiers) → {out_dir}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-key", required=True, help="Clé Anthropic")
    parser.add_argument("--apercu", action="store_true",
                        help="Affiche seulement les textes (pas d'audio, rien n'est supprimé ni enregistré)")
    args = parser.parse_args()
    client = anthropic.Anthropic(api_key=args.api_key)

    print(f"\n📻 Génération du lot de sweepers ({BATCH_SIZE}) — {TODAY}\n")
    index = load_index()

    fr_avoid = recent_references(index, "fr")
    en_avoid = recent_references(index, "en")

    fr_sweepers = gen_sweepers(client, "fr", BATCH_SIZE, fr_avoid, choose_themes(index, BATCH_SIZE))
    en_sweepers = gen_sweepers(client, "en", BATCH_SIZE, en_avoid, choose_themes(index, BATCH_SIZE))

    if args.apercu:
        for lang, lot in (("FR", fr_sweepers), ("EN", en_sweepers)):
            print(f"\n--- APERCU {lang} ---")
            for sw in lot:
                print(f"[{sw.get('theme', '')}] {sw['reference']}\n  {sw['text']}\n")
        return

    fr_clips = synth_language(fr_sweepers, "fr", VOICE_FR, OUT_FR_DIR, index)
    en_clips = synth_language(en_sweepers, "en", VOICE_EN, OUT_EN_DIR, index)

    save_index(index)

    copy_backup_clips(fr_clips, BATCH_DIR / "FR")
    copy_backup_clips(en_clips, BATCH_DIR / "EN")
    # Bibliotheque permanente : chaque lot s'ajoute, rien n'est efface
    copy_backup_clips(fr_clips, LIB_DIR / "FR")
    copy_backup_clips(en_clips, LIB_DIR / "EN")

    print(f"\n✅ Terminé. {len(fr_clips)} sweepers FR + {len(en_clips)} sweepers EN ajoutés.")
    print(f"   Individuels (RadioDJ) → {OUT_FR_DIR} / {OUT_EN_DIR}")
    print(f"   Historique             → {INDEX_PATH}")


if __name__ == "__main__":
    main()
