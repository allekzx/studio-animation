#!/bin/bash
# Variantes de style de Lina et M. Albin : ./styles.sh PATE FEUTRE BOIS VINYLE CONTE   (dans travail/)
for v in "$@"; do for p in LINA ALBIN; do (STYLE=$p VAR=$v MESH=mesh_${p}_$v python3 duo.py >log_${p}_$v 2>&1 || tail -4 log_${p}_$v)& done; wait; V=$v W=${W:-720} H=${H:-900} timeout 200 node duo_shot.js duo nuit; done
