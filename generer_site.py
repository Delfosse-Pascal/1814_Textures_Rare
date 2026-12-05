"""Génère le site statique local : accueil « analyseur de spectre », sommaires « pistes »
et galeries paginées.

Usage : python generer_site.py   (travaille dans le dossier du script)
Relancer après tout ajout/suppression de fichiers ou de dossiers.
"""
import html
import math
import re
import struct
import unicodedata
from pathlib import Path
from urllib.parse import quote

try:  # dimensions des images ; sans Pillow, la colonne affiche « — »
    from PIL import Image
except ImportError:
    Image = None

BASE = Path(__file__).resolve().parent
PAR_PAGE = 50
IGNORER = {"assets", ".git", ".claude"}

TYPES = {
    "image": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".avif"},
    "audio": {".mp3", ".ogg", ".wav", ".m4a", ".flac", ".aac"},
    "video": {".mp4", ".webm", ".ogv", ".mov"},
    "curseur": {".cur", ".ani"},
    "police": {".otf", ".ttf", ".woff", ".woff2"},
    "3d": {".glb", ".gltf", ".obj", ".fbx", ".stl"},
}
LIBELLES = {"image": "images", "gif": "GIF animés", "texture": "échantillons", "audio": "pistes audio",
            "video": "vidéos", "curseur": "curseurs", "police": "polices", "3d": "modèles 3D"}
ICONES = {"image": "▣", "gif": "▶", "texture": "◍", "audio": "♫", "video": "▶", "curseur": "➶", "police": "Aa",
          "3d": "◇", "hub": "⌗"}
# couleurs des barres et des pistes : bleu onde, violet bas, cuivre câble, blanc écran
TEINTES = [("#1557b0", "#4fa8ff"), ("#5b3fc4", "#a98bff"), ("#8a4a12", "#d9945a"), ("#4a5a78", "#eef3ff")]

e = html.escape
ECRITS = set()  # pages produites par cette génération (sert au nettoyage final)


def ecrire(chemin, texte):
    chemin.write_text(texte, encoding="utf-8")
    ECRITS.add(chemin.resolve())


def type_de(p):
    ext = p.suffix.lower()
    return next((t for t, exts in TYPES.items() if ext in exts), None)


def taille(n):
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} Ko".replace(".", ",")
    return f"{n / 1024 / 1024:.2f} Mo".replace(".", ",")


def dims_image(f):
    """« L × H px » lu dans le fichier (en file://, le navigateur ne peut pas le fournir avant affichage)."""
    if Image is None:
        return "—"
    try:
        with Image.open(f) as im:
            return f"{im.width} × {im.height} px"
    except Exception:
        return "—"


MP3_DEBITS = {1: [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320],
              2: [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]}
MP3_FREQ = {3: [44100, 48000, 32000], 2: [22050, 24000, 16000], 0: [11025, 12000, 8000]}


def duree_mp3(f):
    """Durée d'un MP3 (couche III) : en-tête Xing/Info/VBRI si présent, sinon débit constant. None si illisible."""
    data = f.read_bytes()
    i = 0
    if data[:3] == b"ID3":  # balise ID3v2, taille « synchsafe »
        i = 10 + ((data[6] & 0x7F) << 21 | (data[7] & 0x7F) << 14 | (data[8] & 0x7F) << 7 | (data[9] & 0x7F))
    while i < len(data) - 4:
        if data[i] == 0xFF and data[i + 1] & 0xE0 == 0xE0:
            ver, br_i, sr_i = (data[i + 1] >> 3) & 3, data[i + 2] >> 4, (data[i + 2] >> 2) & 3
            if ver != 1 and 0 < br_i < 15 and sr_i < 3 and (data[i + 1] >> 1) & 3 == 1:
                break
        i += 1
    else:
        return None
    mpeg1 = ver == 3
    sr, par_trame = MP3_FREQ[ver][sr_i], (1152 if mpeg1 else 576)
    mono = (data[i + 3] >> 6) == 3
    off = i + 4 + ((17 if mono else 32) if mpeg1 else (9 if mono else 17))
    if data[off:off + 4] in (b"Xing", b"Info") and data[off + 7] & 1:
        return struct.unpack(">I", data[off + 8:off + 12])[0] * par_trame / sr
    v = data.find(b"VBRI", i, i + 64)
    if v > 0:
        return struct.unpack(">I", data[v + 14:v + 18])[0] * par_trame / sr
    return (len(data) - i) * 8 / (MP3_DEBITS[1 if mpeg1 else 2][br_i] * 1000)


