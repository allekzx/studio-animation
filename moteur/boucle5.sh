#!/bin/bash
# rend [a,b[ par tranches de 60 images, relance si coupure
for((i=$1;i<$2;i+=24));do j=$((i+24));[ $j -gt $2 ]&&j=$2;for k in 1 2 3 4;do node film5_shot.js f5 1080 $i $j $3 && break;sleep 3;done;done;echo FIN
