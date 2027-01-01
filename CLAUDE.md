# Studio « Les oies du palier » — mode d'emploi

Série d'animation 3D verticale (1080x1920, 30 i/s, plus de 60 s) pour TikTok @mr.automatisation.
**Changement du 2026-12-28 : Alex ne veut pas d'une série sans fin sur les oies. Chaque vidéo a sa propre idée, ses personnages et son décor (horreur sans sang, belles histoires, humour). La partie « Univers » ci-dessous ne vaut que pour les épisodes 01 et 02.**
Le script et le style des personnages se valident avant la fabrication.
Rythme voulu : 2 vidéos par semaine. **Rien n'est publié sans un « ok » d'Alex sur la vidéo et sa légende.**

## Univers
- Un palier d'immeuble, deux portes : Marcel (petit, moustachu, robe de chambre, épuisé) et Léo (grand, roux, mauvais menteur).
- Règle : chaque mensonge fait apparaître une oie chez le voisin. Une idée nouvelle par épisode, chute qui reboucle sur le début.
- Style : film d'animation. Peau translucide, vrais poils et plumes, fond flou, mouvements à ressort. Le décor garde le même niveau de détail que les personnages.
- À éviter : le nez qui pousse, le look Roblox, les marques, les vraies personnes.

## Fabriquer un épisode
1. Copier `episodes/01-oies` vers `episodes/NN-nom`.
2. `voices.py` : la liste `SC` contient répliques, pauses et évènements. Viser 62 à 75 s. Lancer, puis relire la transcription affichée : une réplique mal comprise se reformule. Les mots anglais s'écrivent comme ils se prononcent (« pule » pour « pull »).
3. `film.js` : `SH` = plans caméra, `poseA` = Marcel, `poseZ` = Léo, puis oies et textes. Les poses sont des cibles, `bake` crée le mouvement.
4. `audio.py` : bruitages et musique, calés sur les évènements.
5. `./installer.sh NN-nom` (2 min), puis `python3 voices.py` dans `travail/`.
6. Avant le rendu : `node shot.js 1.2 5 10 ...` et regarder les images (serveur : `python3 -m http.server 8123` dans `travail/`).
7. `./rendre.sh`, à relancer jusqu'à TERMINE (environ 1 h ; les extraits déjà faits sont gardés). Mieux : `DUREE=7000 ./rendre.sh` en arrière-plan (1 h 15 à 1 h 30), en restant actif jusqu'à la fin, car une coupure perd les extraits en cours. Vider `travail/seg` avant un nouvel épisode. Toute modification de `film.js` impose de refaire les extraits touchés dans `travail/seg`.
8. `./assembler.sh nom-de-la-video`, puis contrôler des images de chaque scène.

## Publier (après le « ok » d'Alex sur cet épisode)
1. Dépôt public `allekzx/video-relais`, branche `publication` : un commit orphelin avec la vidéo seule (moins de 100 Mo).
2. Lien : `https://raw.githubusercontent.com/allekzx/video-relais/publication/<fichier>.mp4`.
3. Connecteur Windsor.ai, action TikTok `create_video_post`, compte Mr.Automatisation, étiquette IA activée. Ne jamais relancer sans vérifier l'historique des actions : risque de doublon.
4. Attendre que la vidéo apparaisse dans les données du compte (environ 5 min). Si la réponse vient du cache, changer les dates ou les champs demandés (ajouter `data_fetched_at`).
5. Vider le relais : `git push --force origin main:publication` (la suppression de branche échoue).
6. Noter la date et le lien dans le README de l'épisode.

## Épisodes déjà faits (ne pas refaire la même idée)
- 01 Les oies du palier : chaque mensonge envoie une oie chez le voisin.
- 02 La vérité : une vérité fait disparaître une oie ; Brigitte, la petite oie de Marcel, reste avec lui à la fin.
- 03 Le phare (horreur) : on demande à Nora d'éteindre le phare ; publié le 2026-12-29, https://www.tiktok.com/@mr.automatisation/video/7724803063877274919
- 04 8 h 12 (horreur, vue par des caméras) : il la supplie de ne pas prendre l'ascenseur, le lendemain il a tout oublié ; publié le 2027-01-01 à 20 h, https://www.tiktok.com/@mr.automatisation/video/7725916587110223143

