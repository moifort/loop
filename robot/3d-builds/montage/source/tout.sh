#!/bin/sh
# every gesture with every hand, three at a time
for g in ${G:-saisir tournevis molette tirer pousser debrancher}; do for t in petite moyenne grande; do echo "$g $t"; done; done | xargs -P 3 -L 1 sh -c './run.sh gestes.py $0 $1' > out/journal.txt 2>&1
