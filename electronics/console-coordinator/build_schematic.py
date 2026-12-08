"""Generate the Rev A coordinator interface schematic (no routed PCB yet)."""
from collections import defaultdict
from pathlib import Path
import argparse
import json
import uuid

args = argparse.ArgumentParser(description=__doc__)
args.add_argument('--v5-dir', type=Path, help='Write the separate V5 direct-LED design here')
opts = args.parse_args()
V5 = opts.v5_dir is not None
OUT = opts.v5_dir if V5 else Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)

def uid(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'faderbuddy-console-reva/' + name))

ROOT = uid('schematic')

def q(s):
    return json.dumps(s, ensure_ascii=False)


def fx(size=1.03, extra=''):
    return f'(effects (font (size {size} {size})) {extra})'


def prop(key, value, x, y, hide=False):
    return f'(property {q(key)} {q(value)} (at {x} {y} 0) {fx(extra="(hide yes)" if hide else "")})'


def connector(n):
    name = f'Port_{n:02}'
    pin_nodes = []
    for i in range(1, n+1):
        y = -2.54*(i-1)
        pin_nodes.append(f'(pin passive line (at -5.08 {y:g} 0) (length 2.54) '
                         f'(name "~" {fx()}) (number "{i}" {fx()}))')
    bottom = -2.54*(n-1)-1.27
    return f'''(symbol "Console:{name}" (pin_names (offset 1) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      {prop('Reference', 'J', 0, 4)} {prop('Value', name, 0, 2)}
      (symbol "{name}_0_1" (rectangle (start -2.54 1.27) (end 2.54 {bottom:g})
       (stroke (width 0.254) (type default)) (fill (type background))))
      (symbol "{name}_1_1" {' '.join(pin_nodes)}))'''


def two_terminal(name, reference):
    drawing = '(rectangle (start -2.54 1.02) (end 2.54 -1.02) (stroke (width 0.254) (type default)) (fill (type none)))'
    if name == 'Capacitor':
        drawing = ' '.join(f'(polyline (pts (xy {x} -1.5) (xy {x} 1.5)) (stroke (width 0.254) (type default)) (fill (type none)))' for x in (-2.54,2.54))
    return f'''(symbol "Console:{name}" (pin_numbers (hide yes)) (pin_names (offset 0) (hide yes))
      (exclude_from_sim no) (in_bom yes) (on_board yes)
      {prop('Reference', reference, 0, 4)} {prop('Value', name, 0, 2)}
      (symbol "{name}_0_1" {drawing})
      (symbol "{name}_1_1"
       (pin passive line (at -5.08 0 0) (length 2.54) (name "~" {fx()}) (number "1" {fx()}))
       (pin passive line (at 5.08 0 180) (length 2.54) (name "~" {fx()}) (number "2" {fx()}))))'''


lib_sizes = set()
body = []
expected = defaultdict(dict)


def snap(v):
    return round(round(v/1.27)*1.27, 3)


def on_grid(v):
    return round(v, 3)


def term(ref, pin, net, x, y, direction=-1):
    x, y = on_grid(x), on_grid(y)
    if net is None:
        body.append(f'(no_connect (at {x} {y}) (uuid {uid(f"{ref}/{pin}/nc")}))')
        return
    expected[ref][str(pin)] = net
    xx = on_grid(x + direction*7.62)
    body.append(f'(wire (pts (xy {x} {y}) (xy {xx} {y})) (stroke (width 0) (type default)) '
                f'(uuid {uid(f"{ref}/{pin}/wire")}))')
    # Anchor a local label at the wire end; the text itself is right-justified
    # on the left ports so the pin numbering stays readable.
    justify = '(justify left bottom)' if direction > 0 else '(justify right bottom)'
    body.append(f'(label {q(net)} (at {xx} {y} 0) {fx(extra=justify)} '
                f'(uuid {uid(f"{ref}/{pin}/label")}))')


