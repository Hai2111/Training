"""SyringePump v7 - placement. The ESP32-S3 moves to the right edge (antenna overhangs the right edge) so that the six
driver signals leave its top pin column (pins 4-9) straight towards the drivers; everything that is not a driver
signal (display, I2C headers, buttons, GPIO expander) sits BELOW the module, so the band x 108-142, y 60-90 stays
free for the driver bus.  Coordinates are absolute board mm; headers have their ORIGIN AT PIN 1."""

U1 = (136.9, 100.0, 270)

PLACE = {
    'U1': U1,
    # --- above the module: 3V3 decoupling + EN network (x 139-142.4), UART resistor, USB test points ---
    'C4': (141.6, 88.2, 90), 'C1': (141.6, 84.6, 90),
    'R5': (139.5, 88.2, 90), 'C2': (139.5, 84.6, 90),
    'R4': (130.1, 88.0, 0),
    'TP5': (127.0, 84.0, 0), 'TP6': (123.2, 87.4, 0),
    # --- below the module: boot network, SDA pull-up, V_bat sense, UART test points ---
    'R6': (125.7, 113.4, 90), 'C3': (128.2, 113.4, 90),
    'R7': (133.0, 113.4, 90),
    'C38': (141.0, 113.4, 90),
    'TP2': (137.1, 117.6, 0), 'TP1': (141.0, 121.6, 0),
    # --- left of the module: display header (pin 1 at the bottom, so the SPI lanes cross less), pull-ups ---
    'screen1': (116.5, 110.4, 180),
    'R8': (121.2, 91.6, 90), 'R10': (113.6, 95.2, 90),
    'R11': (110.5, 89.6, 90), 'R12': (112.7, 89.6, 90),
    # --- bottom band y 118-138: buttons, GPIO expander, I2C / button headers ---
    'SW1': (118.5, 121.5, 0), 'SW2': (118.5, 126.5, 0),
    'U8': (132.5, 126.6, -90),
    'C40': (125.0, 123.2, 90), 'R9': (125.0, 126.6, 90), 'C43': (125.0, 130.0, 90),
    'J6': (118.0, 136.4, 90),
    'J2': (104.0, 136.4, 90), 'J3': (104.0, 131.6, 90),
    'R26': (117.0, 131.4, 90), 'R27': (119.4, 131.4, 90),
    'C46': (107.0, 126.4, 0), 'C47': (107.0, 128.4, 0),
    'C44': (123.0, 132.0, 90), 'C45': (121.4, 115.0, 90),
    'TP3': (107.5, 121.6, 0), 'TP4': (112.0, 117.2, 0),
}

def place(b):
    for ref, (x, y, r) in PLACE.items():
        b.place(ref, x, y, r)
    return b
