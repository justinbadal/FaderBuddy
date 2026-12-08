# Single-cable console — V4 internal power bay

The [V4 power design](../../mechanical/console-v4-usbc/README.md) supersedes the previous hold/architecture note for this build. Reuse the **Rev C custom logic coordinator**, unchanged, and put the EPR power guard, independent converters, shunt and fused distribution in the printed lower bay. The old external-distributor instructions apply **only** to the legacy V3 build. Rev C is not a USB-PD sink or a load-current PCB.

One external cable: 140 W USB-C PD 3.1 EPR, 28 V/5 A, with a 240 W e-marked lead. The V4 package is a first-article design, not a validated release. Use the V4 power BOM, loom schedule and commissioning gates rather than the old V3 order ZIP.
