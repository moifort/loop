#!/bin/sh
# live + every agent, then the main session, then the corrections from the contradictors
W=/Users/thibaut/Code/loop/robot/archives/allege-20261225
rm -rf $W/neuf/project; cp -R $W/live/project $W/neuf/project
for a in base socle s1 s2 s3 bras avant-bras main principal corr/s1 corr/avant-bras; do cp $W/agents/$a/project/*.txt $W/neuf/project/; done
cp $W/agents/base/project/*.json $W/neuf/project/
rm -f $W/neuf/project/prise_charge_support.stl.txt
export PYTHONPATH=$W/w; cd $W/w; export PROJ=$W/neuf/project
for a in levres monteur; do ./run.sh $W/agents/corr/$a/refais.py > $W/ctl/corr-$a.txt 2>&1 & done; wait
grep -h Error $W/ctl/corr-*.txt && exit 1
cp $W/agents/corr/levres/project/*.txt $W/agents/corr/monteur/project/*.txt $W/neuf/project/
PROJ=$W/neuf/project ./run.sh $W/agents/corr/fiches.py
echo '{"title": "Pièces allégées, vis reprises", "reason": "Alléger l’ossature, ouvrir l’accès aux câbles et remettre les vis dans la matière."}' > $W/neuf/project/change.json
