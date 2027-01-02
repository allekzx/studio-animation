#!/bin/bash
# ./rendu7.sh dossier largeur debut fin port : par petites tranches, reprise si coupure
for((i=$3;i<$4;i+=30));do j=$((i+30));[ $j -gt $4 ]&&j=$4;for k in 1 2 3 4;do node film7_shot.js $1 $2 $i $j $5;ok=1;for((q=i;q<j;q++));do [ -f $1/$(printf %04d $q)_ok.png ]||ok=0;done;[ $ok = 1 ]&&break;sleep 3;done;done;echo FIN $3