def instance(kind, ref, label, x, y, count, footprint=''):
    fields = (prop('Reference', ref, x, y-5.08) + prop('Value', label, x, y-2.54)
              + prop('Footprint', footprint, x, y, True))
    pins = ''.join(f'(pin "{i}" (uuid {uid(f"{ref}/{i}")}))' for i in range(1, count+1))
    body.append(f'''(symbol (lib_id "Console:{kind}") (at {x} {y} 0) (unit 1)
      (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid {uid(ref)})
      {fields} {pins}
      (instances (project "console-coordinator" (path "/{ROOT}" (reference "{ref}") (unit 1)))))''')


def xh(n):
    return f'Connector_JST:JST_XH_B{n}B-XH-A_1x{n:02}_P2.50mm_Vertical'


def port(ref, label, x, y, nets, footprint=''):
    x, y = snap(x), snap(y)
    n = len(nets)
    lib_sizes.add(n)
    instance(f'Port_{n:02}', ref, label, x, y, n, footprint or xh(n))
    for i, net in enumerate(nets, 1):
        term(ref, i, net, x-5.08, y+(i-1)*2.54)


def series(kind, ref, value, x, y, a, b, footprint='Resistor_SMD:R_0805_2012Metric'):
    x, y = snap(x), snap(y)
    instance(kind, ref, value, x, y, 2, footprint)
    term(ref, 1, a, x-5.08, y)
    term(ref, 2, b, x+5.08, y, 1)


def note(key, message, x, y):
    body.append(f'(text {q(message)} (at {x} {y} 0) {fx(1.4, "(justify left)")} (uuid {uid(key)}))')


# Espressif DevKitC-1 v1.1, pin 1 at the antenna end on both connectors.
port('J1', 'DevKitC-1 J1 · left', 65, 37, [
    'VIO_3V3', None, None, 'FADER_SDA', 'FADER_SCL', 'PIX1', 'PIX2', 'PIX3', 'PIX4',
    'PRESET1', 'PRESET2', 'PRESET3', None, None, 'PRESET4', 'OLED_CS', 'OLED_MOSI',
    'OLED_SCLK', 'OLED_DC', 'OLED_RST', 'HOST_5V', 'GND'],
    'Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical')
port('J2', 'DevKitC-1 J3 · right', 126, 37, [
    'GND', None, None, None, None, None, 'HAPTIC_RX', 'HAPTIC_TX', None, None,
    None, None, None, None, None, None, None, None, None, None, 'GND', 'GND'],
    'Connector_PinSocket_2.54mm:PinSocket_1x22_P2.54mm_Vertical')
note('esp', 'Host: 3.3 V I/O; UART crossed at future haptic sidecar.\nOLED and Vio load must fit the DevKit 3.3 V regulator.\nNo external 5 V on host when programming from USB.', 34, 106)

port('J3', 'OLED · SPI harness', 188, 37,
     ['VIO_3V3','GND','OLED_MOSI','OLED_SCLK','OLED_CS','OLED_DC','OLED_RST'])
series('Resistor', 'R5', '1k host TX', 248, 41, 'HAPTIC_TX', 'KNOB_RX14')
series('Resistor', 'R6', '4.7k host RX pullup', 248, 55, 'VIO_3V3', 'HAPTIC_RX')
port('J5', 'Preset switches · active low', 310, 37,
     ['PRESET1','PRESET2','PRESET3','PRESET4','GND'])
port('J6', 'ROB-22132 UART data only', 371, 37,
     ['GND','KNOB_RX14','HAPTIC_RX'])
note('knob-link', 'J6.3: ROB GPIO13 open-drain TX.\nSeparate switched 5 V to ROB USB-C.', 343, 59)

