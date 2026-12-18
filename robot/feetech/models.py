# /// script
# requires-python = ">=3.10"
# dependencies = ["rustypot==1.16.0"]
# ///
"""Offline model lookup only. No port is opened and no torque is enabled."""
import rustypot

for name in ("sts3215", "sts3250", "sts3200", "st3200", "st-3200-c001"):
    print(name, rustypot.find_model(name))
