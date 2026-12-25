#!/bin/sh
# the corrected project from the published one: base (../../thermique-cablage), then body, arm and head. About 30 s. Folder: $A/$D/project (D=neuf2 ./neuf.sh builds beside a check that still reads neuf)
set -e; A=${A:-/Users/thibaut/Code/loop/robot/archives/montage-20261225}; D=${D:-neuf}; cd "$(dirname "$0")"; S=$PWD
cd ../../thermique-cablage/source; NEUF=$A/$D/project ./run.sh ecrire.py | tail -1; mkdir -p $A/$D/pd; cp geo.pkl $A/$D/; for f in chassis palier_roue equerre_pied; do cp $A/base3/pd/$f.stl $A/$D/pd/; done
for f in visserie_socle; do $A/w/pd.sh $A/$D/project --only $f.part --stl $A/$D/pd/$f.stl 2>&1 | grep '^"\|ERROR'; done
cd $S; PROJ=$A/$D/project ./run.sh corrige.py
