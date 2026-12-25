#!/bin/sh
# every joint over its whole travel, 3 at a time: courses.sh <live|neuf>
for j in j1 j2 j3 j4 j5 j6 j7; do echo $j; done | xargs -P 4 -I{} sh -c './run.sh balaye.py /Users/thibaut/Code/loop/robot/archives/allege-20261225/'$1'/project {} 2>/dev/null > /Users/thibaut/Code/loop/robot/archives/allege-20261225/ctl/course-'$1'-{}.txt'