def fmt_duree(sec):
    if not sec:
        return "durée inconnue"
    t = round(sec)
    return f"{t // 60} min {t % 60:02d} s"


# Sous-catégories des tiroirs, déduites du préfixe ambientCG du nom de fichier (« Metal030.png » → Métal brut).
CATEGORIES = {
    "Rock": "Roche", "Rocks": "Rochers", "Granite": "Granit", "Marble": "Marbre", "Onyx": "Onyx",
    "Travertine": "Travertin", "Terrazzo": "Terrazzo", "Lava": "Lave",
    "Metal": "Métal brut", "MetalPlates": "Plaques de métal", "PaintedMetal": "Métal peint",
    "DiamondPlate": "Tôle larmée", "CorrugatedSteel": "Tôle ondulée", "MetalWalkway": "Caillebotis",
    "Rust": "Rouille", "SheetMetal": "Tôle fine", "Chainmail": "Cotte de mailles", "Foil": "Feuille d'aluminium",
    "Grate": "Grille", "Pipe": "Tuyaux", "ManholeCover": "Plaques d'égout", "Rails": "Rails",
    "SolarPanel": "Panneaux solaires", "Fence": "Clôtures",
    "Wood": "Bois brut", "WoodFloor": "Parquet", "Planks": "Planches", "PaintedWood": "Bois peint",
    "WoodSiding": "Bardage", "Bark": "Écorce", "Chipboard": "Aggloméré", "Bamboo": "Bambou",
    "TreeEnd": "Rondins coupés", "WoodChips": "Copeaux", "Logs": "Bûches", "Cork": "Liège",
    "Bricks": "Briques", "PaintedBricks": "Briques peintes", "Facade": "Façades", "RoofingTiles": "Tuiles de toit",
    "ThatchedRoof": "Chaume", "Plaster": "Plâtre", "PaintedPlaster": "Plâtre peint", "Wallpaper": "Papier peint",
    "OfficeCeiling": "Faux plafond",
    "Tiles": "Carrelage", "PavingStones": "Pavés", "PavingEdge": "Bordures", "TactilePaving": "Dalles podotactiles",
    "Porcelain": "Porcelaine", "GlazedTerracotta": "Terre cuite émaillée",
    "Concrete": "Béton", "Asphalt": "Bitume", "Road": "Route", "RoadLines": "Marquage au sol",
    "Pathway": "Allées", "TireTracks": "Traces de pneus", "Sign": "Panneaux",
    "Ground": "Terre et sol", "Gravel": "Gravier", "Snow": "Neige", "Ice": "Glace", "Moss": "Mousse végétale",
    "Grass": "Herbe", "Clay": "Argile", "PineNeedles": "Aiguilles de pin", "Footsteps": "Empreintes",
    "LeafSet": "Feuilles", "Leaf": "Feuille", "Foliage": "Feuillage", "ScatteredLeaves": "Feuilles éparses",
    "FlowerSet": "Fleurs", "StickSet": "Brindilles",
    "Fabric": "Tissu", "Leather": "Cuir", "Carpet": "Moquette", "Tatami": "Tatami", "Rope": "Corde",
    "Net": "Filet", "Wicker": "Osier",
    "Paper": "Papier", "Cardboard": "Carton", "Plastic": "Plastique", "Tape": "Ruban adhésif",
    "Sticker": "Autocollant", "Foam": "Mousse", "AcousticFoam": "Mousse acoustique", "Styrofoam": "Polystyrène",
    "Rubber": "Caoutchouc", "Sponge": "Éponge", "ChewingGum": "Chewing-gum",
    "Leaking": "Coulures", "SurfaceImperfections": "Imperfections", "Fingerprints": "Traces de doigts",
    "Smear": "Bavures", "Scratches": "Rayures", "Chip": "Éclats", "Paint": "Peinture",
    "ChristmasTreeOrnament": "Boules de Noël", "FoodCrossSectionSet": "Aliments en coupe", "Pizza": "Pizza",
    "Candy": "Bonbons", "CookieSet": "Biscuits", "ShellSet": "Coquillages", "Shells": "Coquilles",
    "Ivory": "Ivoire", "ScrewSet": "Vis",
}


def categorie(f):
    """Nom du tiroir d'un fichier ; « Divers » s'il n'entre dans aucune catégorie connue."""
    m = re.match(r"([A-Za-z]+?)(\d+[A-Za-z]?)?$", f.stem)
    return CATEGORIES.get(m.group(1), "Divers") if m else "Divers"


