# Unpowered checks when the rc6 boards arrive (nothing plugged in, no charger)
These are inspection/measurement steps only. They do not validate the design or say it is safe to power.
1. Look: every JLC part present; U2 notch and U6/U5 pin-1 match the silk; J1 USB-C sits flat at the board edge; no solder bridges on U5 (TSSOP) and J1.
2. Jumpers: JP5 bridged; JP6/JP7/JP8 copper-closed (rc5+); JP3/JP4 copper ties; JP1 header present, cap OFF.
3. Multimeter (resistance mode, board bare, XIAO NOT fitted):
   - 5V (TP2) to GND (TP3): should NOT be near 0 ohm (a reading that rises as caps charge is normal).
   - VBUS (TP1) to GND: not near 0 ohm.
   - 3V3 header pin (J9.1) to GND: not near 0 ohm.
   - J1 CC1 and CC2 to GND: about 5.1 kohm each (R19/R20).
   - J8.6 (PMS RST) to J9.1 (3V3): about 10 kohm (R28, rc6).
4. Fit the XIAO only into its sockets the right way round (match the XIAO outline and pin labels on the silkscreen). Flash the first firmware with the XIAO OUT of the board, from a computer.
5. Any reading near 0 ohm, a missing part or a bridge: stop and report it before anything else.
