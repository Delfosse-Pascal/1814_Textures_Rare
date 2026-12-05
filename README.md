# Atelier de Travail 2026 — site statique local

<!-- bloc-github:debut -->
> 📦 **Dépôt GitHub de la collection « 1814_Textures_Rare »** — fichiers texte uniquement ; les médias restent sur le site.

- 🌐 **Site en ligne** : <https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/1814_Textures_Rare/index.html>
- 💾 **En local** : copiez le dossier complet (avec les médias) et double-cliquez sur `index.html`.

## 📁 Contenu du dossier

| Dossier | Contenu (premier niveau) |
|---|---|
| racine | HTML : 1 · images : 1 · code : 1 · sous-dossiers (non versionnés) : 3 |
| `1814_Textures_Rare/` | HTML : 1 · sous-dossiers (non versionnés) : 12 |
| `assets/` | code : 2 |
| `musique/` | HTML : 2 · audio : 9 |

## 🚫 Ce que ce dépôt GitHub contient (et ne contient pas)

- Seuls les **fichiers texte** (HTML, CSS, JS, JSON, Markdown, TXT, scripts) de la racine et des sous-dossiers directs sont versionnés, 10 Mo maximum par fichier.
- **Ne sont pas versionnés** : images, audio, vidéos, polices, curseurs, PDF et ebooks, archives, exécutables, ainsi que tous les sous-dossiers de 2e niveau et plus.
- Un clone du dépôt ne contient donc pas les médias : la consultation complète se fait en ligne ou avec une copie locale du dossier.
<!-- bloc-github:fin -->


Inventaire navigable des dossiers de travail de Pascal :
- **1 814 textures rares**, rangées par matière en **12 tiroirs** ;
- **9 morceaux** de musique.

Le site est écrit en HTML, CSS et JavaScript purs, sans framework. Il s'ouvre directement depuis le
disque (`file://`) et fonctionne **sans connexion Internet**.

Charte visuelle : **chambre sourde** (salle anéchoïque).
- Ambiance : immersive, nocturne, expérimentale et discrète, avec des textes toujours lisibles.
- Couleurs : noir acoustique, bleu onde, violet bas, blanc écran, cuivre câble.
- Décor : au centre, une tête artificielle de prise de son, entourée d'ondes dessinées en couches
  fines. Autour : panneaux absorbants, micro dans l'oreille, câble cuivre.

---

## 1. Ouvrir le site

1. Double-cliquer sur **`index.html`**, à la racine du dossier `Atelier_De_Travail_2026`.
2. Le site s'ouvre dans le navigateur par défaut (Chrome, Edge ou Firefox récents).

Aucun serveur ni aucune installation n'est nécessaire.

---

## 2. Structure

```
Atelier_De_Travail_2026/
├── index.html                    ← accueil (analyseur de spectre)
├── README.md                     ← ce fichier
├── generer_site.py               ← script qui (re)génère toutes les pages
├── curseur voulu.jpg             ← image modèle du curseur animé (conservée)
├── assets/
│   ├── site.css                  ← charte, thèmes, 9 polices, tiroirs, spectre, pistes, curseur
│   └── site.js                   ← barre d'outils, lightbox, curseur, lecteur, filtre
├── 1814_Textures_Rare/
│   ├── index.html                ← table de mixage : une piste par tiroir
│   ├── Bois/                     index.html → page-5.html   (248)
│   ├── Briques et Façades/       index.html → page-4.html   (170)
│   ├── Béton, Bitume et Routes/  index.html → page-4.html   (189)
│   ├── Carrelage et Pavés/       index.html → page-6.html   (286)
│   ├── Curiosités et Gourmandises/ index.html               (42)
│   ├── Métal/                    index.html → page-5.html   (201)
│   ├── Papier, Plastique et Mousse/ index.html, page-2.html (51)
│   ├── Pierre et Roche/          index.html → page-4.html   (161)
│   ├── Sols Naturels/            index.html → page-4.html   (167)
│   ├── Tissus, Cuir et Fibres/   index.html → page-4.html   (162)
│   ├── Traces et Imperfections/  index.html, page-2.html    (88)
│   └── Végétal/                  index.html                 (49)
└── musique/
    ├── index.html                ← galerie d'écoute (9 pistes)
    ├── lecteur.html              ← lecteur indépendant (fenêtre à part)
    └── *.mp3
```

Le site compte **46 pages** :
- 1 accueil ;
- 1 table de mixage ;
- 42 pages de tiroirs ;
- 1 page musique ;
- 1 lecteur.

