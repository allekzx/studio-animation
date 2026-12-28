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

Pour adapter la mise en scène, partir du `film.js` de l'épisode le plus proche. Répliques à éviter car mal prononcées : « Essaie », « Mens-moi », « une oie en moins », « T'as pas ».

## En cours
- 03 Le phare (horreur) : Nora (`nora.py`, `nora.js`) et la créature. Portraits : `node portrait_shot.js n1 c2 ...`. En attente de validation du style et du script.
- Idée écartée : « Les objets trouvés », trop proche de courts-métrages existants.
