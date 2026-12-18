# Turn Buttons

Glowing "whose turn is it?" buttons for board game night. One button per player: your button lights up in your
color when it's your turn, and you press it to pass the turn on. No app, no phone, no Wi-Fi to set up. The buttons
talk straight to each other over ESP-NOW.

A Deluxified project. Site: https://turn.deluxified.com

![Mockup: it's blue's turn](site/mockup.png)

> **Status: prototype.** The case is designed and the parts list is set. The firmware is next. Expect changes.

## What it does

- **Set the seating order:** tap the buttons once, going around the table. Each one takes the next color.
- **Pick your color:** right after setup, tap your own button to cycle through colors until it matches your pieces.
  Taken colors are skipped. It locks in after about 3 seconds without a tap.
- **Pick a first player:** everyone holds their button down. The light spins around the table, slows down, and
  lands on a random player.
- **Your turn:** your dome glows. Press it when you're done and the light sweeps to the next player.
- **Undo:** hold your button to give the turn back.
- **Pass:** double-tap to drop out of the round. The others keep going.
- **Turn timer (optional):** the LED ring drains like a clock and blinks when time's up.
- **Game over:** every button does a rainbow.
- **Remembers:** the seating order and colors are saved, so the next game starts the same unless someone changes it.

## Parts (for 4 buttons)

| Part | Qty | About | Notes |
|---|---|---|---|
| ESP32-C3 Super Mini | 5-pack | $19 | One per button, plus a spare. Its BOOT button is the button you press. |
| WS2812B LED strip, 60 LEDs/m | 1 m | $9 | 8 LEDs per button, curled around the post. One meter covers 7 buttons. |
| 3×AAA battery holder with on/off switch | 10-pack | $8 | One per button. |
| AAA batteries | 12 | | Rechargeable NiMH works too. |
| PETG filament, black and white | | | Black base and cover, white light ring and dome. |

About $36 for a set of four, plus batteries and filament.

## Printed parts (`hardware/`)

| File | Color | Notes |
|---|---|---|
| `base-black.stl` | black | Tube that holds the battery pack. |
| `lightring-white.stl` | white | Deck for the board, post for the LEDs. Print upside down, with supports under the deck. |
| `dome-white.stl` | white | The part you press. Floats on a ledge; its plunger presses the board's BOOT button. |
| `battery-cover-2color.3mf` | black + white | QR code, name and set number inlaid in white. Print face down. |
| `turn-button.step` | | All parts, for any CAD program. |
| `turn-button.sc` | | The SolidCraft source design, with parameters (`SetNo` for the set number, `bx`/`by` for the button position). |

The case is 80 mm across and about 45 mm tall.

## Wiring (per button)

- Battery holder red → ESP32 `5V`, black → `GND` (through the hole in the deck).
- LED strip `5V` → `5V`, `GND` → `GND`, `DIN` → `GPIO 4`.
- The button is the board's own BOOT button (`GPIO 9`), pressed by the dome.

## Known issues (prototype v1)

- The dome's plunger sits below its rim, so the dome can't print flat yet. Next version: a separate glued-in pin.
- The battery holder size (62×38×15 mm) and the BOOT button position are estimates. Measure yours.
- The QR codes touch at their corners, so slicers may report a mesh repair on the cover. That's harmless.

## License

MIT. See `LICENSE`. Build them, change them, sell them, just keep the notice.
