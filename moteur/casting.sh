#!/bin/bash
# sculpte le casting : ./casting.sh A B C D   (dans travail/)
for s in "$@"; do for q in ${QUI_LISTE:-JEANNE EMILE GASTON}; do echo "$s $q"; done; done | xargs -P2 -L1 bash -c 'ST=$0 QUI=$1 MESH=mesh_$0$1 python3 casting.py >log_$0$1 2>&1 || { echo "ECHEC $0 $1"; tail -3 log_$0$1; }'