Navigation :
- **Pagination** : au-delà de 50 éléments, la page est scindée, avec *Précédent / Suivant* et
  les numéros de page.
- **Fil d'Ariane** (Accueil › 1814 Textures Rare › Métal) : il apparaît sous chaque bandeau.

---

## 3. Classement en tiroirs

Le classement se fait sur **deux niveaux**.

**1. Les grands tiroirs, qui sont des sous-dossiers.** Les noms suivent la convention ambientCG
(`Metal030.png`, `Granite003A.png`…) : la matière est écrite dans le nom. Les 1 814 textures ont
ainsi été rangées de façon fiable dans 12 sous-dossiers (Bois, Métal, Pierre et Roche…). Elles ont
été déplacées, pas copiées, et gardent leur nom d'origine.

**2. Les sous-tiroirs repliables, dans chaque page.** Les images y sont regroupées selon leur
matière exacte, déduite du nom de fichier. Exemples :
- dans **Métal** : Caillebotis, Clôtures, Cotte de mailles, Feuille d'aluminium, Grille, Métal brut,
  Métal peint, Panneaux solaires, Plaques d'égout, Rouille, Tôle larmée, Tôle ondulée…
- dans **Bois** : Aggloméré, Bambou, Bardage, Bois brut, Bois peint, Écorce, Liège, Parquet, Planches…

Fonctionnement des sous-tiroirs :
- chacun est un bloc `<details>` qui s'ouvre et se ferme d'un clic sur son intitulé ;
- l'intitulé affiche le nom et le nombre d'éléments ;
- si un sous-tiroir continue sur la page suivante, l'intitulé l'indique (ex. « 2 éléments sur 9 ») ;
- ils sont classés par ordre alphabétique ;
- les éléments d'un même sous-tiroir se suivent d'une page à l'autre ;
- un fichier qui n'entre dans aucune catégorie connue irait dans « **Divers** », toujours en dernier.
  Aujourd'hui, aucun fichier n'y est.

---

## 4. Fonctionnalités

### Barre d'outils
Elle se trouve sous le menu des réseaux sociaux, centrée et sur une seule ligne, dans cet ordre :

| Bouton | Effet |
|---|---|
| **♫ Musique** (rectangulaire, multicolore) | Ouvre le lecteur dans une **fenêtre indépendante nommée**, réutilisée si elle est déjà ouverte. La musique continue pendant la navigation. Jamais de lecture automatique. |
| **Aa Police** | Fait défiler **9 polices** : **Calligraphie** (Segoe Script, par défaut), Signal (Bahnschrift), Console (Consolas), Georgia, Segoe, Trebuchet, Constantia, Candara et Palatino. Ce sont des polices Windows, qui fonctionnent hors-ligne, avec une police de repli si l'une manque. |
| **⌂ Accueil** | Retour à `index.html` (chemin relatif). |
| **◐ Mode clair / sombre** | Thème **sombre par défaut**. Le thème clair rallume la lumière. |

- Le thème et la police choisis sont **mémorisés** (localStorage) et conservés d'une page à l'autre.
- Tout accès à localStorage est protégé : s'il est bloqué, le site fonctionne avec les valeurs par défaut.
- Sur un écran étroit, seules les icônes restent visibles : la barre tient toujours sur une ligne.

### Accueil : l'analyseur de spectre
La grille de miniatures aux formes variées est abandonnée. Chaque tiroir devient **une barre d'un
analyseur de spectre** :
- la **hauteur** de la barre dépend du nombre de textures ;
- la barre est une colonne de LED segmentée, avec un repère de crête qui sautille ;
- le **visuel** du tiroir (sa première texture) flotte au-dessus. Au survol, il s'élève et la barre
  s'illumine ;
- le **nom** est écrit verticalement sur une étiquette « écran blanc », le nombre d'éléments
  s'affiche dessous ;
- les deux dernières barres mènent à la **musique** et au **lecteur** ;
- sur téléphone, les barres deviennent des **vumètres horizontaux**.

Au-dessus, le bandeau montre la tête artificielle au centre, avec ses ondes en couches fines et
des cercles qui se propagent.

### Table de mixage (`1814_Textures_Rare/index.html`)
Chaque grand tiroir est une **piste de logiciel de montage son** :
- en-tête avec le nom, le nombre d'éléments et des touches M/S décoratives ;
- timeline avec 12 échantillons posés sur une forme d'onde ;
- tête de lecture qui défile en continu.