Pour adapter la mise en scène, partir du `film.js` de l'épisode le plus proche. Répliques à éviter car mal prononcées : « Essaie », « Mens-moi », « une oie en moins », « T'as pas ».

## En cours
- 04 « 8 h 12 » : script validé (`episodes/04-8h12/SCRIPT.md`), images de Lina et M. Albin envoyées, style à valider avant fabrication. Six styles proposés le 2026-12-29 (`moteur/styles.sh` : FILM, PATE, FEUTRE, BOIS, VINYLE, CONTE) : Alex choisit. Refusés comme simples variantes de texture : Alex veut un vrai changement de direction artistique. Six DA proposées ensuite (`moteur/da.js`, `da_shot.js`, `planche_da.py`) : A bande dessinée, B console 1997, C papier plié, D formes pures, E cartoon 1930, F théâtre d'ombres. Puis cinq styles plus travaillés (`moteur/hall.js` = hall d'ascenseur réutilisable, `da2.js`, `da3.js`, `da2_shot.js`, finitions `da2_post.py`, `planche_da2.py`) : G immeuble en coupe, H caméra de surveillance, I gravure noir et rouge, J anime de nuit, K peinture animée. Alex penche pour H (« Caméra ça peut être pas mal »). Extrait test de 16 s envoyé : interphone, caméra du hall, caméra de cabine (`cam_voix.py`, `cam_film.js`, `cam_rendu.js` à 15 i/s en 540x960, `cam_son.py`, `cam_post.py`) ; très rapide à calculer (environ 6 min). Accord donné le 29/12 (« Oui vas-y »). Vidéo complète fabriquée (`episodes/04-8h12`), envoyée avec sa légende : validée le 29/12 (« Oui »), publiée le 1er janvier 2027 à 20 h ; copie de la vidéo sur la branche privée `livraison-8h12`.
- 05 « Les lettres jamais envoyées » : idée choisie par Alex le 2026-12-31. Script proposé (`episodes/05-lettres/SCRIPT.md`) et cinq directions artistiques envoyées (`moteur/lettres.js`, `lettres_2d.js`, `lettres_popup.js`, `lettres_post.py`) : attendre son choix de style et son accord sur le script. Personnage prêt : Jeanne (`STYLE=JEANNE VAR=PEINT`), polices libres à remettre dans `travail/pol/` (paquets npm @fontsource).
  - Le 31/12, Alex a répondu « Non moi je demandais d'autres modélisation des personnages dans le style film d'animation », « Plus ou moins de détails, plus travaillé etc » : les cinq directions ci-dessus sont écartées. Nouveau casting 3D (Jeanne, Émile, Gaston en pied) en quatre familles de formes et de détail : 1 très simple (ST=D), 2 rond et doux (A), 3 caricature (B), 4 élancé et très détaillé (C). Outils : `moteur/casting.sh A B C D` (sculpture, environ 2 min), `acteur.js` (personnage animable), `casting_shot.js`, `planche_casting.py`. Attendre son choix.
  - Alex, le 31/12 à 10 h 14 : « tu as changé les caractéristiques des personnages et pas le style de représentation, regarde les différents styles des films d'animations sur internet ». Envoyé ensuite : la même scène et les mêmes personnages (casting A) dans six rendus de films d'animation : 1 bande dessinée imprimée, 2 peinture, 3 carnet de croquis, 4 dessin éclairé, 5 marionnettes, 6 anime. Outils : `moteur/rendus.js` (couches), `rendus_shot.js`, `rendus_post.py` (environ 4 à 40 s par image), `planche_rendus.py`. Attendre son choix de rendu, puis de personnages, et son accord sur le script.
  - Alex, le 31/12 à 10 h 24 : « Inspiré toi des dessins animés pour modéliser les personnages et fais moi des variantes avec de vrais changements de DA c'est à dire des formes et personnages qui changent un peu physiquement ». Envoyé : six univers complets, personnages redessinés + décor déformé + rendu propre : 1 dessin animé télé (famille E, rendu `tele`), 2 cartoon années 50 (F, `cinquante`), 3 BD gros nez (G, `gros`), 4 anime (H, `anime`), 5 conte gothique (I, `stop`), 6 comics (K, `bd`). Fabrication : `./casting.sh E F G H I K` puis `./da3.sh 1200` (environ 4 min). Yeux et bouches dessinés animables dans `acteur.js` (`platYeux`, `platBouche`). Attendre son choix et son accord sur le script.
  - Alex a choisi l'univers 1, dessin animé télé (« Le 1 »), en demandant « essaye d'améliorer les détails ». Extrait test de 16 s fabriqué : Gaston frappe, Émile, Jeanne derrière le réverbère. Fichiers `episodes/05-lettres/extrait*.{py,js,sh}` (copiés dans travail/ : extrait_voix.py -> x5_voix.py, extrait_son.py -> x5_son.py, extrait_post.py -> x5_post.py) et `moteur/extrait.html`, `extrait_shot.js`. Voix : Gaston 5, Émile 8, Jeanne 0. Calcul : 15 dessins par seconde en 1080x1920, environ 5 s par image avec deux processus (20 min pour 16 s, donc environ 1 h 25 pour 68 s), plus la finition. Attendre son avis sur l'extrait et son accord sur le script avant la vidéo complète.
  - « Parfait » le 31/12 : vidéo complète de 62 s fabriquée et envoyée avec sa légende (`episodes/05-lettres/README.md`). Attendre son ok ; publication proposée mardi 5 janvier 2027 à 20 h.
  - Alex, le 31/12 à 14 h 07 : « Fais un effort sur les voix il faut que ça soit plus humain et plus d'intonation ». Pas d'ok pour publier. Essai envoyé (`moteur/dirige.py`, `episodes/05-lettres/essai_voix.py` : prises multiples et mélodie amplifiée). Meilleur moteur repéré : ZONOS3-Mini ou Small (Zyphra, Apache 2.0, français, émotions dirigées), mais huggingface.co est bloqué dans l'espace de travail et le connecteur n'autorise pas le lancement des démos : demandé à Alex d'autoriser le domaine.
  - Alex, le 31/12 à 14 h 31 : « Ok pour les voix » (après l'essai). Les 17 répliques refaites (`voix_dirigees.py` → f5_vd.py, `voix_pose.py` → f5_vp.py : même minutage, enveloppes des bouches et liste des images à refaire), vidéo refaite et renvoyée. Attendre son ok pour publier.
  - Alex, le 31/12 à 15 h 41 : les voix Supertonic ont un accent anglais et des défauts de prononciation. Il a choisi ZONOS3 (15 h 42) et envoyé à 16 h 38 une prise de Jeanne faite avec la démo `hugging-apps/zonos3-small` (`episodes/05-lettres/zonos_jeanne.wav`, tous les mots compris). Extrait envoyé avec cette voix. Manquent : j0, j7 et les autres personnages, demandés en une prise à plusieurs voix (`[speaker:N]` dans le texte et dans la description). Désormais, ne plus utiliser Supertonic pour les voix.
  - Alex, le 01/01 à 18 h 46 : prise à plusieurs voix (`episodes/05-lettres/zonos_autres.wav`, découpe avec `moteur/ecoute.py`). À garder : Émile e1 (8,76-10,50), e2 (11,32-12,32), jeune k0 (16,87-18,01), maman m0 (18,57-19,33). À refaire : Gaston (g0, g1 trop aigus, vers 300 Hz ; g2 dit avec la voix d'Émile) et la dame d0 (voix d'homme, 130 Hz). Une seule voix par essai est plus sûr. Il demande comment me donner accès à l'outil : connecteur personnalisé `https://huggingface.co/mcp?login` (le connecteur actuel porte gradio=none) et domaines `huggingface.co`, `*.hf.co`, `*.hf.space`.
  - 01/01 à 18 h 50 : Alex a ajouté le connecteur `Hugging_Face_Voix`, qui lance la démo (`dynamic_space` invoke, `hugging-apps/zonos3-small`, outil `zonos3_small_synthesize`, `seed`, `instructions` en anglais, `ref_audio` = adresse d'un audio déjà produit par la démo). Gaston (seed 3), dame (seed 1) et Jeanne j0/j7 (copie de sa voix, seed 0) sont fabriqués, mais `*.hf.space` est encore bloqué : liens donnés à Alex pour qu'il renvoie les fichiers. Voix de Jeanne : son texte, seed 0, « As typed » redonne sa prise de 15,4 s.
  - 01/01 à 18 h 59 : domaines autorisés, téléchargement des voix possible. Toutes les répliques sont en ZONOS3 (`voix_zonos.py`, prises `zonos_*.wav` et `g5.wav` = Gaston seed 5). Limite gratuite ZeroGPU : environ 8 essais par jour. Garder ces prises comme voix de référence. Vidéo complète avec ces voix envoyée le 01/01 vers 19 h 45 : validée par Alex le 01/01 à 20 h 03 (« Oui » à la vidéo, la légende et l'horaire) : publication programmée mardi 5 janvier 2027 à 20 h ; copie sur la branche privée `livraison-lettres`.
- 06 « Le GPS a peur » : idée choisie par Alex le 2027-01-01. Trois séries de fins refusées, puis Alex a donné la sienne (boucle : il se voit dans la maison, entre, puis voit sa propre voiture arriver). Script version 2 (`episodes/06-gps/SCRIPT.md`) : attendre son accord, puis envoyer des images de style. Publication visée vendredi 8 janvier 2027. En réserve : La minute en trop, Place 14, La boulangère, L'ombre en retard, Les minutes perdues, Le banc de 17 h, Le chat porte plainte, Le nuage.
- Idée écartée : « Les objets trouvés », trop proche de courts-métrages existants.

## Consignes d'Alex pour les histoires (2026-12-28)
- Horreur : ne pas montrer le danger, ça fait plus peur. Le suggérer : traces, sons, objets déplacés, réactions.
- Genres qu'il veut : le « bug dans la réalité » ; une personne qui agit bizarrement puis, quand on la recroise, a tout oublié ; et les belles histoires.
- Voix : du jeu et de l'intensité (souffle, peur, hésitations, volume), jamais un ton robotique.

## Leçons
- « Variantes de style / de modélisation / de DA » pour Alex = les mêmes personnages reconnaissables, mais redessinés comme dans des dessins animés différents : formes du corps, yeux, nez, mains, décor ET rendu changent ensemble. Ni un simple filtre, ni une autre histoire, ni seulement d'autres textures.
- Ouvrir sur l'image la plus forte dans la première seconde, avec un texte qui pose une question ; relancer toutes les 8 à 10 s.
- Matières : `matieres.py` crée les textures (relief, brillance, usure sortis de la même cause), `surf()` dans `m2.js` les applique. Toute nouvelle surface passe par là.
- Mouvements : les yeux partent avant la tête, la tête avant le corps ; les mains visent des points fixes de la pièce ; les cheveux suivent avec retard.
- Une seule horloge pour la lumière (`TOUR` dans `voices.py`) : images, pas et sons s'y calent.
- Blender (`pip install bpy`) fonctionne ici mais demande environ 18 s par image en demi-résolution sans carte graphique : réservé aux images fixes.
- Mains : orientations toujours en quaternions (`ORI(doigts, paume)` dans `film.js` de 03), jamais en angles d'Euler animés, sinon le poignet fait un tour complet. Une main se lève avant de quitter ou de saisir un objet, elle ne le traverse pas. Contrôler chaque geste à 15 i/s avant l'envoi.
- Changer de style = changer la direction artistique entière (construction des corps, dessin du visage, décor, lumière, rendu de l'image), pas seulement les textures.
- Rendu par `film5_shot.js` : la première image après un changement de décor ou un redémarrage a une lumière fausse (personnage pâle) ; le script rend donc deux images à blanc. Contrôler avec `scint.py`. Ne pas lancer de calcul lourd pendant deux rendus parallèles (mémoire).
- Un bras au repos (`null`) dépasse sous le manteau de Jeanne : toujours donner une cible aux mains.
