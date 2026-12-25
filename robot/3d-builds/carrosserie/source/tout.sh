#!/bin/sh
./run.sh habille.py 2>&1 | tail -4 | cut -c1-900 && ./run.sh fils.py 2>&1 | grep rayons && ./run.sh verif.py 2>&1 | grep -E "CONTACT|BLOQUE|OK|Error" | cut -c1-330
