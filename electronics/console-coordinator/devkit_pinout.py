"""Native ESP32-S3-DevKitC-1 v1.1 header marks, in Espressif pin order.

With chips up and USB at the right of the carrier, the upper carrier row
J2 is Espressif J3 and the lower row J1 is Espressif J1. Both pin-1 pads
are at the other (antenna) end. Source: Espressif's v1.1 J1/J3 tables.
"""
SOURCE='https://documentation.espressif.com/esp-dev-kits/en/latest/esp32s3/esp32-s3-devkitc-1/user_guide_v1.1.html'
DEVKIT_HEADERS={'J1':'J1','J2':'J3'}
DEVKIT_NAMES={
    'J1':tuple('3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V GND'.split()),
    'J2':tuple('GND TX RX 1 2 42 41 40 39 38 37 36 35 0 45 48 47 21 20 19 GND GND'.split()),
}


def native_name(label):
    if label=='TX':return 'TX / GPIO43'
    if label=='RX':return 'RX / GPIO44'
    if label.isdecimal():return 'GPIO'+label
    return label
