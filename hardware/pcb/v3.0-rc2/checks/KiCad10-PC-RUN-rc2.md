# AQS v3.0-rc2: KiCad 10.0.7 ERC/DRC run on the owner's PC (Dec 9 PT, 19:10 local)
Source: rc1 clean copy + rc2.gitpatch (sha256 0ccfc956...70fe91), applied with `git -c core.autocrlf=false apply -p2`.
(First attempt wrote CRLF because Git for Windows has core.autocrlf=true; folder rebuilt from clean and re-applied; no --ignore-whitespace.)
All 4 base hashes and all 7 patched hashes match (TEST, sha256).

## ERC (kicad-cli 10.0.7, --severity-all): 1 error, 0 warnings
[pin_to_pin] Pins of type Open collector and Power output are connected; error
  U6 Pin 5 [ST, Open collector] @(234.95,83.82) - #FLG01 Pin 1 [pwr, Power output] @(335.28,50.80)
  -> the intended U6 ST-to-GND tie (TI LM66100 DS); NOT excluded.
Ignored checks (KiCad defaults): global label once, four connection points, SPICE model, footprint filters.

## DRC (--severity-all --schematic-parity --refill-zones): 0 violations, 0 unconnected, 0 footprint errors
Ignored checks (KiCad defaults): track endpoint not centred on via, tuning profile, footprint filters.
Zone refill left aqs.kicad_pcb byte-identical; only aqs.kicad_prl (view settings) changed.

## Review-only Gerbers (KiCad 10)
aqs-v3.0-rc2-gerbers-REVIEW-ONLY-NOT-FOR-MANUFACTURE.zip, 178,828 bytes,
sha256 b0e6435302552bd06f0ae878d8e22daeddb953dad0ad78d590ce22276d9b2a56 (on the PC, C:\Users\johan\Projects\aqs-v3.0-rc2\). 15 files incl. job file and PTH/NPTH drill + maps.

## Labels to fix before any real order (found in renders)
- Board silk still "AIR QUALITY SENSOR v3.0 / EXPLORATION ONLY".
- Schematic title block still "Rev: v2.1 candidate", notes "USB-INPUT EXPLORATION - NOT FOR MANUFACTURE".
Gate 2 (KiCad ERC/DRC on a current KiCad): PASS with the one intended, documented ERC error. Gate 4 JLC DFM: not yet run.
