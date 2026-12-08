"""Import finished Specctra routes and fill ground pours (KiCad 10 pcbnew)."""
import argparse
from pathlib import Path
import pcbnew as p

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('work',type=Path)
ap.add_argument('output',type=Path)
a=ap.parse_args()
b=p.LoadBoard(str(a.work/'placement.kicad_pcb'))
assert p.ImportSpecctraSES(b,str(a.work/'coordinator.ses'))
for layer in (p.F_Cu,p.B_Cu):
    z=p.ZONE(b)
    z.SetLayer(layer)
    z.SetNetCode(b.FindNet('/GND').GetNetCode())
    z.SetLocalClearance(p.FromMM(.27))
    z.SetPadConnection(p.ZONE_CONNECTION_FULL if layer==p.F_Cu else p.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(p.FromMM(.29))
    z.SetThermalReliefSpokeWidth(p.FromMM(.35))
    z.SetMinThickness(p.FromMM(.24))
    outline=z.Outline()
    outline.NewOutline()
    # Keep the front antenna end unpoured; the DevKit antenna overhangs x=0.
    for x,y in ((6,.55),(89.45,.55),(89.45,61.45),(6,61.45)):
        outline.Append(p.FromMM(x),p.FromMM(y))
    b.Add(z)
b.BuildConnectivity()
p.ZONE_FILLER(b).Fill(b.Zones())
assert p.SaveBoard(str(a.output),b)
