"""Check the nine nominal C1 positions against B1 solids. Use the frame.py environment."""
from running_gear import boards, check_scanner, drive, scanner, sides, structure, transform

cart = [v for group in structure().values() for v in group] + boards()
motor = drive()
for i in sides:
    for j in sides:
        cart.extend(transform(s, i, 0, 0, 250 * i, 0, j, 0, 0, 0, 0, 1, 0)
                    for group in motor.values() for s in group)
# Wheels sit outside the central strip. Mounting holes and optical band are not cut here.
for x in (-240, -260, -268):
    for beam in (120, 135, 153):
        print(x, beam, flush=True)
        check_scanner(scanner(x, beam), cart, x)