### Pages des tiroirs (galeries)
- Grille adaptative, rangée en **sous-tiroirs repliables** (section 3).
- Sous chaque élément : nom, format, **taille** (Ko/Mo) et **dimensions** (largeur × hauteur),
  plus un lien de téléchargement.
  - **Ces informations sont calculées à la génération** et écrites en dur dans le HTML : en
    `file://`, le JavaScript ne peut pas les lire de façon fiable.
- **Lightbox** :
  - un clic sur une miniature l'agrandit en plein écran ;
  - ← et → passent à l'élément précédent ou suivant ;
  - **Échap** ou un clic à côté la ferme ;
  - seuls les éléments visibles sont parcourus (ceux des sous-tiroirs repliés ou filtrés sont ignorés).
- **Filtre** par nom (ex. « Granite »), sur la page en cours.
- **Quatre présentations** alternent d'une page à l'autre :
  - *socle* : cartes rondes, échantillons qui pivotent ;
  - *mousse* : bord en pyramides de mousse acoustique ;
  - *écran* : fines lignes de balayage ;
  - *câblage* : grandes cartes à liseré cuivre.
- Chaque page a aussi son propre bandeau (découpe, couleur d'accent, ondes, étiquette « CANAL »).

### Musique
- Une carte par piste : lecteur HTML5, nom, taille et **durée** (calculée à la génération en lisant
  l'en-tête du MP3), plus un lien de téléchargement.
- `musique/lecteur.html` : liste des pistes, boutons Précédente / Suivante, enchaînement automatique.
  Il n'a volontairement **pas** de barre d'outils : un clic sur « Accueil » dans cette fenêtre
  couperait la musique.
- Si le navigateur bloque les fenêtres pop-up, le lecteur s'ouvre dans l'onglet courant.
  Autorisez les pop-up pour ce site, sinon la musique s'arrête quand on change de page.

### Curseur animé (modèle : `curseur voulu.jpg`)
Il est fabriqué en JS/CSS et appliqué à toutes les pages, lecteur compris :
- **couleurs de `curseur voulu.jpg`** : rouge et orange, à la demande de Pascal, à la place du
  bleu et du violet de la charte ;
- **anneau en pointillés** fin et lumineux (halo néon), **rouge**, qui tourne lentement autour du
  point de la souris. Il vire à l'**orange** au survol d'un lien ou d'une image ;
- **petits points lumineux** rouges et orange qui flottent à l'intérieur de l'anneau ;
- **traînée de particules floues** (bokeh) de tailles variées, alternant rouge et orange.
  Elles s'estompent et rétrécissent en 0,3 à 0,7 seconde ;
- en thème clair, le rouge est plus foncé pour rester visible ;
- **discret au repos** (anneau atténué, aucune particule), plus vivant en mouvement ;
- le **point actif** est au centre exact de l'anneau, et un clic émet une petite gerbe de particules.

Contraintes respectées :
- l'overlay est en `pointer-events: none`. Vérifié : un clic réel traverse le curseur et ouvre la barre visée ;
- l'animation passe par `requestAnimationFrame` ;
- le curseur est désactivé sur écran tactile : on y garde le doigt et le comportement normal ;
- il reste **toujours actif à la souris**, même quand les **« Effets d'animation » de Windows sont
  coupés**. C'est le cas sur ce PC : une version précédente se désactivait alors, et le curseur
  restait invisible. Pour le retrouver à l'identique, il n'y a rien à régler.

**Pour les futurs curseurs :**
- une forme centrale géométrique simple, fine et lumineuse (anneau, losange, onde…) ;
- un léger mouvement continu (rotation ou pulsation) ;
- une traînée de particules qui se dissipe ;
- 2 ou 3 couleurs de la charte, une lueur douce plutôt que des contours durs ;
- presque invisible au repos ;
- un point actif au centre exact de la forme.

### Accessibilité
Quand `prefers-reduced-motion` est actif (Windows : Paramètres → Accessibilité → Effets visuels →
« Effets d'animation » désactivé), les animations de décor sont figées : spectre, ondes, fondus.
Le curseur animé, lui, reste actif à la demande de Pascal.

---

## 5. Ressources externes

Chaque page charge, dans l'ordre du cahier des charges :
- `style.css` et `basedusite.css` ;
- puis `script.js` et `menu.js` ;
- le tout hébergé sur `filedn.eu`, avec le canonical et les favicons.

Les liens des réseaux sociaux s'ouvrent dans un nouvel onglet avec `rel="noopener"`.

- **Avec Internet :**
  - `menu.js` ajoute le menu principal du site au-dessus de la barre d'outils, centré ;
  - `script.js` ajoute les icônes au menu des réseaux sociaux.
- **Sans Internet :** ces fichiers échouent silencieusement, et cela ne bloque rien.
  - Le menu des réseaux sociaux garde un style local (fond bleu, centré).
  - Le menu principal n'apparaît pas.
  - Tout le reste fonctionne.
- **Centrage protégé :** des règles locales plus spécifiques, avec `!important` sur le centrage et
  les couleurs de lisibilité, empêchent les CSS distantes d'écraser le menu social ou la barre d'outils.
- **Démarrage sans attente :** `assets/site.js` n'attend pas `menu.js`. Les boutons utilisent la
  délégation d'événements, donc ils restent actifs après que `menu.js` a réécrit le `<header>`.

---

## 6. Curseurs Windows (.cur / .ani)

Le dossier ne contient aucun fichier `.cur` ou `.ani`. Le curseur du site est celui de la section 4 :
il est dessiné par la page et n'a rien à installer.

Si vous ajoutez un dossier de curseurs puis relancez le script (section 7), une **page dédiée**
sera créée. Elle contiendra :
- la liste des fichiers ;
- la mention **« Clic droit → Enregistrer sous »** pour télécharger chaque curseur ;
- l'installation pas à pas : **Paramètres → Bluetooth et appareils → Souris → Paramètres
  supplémentaires de la souris → onglet Pointeurs → Parcourir** ;
- l'utilisation : Appliquer, Enregistrer un modèle, revenir au jeu « Windows par défaut ».

---

## 7. Mettre à jour le site

Les pages sont produites par `generer_site.py` (Python 3). Pour les dimensions des images, il
utilise **Pillow** s'il est installé ; sinon, la colonne affiche « — ». Après avoir ajouté ou
supprimé des fichiers, lancez :

```
python generer_site.py
```

Le script :
- parcourt tous les dossiers et sous-dossiers ;
- calcule taille, dimensions et durées ;
- range chaque image dans son sous-tiroir ;
- pagine par 50 ;
- refait l'accueil (spectre) et la table de mixage ;
- **supprime les pages HTML d'anciennes générations devenues inutiles** (`index.html`,
  `page-N.html`, `lecteur.html` non reproduits). Il ne touche jamais aux médias, et affiche la liste
  des fichiers supprimés.

**Nouvelles textures :** déposez-les dans le bon grand tiroir de `1814_Textures_Rare`. Leur
sous-tiroir est déduit automatiquement du nom. Un préfixe inconnu les place dans « Divers ».

`assets/site.css` et `assets/site.js` sont écrits à la main : le script ne les modifie pas.

---

## 8. Contrôles effectués

Les tests ont été faits avec Chrome, en `file://`, avec et sans Internet.

- **Les 46 pages**, une par une, à 1280 px et à 390 px : menu social et barre d'outils centrés,
  barre sur une seule ligne, aucun débordement.
- Menu `menu.js` centré quand il est chargé.
- Boutons :
  - Musique, Police (cycle complet des 9 polices), Accueil et Thème fonctionnent ;
  - la police et le thème sont conservés d'une page à l'autre (Palatino choisie sur l'accueil,
    retrouvée sur « Pierre et Roche » p.3).
- Musique : la piste continue après un changement de page et un nouveau clic sur « Musique ».
- Lightbox : clic, ← →, Échap, clic à côté. Elle ignore bien les sous-tiroirs repliés.
- Sous-tiroirs : repli et dépliage fonctionnels. 1 814 textures classées, 0 dans « Divers ».
- Durées MP3 calculées à la génération : identiques à celles mesurées par le navigateur, à une seconde près.
- Curseur :
  - créé avec un anneau et 3 points, `pointer-events: none` ;
  - discret au repos ;
  - présent et animé même quand « réduire les animations » est actif, comme sur ce PC (vérifié sur
    l'accueil, la table de mixage, une page de tiroir, la musique et le lecteur) ;
  - un clic réel le traverse.
- Pages et liens : 0 lien cassé, 0 page orpheline, 0 erreur JavaScript.
- Contraste texte/fond d'au moins 5:1 dans les deux thèmes.
- **Nettoyage :** aucun ancien fichier généré à supprimer. Les pages d'avant avaient déjà été
  retirées du dossier. `curseur voulu.jpg` est conservé (modèle du curseur, pas un fichier généré).
- **Non testés :** Firefox et Edge (pas d'automatisation disponible sur ce poste).
