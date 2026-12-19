#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_resume_creole.py — Rezime nouvèl semèn nan an kreyòl (chak vandredi 17h)
Radio Sources de Vie

- Li nouvèl yo ki te ranmase pandan semèn nan (content/news/*_{date}.json, 5 dènye jou)
- Ekri yon rezime an KREYÒL AYISYEN ak Claude. Priyorite: Chrétien + Sport.
- Entwodiksyon ak konklizyon FIKS (yon ti varyasyon chak semèn, menm sans).
- Odyo ak vwa klone Souvenan (menm sistèm ak sermon/priyè).

Rezilta:
  content/resume_creole/{date}.json   -> tèks la
  audio/resume_creole/{date}.mp3      -> odyo a
  Nouvelles/Radio SDV Rezime Kreyol/resume_creole.mp3  -> kopi pou RadioDJ

Itilizasyon: python generate_resume_creole.py --api-key "<CLE_ANTHROPIC>"
"""
import anthropic, json, argparse, re, random
from datetime import datetime, timedelta
from pathlib import Path
import rsdv_voix

# ======================================================================
#  REGLAJ DIRE A (chanje yon sèl liy sa a lè w vle pase sou YouTube)
#  - Desanm (sou RadioDJ)         : "court"  -> ~5 minit
#  - Lè w kòmanse sou YouTube     : "long"   -> ~10 minit
# ======================================================================
DUREE = "court"   # "court" (~5 min)  |  "long" (~10 min)

REGLAGES = {
    "court": {"mots": "600 a 750 mots", "max_tokens": 1800, "chretien_sport": "3 a 4", "monde_haiti": "2"},
    "long":  {"mots": "1300 a 1500 mots", "max_tokens": 3500, "chretien_sport": "5 a 6", "monde_haiti": "3 a 4"},
}
R = REGLAGES[DUREE]

TODAY = datetime.now().strftime("%Y-%m-%d")

# Vwa klone Souvenan (menm kle ak sermon nan rsdv_voix.py)
VOIX = "sermon"

# ---- Entwodiksyon FIKS (ak kèk ti varyasyon, menm sans, valide pa Souvenan) ----
INTROS = [
    "Bonjou frè ak sè nou yo, kelkeswa kote nou ye nan mond lan! Byenveni nan rezime nouvèl semèn nan sou Radio Sources de Vie. Mwen la avèk ou pou nou gade ansanm gwo nouvèl ki make semèn sa a.",
    "Bonjou frè ak sè nou yo, kelkeswa kote nou ye nan mond lan! Se yon gwo plezi pou nou akeyi ou nan rezime nouvèl semèn nan sou Radio Sources de Vie. Ann gade ansanm sa ki pi enpòtan ki pase semèn sa a.",
    "Bonjou frè ak sè nou yo, kelkeswa kote nou ye nan mond lan! Byenveni sou Radio Sources de Vie pou rezime gwo nouvèl semèn nan. Mete w alèz, n ap fè yon ti tou nan sa ki make semèn sa a ansanm.",
    # --- Ajoute 2026-12-19 : lòt fason pou kòmanse byenveni a (ansyen yo rete) ---
    "Bonswa frè ak sè nou yo! Byenveni nan rezime nouvèl semèn nan sou Radio Sources de Vie. Mwen kontan retwouve nou pou nou gade ansanm gwo nouvèl ki make semèn sa a.",
    "Chè zanmi yo, kelkeswa kote nou ye nan mond lan, bonjou! Byenveni sou Radio Sources de Vie pou rezime nouvèl semèn nan. Ann gade ansanm sa ki te make semèn sa a.",
    "Bonswa tout moun! Se avèk anpil plezi nou retwouve nou sou Radio Sources de Vie pou rezime nouvèl semèn nan. Chita byen, n ap pase an revi sa ki te make semèn sa a.",
    "Lapè Seyè a avèk nou tout, kelkeswa kote nou ye! Byenveni nan rezime nouvèl semèn nan sou Radio Sources de Vie. Ann gade ansanm gwo nouvèl semèn sa a.",
]
OUTROS = [
    "Mèsi dèske ou te pran tan pou swiv nou. Se te rezime semèn nan sou Radio Sources de Vie. Ke Bondye beni ou, epi n ap tann ou semèn pwochèn!",
    "Men sa ki te make semèn nan. Mèsi dèske ou te la avèk nou sou Radio Sources de Vie. Ke Bondye akonpaye ou, epi n ap retwouve nou semèn pwochèn!",
    "Se konsa nou fèmen rezime semèn nan sou Radio Sources de Vie. Mèsi pou fidelite ou. Ke Bondye beni ou ak tout fanmi ou, epi n ap tann ou semèn pwochèn!",
]

MOIS_FR = {1:"janvye",2:"fevriye",3:"mas",4:"avril",5:"me",6:"jen",7:"jiyè",
           8:"out",9:"septanm",10:"oktòb",11:"novanm",12:"desanm"}

SYSTEM = (
    "Ou se yon prezantatè radyo kretyen ki pale kreyòl ayisyen natif natal, "
    "cho e klè, pou Radio Sources de Vie. "
    "TRÈ ENPÒTAN: ekri nan yon kreyòl ayisyen KORÈK ak ESTANDA (òtograf ofisyèl IPN). "
    "Pa envante mo. Pa melanje franse ak kreyòl nan yon menm mo. "
    "Sèvi ak mo kreyòl ki egziste vre — si ou pa fin sèten de yon mo, chwazi yon fason pi senp "
    "ak pi natirèl pou di menm bagay la. "
    "Tradwi non pwòp ak tèm teknik yo yon fason yon Ayisyen ap konprann fasil. "
    "Ekri SÈLMAN an kreyòl ayisyen (okenn fraz an franse, okenn fraz an angle). "
    "Radio a vize Ayisyen toupatou — an Ayiti kou nan dyaspora. "
    "Pa janm sipoze moun k ap koute a rete nan yon sèl peyi. "
    "Ton an: pwofesyonèl, cho, natirèl, tankou yon vrè jounal radyo — pa yon lis tit. "
    "Li byen chak fraz nan tèt ou pou asire w li sonnen tankou yon moun k ap pale kreyòl toutbon. "
    "Tèks la ap li pa yon vwa sentetik: EKRI TOUT CHIF AN LÈT an kreyòl "
    "(pa egzanp: sèz an, swasanndis, kat san, de mil vennsis) — pa janm mete chif tankou 16 oswa 2026. "
    "Ekri non peyi yo an kreyòl (Lafrans, Kanada, Etazini, Brezil). "
    "Evite fraz kalke sou franse: di 'nan men' pa 'de men', 'li montre' pa 'li montre ke'. "
    "Òtograf kòrèk: fwod (pa frod), elimine (pa eliminen), swasanndis, tenm (pou yon timb lapòs)."
)


def jours_semaine(n=5):
    """Retounen dat 5 dènye jou yo (jodi a plis 4 jou anvan)."""
    base = datetime.now()
    return [(base - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(n)]


def get_articles(categorie, max_articles=12):
    """Ranmase tit+desc atik yon kategori sou tout semèn nan."""
    lignes = []
    vus = set()
    for d in jours_semaine(5):
        f = Path(f"content/news/{categorie}_{d}.json")
        if not f.exists():
            continue
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        for a in data.get("articles", []):
            titre = (a.get("title") or "").strip()
            if not titre or titre in vus:
                continue
            vus.add(titre)
            desc = (a.get("desc") or "").strip()
            src = (a.get("source") or "").strip()
            ligne = f"- {titre}"
            if src:
                ligne += f" ({src})"
            if desc:
                ligne += f" — {desc[:200]}"
            lignes.append(ligne)
            if len(lignes) >= max_articles:
                break
        if len(lignes) >= max_articles:
            break
    return "\n".join(lignes) if lignes else None


def gen_intro(client):
    """Ekri yon byenveni FRÈ chak semèn, ak fòmil Souvenan an kòm modèl.
    Si sa echwe, retounen yon entwodiksyon nan lis fiks la (INTROS)."""
    modeles = "\n".join(f"- {x}" for x in INTROS)
    prompt = f"""Ekri YON SÈL byenveni kout (2 a 3 fraz) pou rezime nouvèl semèn nan sou Radio Sources de Vie.

MODÈL (fòmil Souvenan an — kenbe menm sans, menm chalè, menm eleman yo):
{modeles}

REGLEMAN:
- Kenbe eleman yo: salitasyon pou frè ak sè yo, "kelkeswa kote nou ye nan mond lan", non Radio Sources de Vie, ak "rezime nouvèl semèn nan".
- CHANJE fason ou kòmanse (pa toujou "Bonjou frè ak sè nou yo") ak mo yo, pou li pa sanble ak lòt semèn yo.
- Kreyòl ayisyen KORÈK. Okenn franse. Pa mete chif.
- PA mete gwo tit yo, PA mete nouvèl, PA mete konklizyon. Se sèlman byenveni an.

Bay SÈLMAN tèks byenveni an."""
    try:
        msg = client.messages.create(
            model="claude-sonnet-5-5", max_tokens=400,
            system=SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        t = "".join(getattr(b, "text", "") or "" for b in msg.content if getattr(b, "type", None) in ("text", None)).strip()
        t = nettoyer(t)
        mots = len(t.split())
        if 15 <= mots <= 90 and "Radio Sources de Vie" in t:
            return t
        print(f"  [AVERTISSEMENT] Byenveni jenere pa bon ({mots} mo) — n ap itilize lis fiks la.")
    except Exception as e:
        print(f"  [AVERTISSEMENT] Byenveni pa jenere ({e}) — n ap itilize lis fiks la.")
    return random.choice(INTROS)


def gen_corps(client):
    """Jenere kò rezime a (san entwo/outro — sa yo fiks)."""
    chretien = get_articles("chretien", 14)
    sport    = get_articles("sport", 12)
    monde    = get_articles("monde", 8)
    haiti    = get_articles("haiti", 8)

    prompt = f"""Ekri KÒ yon rezime radyo an KREYÒL AYISYEN pou gwo nouvèl SEMÈN nan
(semèn ki fini {TODAY}). Se pou Radio Sources de Vie.

ENPÒTAN — longè: {R['mots']} antou pou tout kò a.

ESTRIKTI AK PRIYORITE (nan lòd sa a):
1) NOUVÈL KRETYEN YO — priyorite, {R['chretien_sport']} nouvèl, avèk yon ti kontèks
2) ESPÒ — priyorite (sitou foutbòl ayisyen ak Grenadye yo), {R['chretien_sport']} nouvèl
3) NOUVÈL NAN MOND LAN — {R['monde_haiti']} nouvèl
4) NOUVÈL AYITI — {R['monde_haiti']} nouvèl

ATIK KRETYEN SEMÈN NAN:
{chretien or "(pa gen)"}

ATIK ESPÒ SEMÈN NAN:
{sport or "(pa gen)"}

ATIK MOND SEMÈN NAN:
{monde or "(pa gen)"}

ATIK AYITI SEMÈN NAN:
{haiti or "(pa gen)"}

REGLEMAN:
- SÈLMAN kreyòl ayisyen. Okenn franse, okenn angle nan fraz yo.
- PA mete okenn salitasyon ni "bonjou" ni "byenveni" — entwodiksyon an deja fèt.
- PA mete okenn konklizyon ni "mèsi" ni "orevwa" — konklizyon an ap vini apre.
- Kòmanse ak GWO TIT SEMÈN NAN: yon sèl fraz kout pou chak nan 4 pati yo (kretyen, espò, mond lan, Ayiti), tankou gwo tit yon jounal. Louvri ak "Men gwo tit semèn nan:" (oswa menm sans lan). Chak gwo tit dwe soti nan yon nouvèl ki nan lis atik yo.
- APRE gwo tit yo, devlope chak nouvèl nan menm lòd la (kretyen, espò, mond lan, Ayiti) e kòmanse ak: "Ann kòmanse ak nouvèl kretyen yo."
- Fè tranzisyon natirèl ant chak pati (pa egzanp: "Ann pase nan espò a...", "Nan mond lan...", "An Ayiti menm...").
- Rete fidèl ak sa atik yo di. Pa envante okenn fè.
- Site non sous yo tanzantan pou kredibilite.
- Ekri non pwòp yo jan yo dwe pwononse (pa egzanp: Grenadye, FIFA, Konkakaf).
- PA okenn mak markdown (pa gen **, #, _). PA okenn tit seksyon an majiskil.
- Tèks pale fen, tankou yon vrè jounal radyo.

Bay SÈLMAN tèks pale a."""

    msg = client.messages.create(
        model="claude-sonnet-5-5",
        max_tokens=R["max_tokens"],
        thinking={"type": "between_tools"},
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    # Recuperer TOUT le texte (en ignorant un eventuel bloc 'thinking').
    morceaux = []
    for bloc in msg.content:
        t = getattr(bloc, "text", None)
        btype = getattr(bloc, "type", None)
        if t and (btype == "text" or btype is None):
            morceaux.append(t)
    texte = "\n".join(morceaux).strip()
    if not texte:
        # Diagnostic clair si rien ne sort
        types = [getattr(b, "type", "?") for b in msg.content]
        print(f"  [AVERTISSEMENT] Aucun texte renvoye. Blocs recus: {types}, stop_reason={getattr(msg,'stop_reason','?')}")
    return texte


def corriger_kreyol(t):
    """Aplike koreksyon ki nan corrections_kreyol.json (mo pa mo, san touche lòt mo)."""
    f = Path("corrections_kreyol.json")
    if not f.exists():
        return t
    try:
        corr = json.loads(f.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"  [AVERTISSEMENT] corrections_kreyol.json pa lizib: {e}")
        return t
    for mal, bon in sorted(corr.items(), key=lambda kv: -len(kv[0])):
        if mal.startswith("_"):
            continue
        t = re.sub(r'(?<![\wÀ-ÿ])' + re.escape(mal) + r'(?![\wÀ-ÿ])', bon, t)
    return t


def nettoyer(t):
    t = re.sub(r'\*\*(.*?)\*\*', r'\1', t)
    t = re.sub(r'\*(.*?)\*', r'\1', t)
    t = t.replace('*', '').replace('#', '').replace('_', ' ')
    return t.strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-key", required=True, help="Cle Anthropic")
    parser.add_argument("--texte-seulement", action="store_true",
                        help="Jenere tèks la sèlman, san odyo (pou tès)")
    parser.add_argument("--force", action="store_true",
                        help="Re-jenere menm si fichye a deja egziste")
    args = parser.parse_args()

    out_json = Path(f"content/resume_creole/{TODAY}.json")
    out_mp3  = Path(f"audio/resume_creole/{TODAY}.mp3")

    if (not args.force) and out_json.exists() and out_mp3.exists() and out_mp3.stat().st_size > 1000:
        print(f"[SKIP] Rezime kreyòl deja jenere pou {TODAY} (itilize --force pou refè l)")
        return

    print(f"\n[RSDV] Rezime nouvèl semèn nan an kreyòl — {TODAY}  (dire: {DUREE})\n")

    client = anthropic.Anthropic(api_key=args.api_key)

    print("[GEN] Jenere kò tèks la (Claude)...")
    corps = corriger_kreyol(nettoyer(gen_corps(client)))

    intro = gen_intro(client)
    outro = random.choice(OUTROS)
    texte_complet = f"{intro}\n\n{corps}\n\n{outro}"
    mots = len(texte_complet.split())
    print(f"[OK] Tèks jenere — {mots} mo")

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps({
        "title": f"Rezime Nouvèl Semèn nan (Kreyòl) — {TODAY}",
        "date": TODAY, "langue": "ht", "duree": DUREE,
        "intro": intro, "corps": corps, "outro": outro,
        "texte": texte_complet, "text": texte_complet, "content": texte_complet, "mots": mots,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Tèks sove -> {out_json}")

    # Sove tou yon kopi .txt lizib
    out_txt = Path(f"content/resume_creole/{TODAY}.txt")
    out_txt.write_text(texte_complet, encoding="utf-8")

    if args.texte_seulement:
        print("[STOP] Mòd tèks sèlman — pa gen odyo.")
        return

    print("[TTS] Jenere odyo ak vwa klone Souvenan...")
    moteur, ko, sec = rsdv_voix.parler(texte_complet, VOIX, str(out_mp3), repli_gtts=False)
    print(f"[OK] Odyo -> {out_mp3}  ({ko} Ko, {sec/60:.1f} min, moteur {moteur})")

    # Kopi pou RadioDJ
    dest = Path("Nouvelles/Radio SDV Rezime Kreyol")
    dest.mkdir(parents=True, exist_ok=True)
    import shutil
    src_final = out_mp3 if out_mp3.exists() else out_mp3.with_suffix(".wav")
    if src_final.exists():
        shutil.copy(str(src_final), str(dest / "resume_creole.mp3"))
        print(f"[OK] Kopi pou RadioDJ -> {dest/'resume_creole.mp3'}")

    print(f"\n[DONE] Rezime kreyòl semèn nan fini pou {TODAY}")


if __name__ == "__main__":
    main()
