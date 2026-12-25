#!/bin/sh
# the corrected project from the published one: base (../../thermique-cablage), then body, arm and head. About 2 min. Folder: $A/neuf/project
set -e; A=${A:-/Users/thibaut/Code/loop/robot/archives/montage-20261225}; cd "$(dirname "$0")"; S=$PWD
cd ../../thermique-cablage/source; NEUF=$A/neuf/project ./run.sh ecrire.py | tail -1; mkdir -p $A/neuf/pd; cp geo.pkl $A/neuf/; for f in chassis palier_roue equerre_pied; do cp $A/base3/pd/$f.stl $A/neuf/pd/; done
for f in visserie_socle ruban_batterie; do $A/w/pd.sh $A/neuf/project --only $f.part --stl $A/neuf/pd/$f.stl 2>&1 | grep '^"\|ERROR'; done
cd $S; PROJ=$A/neuf/project ./run.sh corrige.py