def tri_naturel(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.name)]


def url(chemin):
    return "/".join(quote(part) for part in Path(chemin).parts)


def joli(nom):
    """Titre lisible d'un dossier : « 1814_Textures_Rare » → « 1814 Textures Rare »."""
    return re.sub(r"\s+", " ", nom.replace("_", " ")).strip()


def head(titre, root):
    return f"""<!DOCTYPE html>
<html lang="fr" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(titre)}</title>
<script>try{{var d=document.documentElement;d.setAttribute('data-theme',localStorage.getItem('theme')||'dark');d.setAttribute('data-font',localStorage.getItem('uifont')||'0')}}catch(x){{}}</script>
<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js"></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>
<link rel="stylesheet" href="{root}assets/site.css">
</head>"""


def haut(root):
    return f"""<nav class="social-menu">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>
<header>
  <div class="toolbar" role="toolbar" aria-label="Barre d'outils">
    <button type="button" class="tb-btn tb-music" data-action="music" title="Ouvrir le lecteur dans une fenêtre indépendante">♫ <span class="tb-label">Musique</span></button>
    <button type="button" class="tb-btn tb-font" data-action="font" title="Changer la police de l'interface">Aa <span class="tb-label">Police : Calligraphie</span></button>
    <a class="tb-btn tb-home" href="{root}index.html" title="Retour à l'accueil">⌂ <span class="tb-label">Accueil</span></a>
    <button type="button" class="tb-btn tb-theme" data-action="theme" title="Basculer clair / sombre">◐ <span class="tb-label">Mode clair</span></button>
  </div>
</header>"""


def bas(root):
    return f'<script src="{root}assets/site.js"></script>\n</body>\n</html>\n'


