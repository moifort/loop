#!/bin/sh
# Prépare le Raspberry Pi 5 de Nano : logiciel, droits, USB à pleine puissance, garde des roues, chien de garde. Peut se relancer.
set -e
cd "$(dirname "$0")"
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv sync --python 3.12 --extra pi
sudo usermod -aG dialout,gpio,video,input "$USER"
grep -q '^usb_max_current_enable=1' /boot/firmware/config.txt || echo 'usb_max_current_enable=1' | sudo tee -a /boot/firmware/config.txt >/dev/null
sudo mkdir -p /etc/systemd/system.conf.d
sudo tee /etc/systemd/system/nano-garde.service >/dev/null <<FIN
[Unit]
Description=Garde des roues de Nano : leur relais s'ouvre quand le programme meurt
StartLimitIntervalSec=0
[Service]
Type=notify
User=$USER
SupplementaryGroups=gpio
RuntimeDirectory=nano
WorkingDirectory=$PWD
ExecStart=$PWD/.venv/bin/python -m nano_s.garde
ExecStopPost=-/usr/bin/pinctrl set 24 op dl
WatchdogSec=2
Restart=always
RestartSec=0
[Install]
WantedBy=multi-user.target
FIN
sudo systemctl daemon-reload && sudo systemctl enable nano-garde
printf '[Manager]\nRuntimeWatchdogSec=2s\n' | sudo tee /etc/systemd/system.conf.d/nano.conf >/dev/null
for c in nano-s nano-check nano-ids nano-bouge nano-calibrer nano-essai-servo nano-essai-levier; do sudo ln -sf "$PWD/.venv/bin/$c" /usr/local/bin/$c; done
echo "C’est prêt. Le Raspberry Pi redémarre : reconnecte-toi dans une minute."
sudo reboot
