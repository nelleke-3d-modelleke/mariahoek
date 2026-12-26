#!/bin/bash
# alle vaste beelden naar renders/: camera, zon (richting,hoogte), belichting, formaat
cd "$(dirname "$0")"; printf '%s\n' "geheel 150,38 0 1400x1050" "foto2010 150,38 .05 1600x1400" "steenbergsestraat 60,42 0 1400x1050" "lievevrouwestraat 175,42 0 1400x1050" "erker 150,42 0 1400x1050" "ingang 140,40 0 1400x1050" "balkons 110,45 0 1400x1050" "topgevel 190,40 0 1400x1050" "dakkapel 95,40 0 1400x1050" "muurreclame 35,42 0 1050x1400" "lucht 150,42 0 1400x1050" "lucht_achter 260,42 0 1400x1050" "liftschacht 235,45 0 1400x1050" |
xargs -P 2 -L 1 sh -c './render.sh --camera $0 --zon $1 --licht=$2 --formaat $3 --samples ${SAMPLES:-64} >/dev/null 2>&1 && echo $0'