def ondes(graine):
    """Ondes dessinées en couches fines + cercles qui se propagent depuis le centre du bandeau."""
    chemins = []
    for k, (coul, amp, per) in enumerate((("#4fa8ff", 14, 100), ("#a98bff", 9, 70), ("#d9945a", 6, 130))):
        y = 30 + k * 6
        d = f"M0 {y}" + "".join(f" Q{x + per / 4:.0f} {y - amp if (x // (per // 2) + graine) % 2 else y + amp} {x + per / 2:.0f} {y}"
                                for x in range(0, 1800, per // 2))
        chemins.append(f'<path d="{d}" stroke="{coul}" stroke-opacity=".55"/>')
    return ('<i class="ripple"></i><i class="ripple"></i><i class="ripple"></i>'
            f'<svg class="ondes" viewBox="0 0 1400 60" preserveAspectRatio="none" aria-hidden="true">{"".join(chemins)}</svg>')


def ariane(rel):
    """Fil d'Ariane : Accueil › parent › dossier (liens relatifs vers les sommaires parents)."""
    parts = rel.parts
    liens = [f'<a href="{"../" * len(parts)}index.html">Accueil</a>']
    for k, nom in enumerate(parts[:-1]):
        liens.append(f'<a href="{"../" * (len(parts) - k - 1)}index.html">{e(joli(nom))}</a>')
    liens.append(e(joli(parts[-1])))
    return '<p class="crumbs">' + " › ".join(liens) + "</p>"


def sous_dossiers(d):
    return sorted((p for p in d.iterdir() if p.is_dir() and p.name not in IGNORER and not p.name.startswith(".")),
                  key=tri_naturel)


def nom_page(i):
    return "index.html" if i == 1 else f"page-{i}.html"


def pager(i, n):
    if n == 1:
        return ""
    nums = sorted({1, n, *range(max(1, i - 2), min(n, i + 2) + 1)})
    out, prec = [], 0
    if i > 1:
        out.append(f'<a href="{nom_page(i - 1)}" rel="prev">‹ Précédent</a>')
    for k in nums:
        if k - prec > 1:
            out.append('<span>…</span>')
        out.append(f'<span class="current" aria-current="page">{k}</span>' if k == i
                   else f'<a href="{nom_page(k)}">{k}</a>')
        prec = k
    if i < n:
        out.append(f'<a href="{nom_page(i + 1)}" rel="next">Suivant ›</a>')
    return f'<nav class="pager" aria-label="Pagination">{"".join(out)}</nav>'


def carte(f, t):
    src = quote(f.name)
    nom = e(f.name)
    if t in ("image", "gif", "texture"):
        mesure = dims_image(f)
    elif t == "audio":
        mesure = "Durée : " + fmt_duree(duree_mp3(f) if f.suffix.lower() == ".mp3" else None)
    else:
        mesure = '<span class="dims">…</span>'  # vidéo : dimensions lues par le lecteur intégré
    infos = (f'<strong>{e(f.stem)}</strong><span class="meta">{f.suffix.lower()[1:].upper()} · '
             f'{taille(f.stat().st_size)} · {mesure}</span>'
             f'<a class="meta" href="{src}" download>Télécharger</a>')
    if t in ("image", "gif", "texture"):
        media = f'<img src="{src}" alt="{e(f.stem)}" loading="lazy" decoding="async" data-lb data-name="{nom}">'
    elif t == "video":
        media = f'<video src="{src}#t=0.5" controls preload="metadata"></video>'
    else:
        media = f'<div class="disc" aria-hidden="true"><span>♫</span></div><audio src="{src}" controls preload="metadata"></audio>'
    return f'<article class="media-card" data-name="{nom}">{media}{infos}</article>'


INTROS = {
    "image": "Planche « {d} ». Cliquez une image pour l'agrandir en plein écran, ← → pour passer à la suivante, "
             "Échap pour revenir dans le silence.",
    "gif": "Bobine « {d} » : des animations qui tournent en boucle. Cliquez pour agrandir, Échap pour revenir.",
    "texture": "Tiroir « {d} » : chaque échantillon de matière est posé sur son socle, dans le noir de la chambre sourde, "
               "et rangé dans un sous-tiroir selon sa matière exacte — cliquez un intitulé pour le replier ou le déplier. "
               "Cliquez un échantillon pour l'agrandir (← → pour passer au suivant, Échap ou clic à côté pour refermer).",
    "audio": "Les pistes du dossier « {d} ». Écoutez-les ici, ou ouvrez le lecteur indépendant "
             "(bouton Musique) : il continue de jouer pendant que vous naviguez dans le site.",
    "video": "Vidéos du dossier « {d} », lisibles directement dans la page.",
    "curseur": "Curseurs du dossier « {d} », prêts à installer sous Windows.",
    "police": "Fichiers de polices du dossier « {d} ».",
    "3d": "Modèles 3D du dossier « {d} ». Téléchargez-les pour les ouvrir dans votre logiciel 3D "
          "(Visionneuse 3D de Windows, Blender…).",
}


def liste(grp):
    return '<ul class="file-list">' + "".join(
        f'<li><a href="{quote(f.name)}">{e(f.name)}</a> — {taille(f.stat().st_size)}</li>' for f in grp) + "</ul>"


def page_galerie(dossier, fichiers, t, rang):
    rel = dossier.relative_to(BASE)
    root = "../" * len(rel.parts)
    images = t in ("image", "gif", "texture")
    if images:
        # tiroirs par ordre alphabétique français (accents ignorés), « Divers » toujours en dernier
        noms = sorted({categorie(f) for f in fichiers},
                      key=lambda c: unicodedata.normalize("NFD", c).encode("ascii", "ignore").lower())
        ordre = {c: k for k, c in enumerate(noms)}
        totaux = {c: sum(categorie(f) == c for f in fichiers) for c in ordre}
        fichiers = sorted(fichiers, key=lambda f: (categorie(f) == "Divers", ordre[categorie(f)], tri_naturel(f)))
    paquets = [fichiers[k:k + PAR_PAGE] for k in range(0, len(fichiers), PAR_PAGE)]
    n = len(paquets)
    for i, grp in enumerate(paquets, 1):
        debut = (i - 1) * PAR_PAGE
        if t in ("image", "gif", "texture", "audio", "video"):
            controles = '<div class="controls"><label>Filtrer <input type="search" id="filtre" placeholder="nom de fichier"></label>'
            if t == "audio":
                controles += '<button type="button" class="btn" data-action="music">Ouvrir le lecteur indépendant</button>'
            controles += "</div>"
            if images:
                tiroirs = {}
                for f in grp:
                    tiroirs.setdefault(categorie(f), []).append(f)
                corps = "".join(
                    f'<details class="tiroir" open><summary><span class="t-nom">{e(c)}</span>'
                    f'<span class="t-nb">{len(fs)} élément{"s" if len(fs) > 1 else ""}'
                    f'{f" sur {totaux[c]}" if totaux[c] != len(fs) else ""}</span></summary>'
                    f'<div class="media-grid">{"".join(carte(f, t) for f in fs)}</div></details>'
                    for c, fs in tiroirs.items())
            else:
                corps = f'<section class="media-grid">{"".join(carte(f, t) for f in grp)}</section>'
        elif t == "curseur":
            controles = ""
            corps = ('<p class="intro"><strong>Clic droit → Enregistrer sous</strong> sur le nom d\'un curseur pour le télécharger.</p>'
                     + liste(grp) +
                     '<h2>Installer un curseur sous Windows</h2><ol class="cursor-steps">'
                     '<li>Ouvrez <strong>Paramètres → Bluetooth et appareils → Souris → Paramètres supplémentaires de la souris</strong>.</li>'
                     '<li>Dans la fenêtre qui s\'ouvre, allez dans l\'onglet <strong>Pointeurs</strong>.</li>'
                     '<li>Sélectionnez le rôle à changer (Sélection normale, Occupé…) puis cliquez <strong>Parcourir</strong>.</li>'
                     '<li>Choisissez le fichier .cur ou .ani téléchargé, puis <strong>Ouvrir</strong>.</li></ol>'
                     '<h2>Utilisation après installation</h2><ul class="cursor-steps">'
                     '<li><strong>Appliquer</strong> : le curseur remplace aussitôt le pointeur.</li>'
                     '<li><strong>Enregistrer sous…</strong> : garde votre ensemble comme modèle, à choisir plus tard dans la liste « Modèle ».</li>'
                     '<li><strong>Revenir au jeu par défaut</strong> : choisissez le modèle « Windows par défaut (modèle système) » ou cliquez <strong>Par défaut</strong>, puis Appliquer.</li></ul>')
        else:
            controles, corps = "", liste(grp)
        pg = pager(i, n)
        titre = joli(dossier.name)
        intro = INTROS[t].format(d=e(titre))
        doc = (head(f"{titre} — page {i}/{n} — Atelier de Travail 2026", root)
               + f'\n<body class="layout-{t} v{(rang + i - 1) % 4}">\n{haut(root)}\n<main>\n'
               f'<div class="band">{ondes(rang + i)}<span class="tag">CANAL {rang + 1:02d} · {e(LIBELLES[t].upper())}</span>'
               f'<h1>{e(titre)}</h1><p>{len(fichiers)} {LIBELLES[t]} · page {i} sur {n} · '
               f'n° {debut + 1} à {debut + len(grp)}</p></div>\n'
               f'{ariane(rel)}\n<p class="intro">{intro}</p>\n{controles}\n{pg}\n{corps}\n{pg}\n</main>\n' + bas(root))
        ecrire(dossier / nom_page(i), doc)
    return n


def spectre(entrees, depuis):
    """Accueil : une barre de vumètre par tiroir, hauteur selon le nombre de fichiers."""
    def rel(p):
        return url(Path(p).relative_to(depuis) if depuis != Path(".") else p)
    maxi = max(x.get("nb", 1) for x in entrees)
    out = []
    for k, en in enumerate(entrees):
        c1, c2 = TEINTES[k % len(TEINTES)]
        h = 28 + 72 * math.sqrt(en.get("nb", 1) / maxi)
        vis = (f'<img class="ech" src="{rel(en["vignette"])}" alt="" loading="lazy">' if en.get("vignette")
               else f'<span class="icone" aria-hidden="true">{en["icone"]}</span>')
        attr = ' data-action="music"' if en.get("music") else ""
        out.append(f'<a class="barre" href="{rel(en["chemin"])}"{attr} style="--h:{h:.0f}%;--c1:{c1};--c2:{c2};--d:{k * 0.07:.2f}s" '
                   f'title="{e(joli(en["titre"]))} — {e(en["sous"])}"><span class="niveau"></span><span class="crete"></span>'
                   f'{vis}<span class="nom">{e(joli(en["titre"]))}</span><span class="nb">{en.get("affiche", en.get("nb"))}</span></a>')
    return f'<section class="spectre" aria-label="Tiroirs">{"".join(out)}</section>'


def pistes(entrees, depuis):
    """Sommaire : chaque tiroir est une piste de logiciel de montage, avec ses échantillons sur la timeline."""
    out = []
    for k, en in enumerate(entrees):
        c = TEINTES[k % len(TEINTES)][1]
        dossier = BASE / Path(en["chemin"]).parent
        echs = sorted((f for f in dossier.iterdir() if f.is_file() and type_de(f) == "image"), key=tri_naturel)
        pas = max(1, len(echs) // 12)
        imgs = "".join(f'<img src="{url((dossier / f.name).relative_to(BASE / depuis))}" alt="" loading="lazy">'
                       for f in echs[::pas][:12])
        out.append(f'<a class="piste" href="{url(Path(en["chemin"]).relative_to(depuis))}" style="--c:{c};--d:{k * 0.06:.2f}s">'
                   f'<span class="entete"><strong>{e(joli(en["titre"]))}</strong>'
                   f'<span class="meta"><span class="ms">M</span><span class="ms">S</span>{e(en["sous"])}</span></span>'
                   f'<span class="ligne"><span class="tete-lecture"></span>{imgs}</span></a>')
    return f'<section class="pistes" aria-label="Tiroirs">{"".join(out)}</section>'


def lecteur(dossier, pistes_audio):
    items = "".join(f'<li><button type="button" data-src="{quote(p.name)}">{e(p.stem)}</button></li>' for p in pistes_audio)
    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Lecteur — Atelier de Travail 2026</title>
<script>try{{var d=document.documentElement;d.setAttribute('data-theme',localStorage.getItem('theme')||'dark');d.setAttribute('data-font',localStorage.getItem('uifont')||'0')}}catch(x){{}}</script>
<link rel="stylesheet" href="../assets/site.css">
<style>
  body {{ padding: 16px; }}
  .player {{ max-width: 420px; margin: 0 auto; padding: 18px; background: var(--card) !important; color: var(--ink) !important; border: 1px solid var(--bg2); border-bottom: 3px solid #d9945a; border-radius: 14px; }}
  .player h1 {{ margin: 0 0 4px; font-size: 1.5rem; text-align: center; }}
  #titre {{ text-align: center; font-family: Consolas, monospace; font-weight: bold; }}
  audio {{ width: 100%; margin: 10px 0; }}
  .nav {{ display: flex; justify-content: center; gap: 8px; }}
  ol {{ padding-left: 24px; font-family: Bahnschrift, "Segoe UI", sans-serif; }}
  ol button {{ margin: 2px 0 !important; padding: 5px 10px !important; width: 100%; text-align: left; border: 1px solid var(--bg2) !important; border-radius: 999px !important; background: var(--bg2) !important; color: var(--ink) !important; font: inherit !important; cursor: pointer; }}
  ol button.on {{ background: #4fa8ff !important; color: #06070a !important; }}
</style>
</head>
<body>
<div class="player">
  <h1>♫ Lecteur</h1>
  <p class="meta" style="text-align:center">Cette fenêtre reste ouverte : la musique continue pendant la navigation.</p>
  <div id="titre">Choisissez une piste</div>
  <audio id="audio" controls preload="none"></audio>
  <div class="nav"><button type="button" class="btn" id="prec">‹ Précédente</button><button type="button" class="btn" id="suiv">Suivante ›</button></div>
  <ol id="liste">{items}</ol>
</div>
<script>
(function () {{
  var a = document.getElementById('audio'), btns = [].slice.call(document.querySelectorAll('#liste button')), i = -1;
  function jouer(k) {{
    if (!btns.length) return;
    i = (k + btns.length) % btns.length;
    btns.forEach(function (b, j) {{ b.classList.toggle('on', j === i); }});
    a.src = btns[i].getAttribute('data-src');
    document.getElementById('titre').textContent = btns[i].textContent;
    a.play().catch(function () {{}});
  }}
  btns.forEach(function (b, j) {{ b.addEventListener('click', function () {{ jouer(j); }}); }});
  document.getElementById('prec').addEventListener('click', function () {{ jouer(i - 1); }});
  document.getElementById('suiv').addEventListener('click', function () {{ jouer(i + 1); }});
  a.addEventListener('ended', function () {{ jouer(i + 1); }});
}})();
</script>
<script src="../assets/site.js"></script>
</body>
</html>
"""
    ecrire(dossier / "lecteur.html", doc)


SVG_TETE = (
    '<svg class="tete" viewBox="0 0 560 240" role="img" aria-label="Tête artificielle de prise de son binaurale, ondes autour de l\'oreille">'
    # panneaux absorbants en arrière-plan, à peine visibles
    + "".join(f'<path d="M{x} 0 L{x + 20} 20 L{x} 40 L{x + 20} 60 L{x} 80 L{x + 20} 100 L{x} 120 L{x + 20} 140 L{x} 160 L{x + 20} 180 L{x} 200 L{x + 20} 220 L{x} 240" '
              f'fill="none" stroke="#4fa8ff" stroke-opacity=".08"/>' for x in (10, 50, 90, 450, 490, 530))
    # ondes fines en couches de part et d'autre
    + "".join(f'<path d="M0 {y} Q60 {y - a} 120 {y} T240 {y}" fill="none" stroke="{c}" stroke-opacity=".35"/>'
              f'<path d="M320 {y} Q380 {y + a} 440 {y} T560 {y}" fill="none" stroke="{c}" stroke-opacity=".35"/>'
              for y, a, c in ((96, 18, "#4fa8ff"), (118, 10, "#a98bff"), (140, 24, "#d9945a"), (162, 8, "#4fa8ff")))
    # anneaux qui respirent autour de l'oreille
    + '<circle class="anneau" cx="268" cy="120" r="40" stroke="#4fa8ff" stroke-opacity=".6"/>'
      '<circle class="anneau b" cx="268" cy="120" r="70" stroke="#a98bff" stroke-opacity=".45"/>'
      '<circle class="anneau c" cx="268" cy="120" r="100" stroke="#d9945a" stroke-opacity=".3"/>'
    # tête artificielle de profil, sur son pied
    '<path d="M245 214 C230 170 215 122 230 86 C245 46 290 30 318 48 C335 60 340 80 338 92 L350 108 L340 114 '
    'C342 122 340 128 344 134 C338 140 342 146 336 152 C326 160 318 162 316 176 L320 214 Z" fill="#141822" stroke="#4fa8ff" stroke-opacity=".5"/>'
    '<rect x="268" y="214" width="24" height="26" fill="#1d2230"/>'
    # oreille avec capsule micro
    '<ellipse cx="268" cy="120" rx="9" ry="15" fill="#0b0d13" stroke="#a98bff" stroke-opacity=".8"/>'
    '<circle cx="268" cy="120" r="3.5" fill="#eef3ff"/>'
    # câble cuivre qui descend
    '<path d="M268 135 C260 175 300 190 296 240" fill="none" stroke="#d9945a" stroke-width="2"/>'
    '</svg>')


def sommaire(dossier, entrees, total, titre_page, intro, rang):
    """Sommaire d'un dossier qui ne contient que des sous-dossiers : présentation en pistes."""
    rel = dossier.relative_to(BASE)
    root = "../" * len(rel.parts)
    band = (f'<div class="band">{ondes(rang + 3)}<span class="tag">TABLE DE MIXAGE</span>'
            f'<h1>{e(titre_page)}</h1><p>{total}</p></div>')
    doc = (head(f"{titre_page} — Atelier de Travail 2026", root)
           + f'\n<body class="v{rang % 4}">\n{haut(root)}\n<main>\n{band}\n{ariane(rel)}\n'
           + f'<p class="intro">{intro}</p>\n{pistes(entrees, rel)}\n</main>\n' + bas(root))
    ecrire(dossier / "index.html", doc)


def accueil(barres, legende, total):
    band = (f'<div class="band hero">{ondes(1)}<span class="tag">CHAMBRE SOURDE · 2026</span>'
            f'<h1>L\'Atelier de Travail de Pascal</h1><p>{total}</p>{SVG_TETE}</div>')
    intro = ("Bienvenue dans la chambre sourde : un inventaire navigable, entièrement hors-ligne, de mes dossiers de "
             "travail. Au centre, la tête artificielle écoute ; autour d'elle, les ondes se dessinent en couches fines. "
             "Plus bas, l'<strong>analyseur de spectre</strong> : chaque barre est un tiroir, sa hauteur dit combien "
             "d'échantillons il contient. Survolez une barre pour voir son échantillon, cliquez pour l'ouvrir. "
             "Le bouton <strong>Musique</strong> ouvre un lecteur dans une fenêtre à part qui continue de jouer quand "
             "vous changez de page. Thème clair/sombre et police se règlent dans la barre d'outils et sont mémorisés.")
    doc = (head("L'Atelier de Travail de Pascal — Atelier de Travail 2026", "")
           + f'\n<body class="v0">\n{haut("")}\n<main>\n{band}\n<p class="intro">{intro}</p>\n'
           + '<p class="spectre-titre">ANALYSEUR DE SPECTRE · TIROIRS</p>\n'
           + f'{spectre(barres, Path("."))}\n<p class="spectre-legende">{legende}</p>\n</main>\n' + bas(""))
    ecrire(BASE / "index.html", doc)


def explorer(dossier, rang=0, textures=False):
    """Génère les pages sous `dossier` et renvoie sa barre (ou None si rien d'exploitable)."""
    textures = textures or "textur" in dossier.name.lower()
    fichiers = sorted((f for f in dossier.iterdir() if f.is_file() and type_de(f)), key=tri_naturel)
    rel = dossier.relative_to(BASE)
    if fichiers:
        compte = {}
        for f in fichiers:
            compte[type_de(f)] = compte.get(type_de(f), 0) + 1
        t = max(compte, key=compte.get)  # type dominant du dossier
        fichiers = [f for f in fichiers if type_de(f) == t]
        if t == "image" and textures:
            t = "texture"
        elif t == "image" and sum(f.suffix.lower() == ".gif" for f in fichiers) > len(fichiers) / 2:
            t = "gif"
        n = page_galerie(dossier, fichiers, t, rang)
        if t == "audio" and dossier.name == "musique":
            lecteur(dossier, fichiers)
        print(f"{rel}: {len(fichiers)} {LIBELLES[t]} -> {n} page(s)")
        return {"chemin": rel / "index.html", "titre": dossier.name, "type": t, "nb": len(fichiers),
                "vignette": rel / fichiers[0].name if t in ("image", "gif", "texture") else None, "icone": ICONES[t],
                "enfants": [], "sous": f"{len(fichiers)} {LIBELLES[t]} · {n} page{'s' if n > 1 else ''}"}
    enfants = [x for x in (explorer(s, rang + k + 1, textures) for k, s in enumerate(sous_dossiers(dossier))) if x]
    if not enfants:
        return None
    nb = sum(x["nb"] for x in enfants)
    sommaire(dossier, enfants, f"{nb} fichiers répartis en {len(enfants)} tiroirs", joli(dossier.name),
             f"Table de mixage du dossier « {e(joli(dossier.name))} » : chaque tiroir est une piste. "
             f"La timeline montre quelques échantillons ; cliquez une piste pour l'ouvrir "
             f"(pages de {PAR_PAGE} éléments).", rang)
    print(f"{rel}: sommaire de {len(enfants)} tiroirs")
    return {"chemin": rel / "index.html", "titre": dossier.name, "type": "hub", "nb": nb,
            "vignette": next((x["vignette"] for x in enfants if x["vignette"]), None), "icone": ICONES["hub"],
            "enfants": enfants, "sous": f"{nb} fichiers · {len(enfants)} tiroirs"}


def main():
    entrees = [x for x in (explorer(s, k) for k, s in enumerate(sous_dossiers(BASE))) if x]
    if not any(x["titre"] == "musique" and x["type"] == "audio" for x in entrees):
        raise SystemExit("Dossier 'musique' (mp3) introuvable : le bouton Musique n'aurait pas de cible.")
    barres, sommaires = [], []
    for x in entrees:  # les tiroirs des sommaires deviennent directement des barres
        if x["type"] == "hub":
            barres += x["enfants"]
            sommaires.append(x)
        else:
            barres.append(x)
    barres.append({"chemin": Path("musique/lecteur.html"), "titre": "Lecteur", "icone": "♫", "nb": 1, "affiche": "▶",
                   "sous": "fenêtre musicale persistante", "music": True})
    legende = " · ".join(f'Toute la collection « <a href="{url(x["chemin"])}">{e(joli(x["titre"]))}</a> » en table de mixage'
                         for x in sommaires) or "Chaque barre ouvre un tiroir."
    total = sum(x["nb"] for x in entrees)
    accueil(barres, legende, f"{total} fichiers à l'écoute, rangés en {len(barres) - 1} tiroirs.")
    print("index.html racine généré.")
    # Nettoyage : pages d'anciennes générations devenues inutiles (jamais les médias)
    supprimes = [p for p in BASE.rglob("*.html")
                 if "assets" not in p.relative_to(BASE).parts
                 and (p.name in ("index.html", "lecteur.html") or re.fullmatch(r"page-\d+\.html", p.name))
                 and p.resolve() not in ECRITS]
    for p in supprimes:
        p.unlink()
    print("Fichiers obsolètes supprimés :", ", ".join(str(p.relative_to(BASE)) for p in supprimes) or "aucun")


if __name__ == "__main__":
    main()
