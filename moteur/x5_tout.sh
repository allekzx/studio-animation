#!/bin/bash
# refait l'extrait [a,b[ par tranches : images puis finition ; reprise si coupure
for((i=$1;i<$2;i+=12));do j=$((i+12));[ $j -gt $2 ]&&j=$2;for k in 1 2 3 4;do node extrait_shot.js x6 1080 $i $j && python3 x5_post.py x6 $i $j && [ -f x6/$(printf %04d $((j-1)))_ok.png ] && break;sleep 3;done;rm -f x6/*_{cle,contre,coul,nor,pro,obj}.png.$1 ;for((q=i;q<j;q++));do rm -f x6/$(printf %04d $q)_{cle,contre,coul,nor,pro,obj}.png;done;done;echo FIN
