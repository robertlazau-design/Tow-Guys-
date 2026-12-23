cd /home/claude/film; mkdir -p gl
for c in A B C D E F G H I J K L M N O P Q R S T U V W X Y Z 0 1 2 3 4 5 6 7 8 9 '&' - "'"; do
 n=$(printf '%d' "'$c"); [ -f gl/$n.png ] && continue
 python3 load.py "{\"rows\":[\"$c\"],\"out\":\"/home/claude/film/gl/$n.png\",\"pct\":200,\"spp\":56,\"size\":$1,\"font\":\"/home/claude/film/saira50i.ttf\",\"x0\":980,\"y0\":638.8,\"x1\":1392,\"crop\":[930,440,1120,660]}" >/dev/null 2>&1; echo $c; done; echo ALLDONE