for i in range(1, 5):
    x = 65 + (i-1)*96
    port(f'J{10+i}', f'Fader {i} · logic to J4/J5', x, 142,
         ['GND','VIO_3V3','FADER_SDA','FADER_SCL'])
    if V5:
        port(f'J{20+i}', f'RGBW blade {i} · 2×3', x, 185,
             [f'LED{i}_5V',f'LED{i}_5V','LED_RETURN','LED_RETURN',f'DIN_{i}',None],
             'Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical')
        series('Fuse', f'F{i}', '3 A · 0451003.MRL', x, 238, 'LED_5V_IN', f'LED{i}_5V',
               'Fuse:Fuse_Littelfuse-NANO2-451_453')
    else:
        port(f'J{20+i}', f'RGBW blade {i} · data only', x, 185, ['GND',f'DIN_{i}'])
    series('Resistor', f'R{i}', '330R data source', x, 216, f'PIX{i}', f'DIN_{i}')
if V5:
    port('J32', '5 V LED feed · both supply and both return contacts', 336, 86,
         ['LED_5V_IN','LED_5V_IN','LED_RETURN','LED_RETURN'],
         'Connector_Molex:Molex_Mini-Fit_Jr_5566-04A2_2x02_P4.20mm_Vertical')

port('J30', 'Regulated 5 V logic only', 188, 81, ['LOGIC_5V_IN','GND'],
     'Connector_JST:JST_VH_B2P-VH_1x02_P3.96mm_Vertical')
series('Capacitor', 'C1', '10uF / 16V X7R', 188, 100, 'HOST_5V','GND', 'Capacitor_SMD:C_0805_2012Metric')
series('Capacitor', 'C2', '100nF / 16V X7R', 249, 100, 'VIO_3V3','GND', 'Capacitor_SMD:C_0805_2012Metric')
port('J31', 'Power shunt · remove for USB', 249, 81, ['LOGIC_5V_IN','HOST_5V'],
     'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical')
if V5:
    note('caution', 'Separate regulated LED 5 V at J32. Do not bridge it to logic 5 V.\nLED_RETURN and logic GND bond at the power distribution point only.\nMotor and knob load current bypass this board.', 166, 114)
else:
    note('caution', 'BOARD CARRIES 5 V LOGIC AND 3.3 V SIGNALS ONLY.\nRoute separately fused motor, LED and knob supply branches off-board.\nBond ground returns at the supply/distribution point.', 166, 114)
note('faders', 'Local ATtiny boards own motor/touch; JP4 open, addresses 0x20–0x23.\nDo not add more I2C pull-ups until rise time and low-level current are measured.', 35, 125)
note('blades', 'Bare RGBW30 blades: onboard 3.3 V-data buffer. No carrier USB or Pico.\nNo hot plugging. Verify pin 1, color order and current before connecting four.', 35, 166)

libs = [*(connector(n) for n in sorted(lib_sizes)), two_terminal('Resistor', 'R'), two_terminal('Capacitor', 'C')]
if V5:
    libs.append(two_terminal('Fuse', 'F'))
name,rev = ('FM_MD - LED_Fader v1.0 / tsn_inc','V5') if V5 else ('FaderBuddy console coordinator · logic carrier','C proto')
(OUT/'console-coordinator.kicad_sch').write_text(
    f'''(kicad_sch (version 20250114) (generator "eeschema") (uuid {ROOT}) (paper "A3")
    (title_block (title "{name}") (rev "{rev}"))
    (lib_symbols {' '.join(libs)})\n    ''' + '\n    '.join(body) + '\n    (sheet_instances (path "/" (page "1")))\n)\n')
(OUT/'pin-map.json').write_text(json.dumps(expected, indent=2, sort_keys=True)+'\n')
(OUT/'Console.kicad_sym').write_text('(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")\n' +
    '\n'.join(lib.replace('(symbol "Console:', '(symbol "', 1) for lib in libs) + '\n)\n')
(OUT/'sym-lib-table').write_text('(sym_lib_table\n  (version 7)\n  (lib (name "Console") (type "KiCad") '
    '(uri "${KIPRJMOD}/Console.kicad_sym") (options "") (descr "Console coordinator interface symbols"))\n)\n')
