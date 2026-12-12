# Shopping list: cheapest route (ship to US)

Everything needed to build the Claud-eyes arm, at the lowest price found for a part that still fits the design. This arm is the first of several projects, so where a multi-pack or set costs about the same as a single part, the list takes the pack: the leftovers are stock for the next build. Filament is left out because we already have it. The reasons behind each part choice are in [sourcing.md](sourcing.md).

Prices were read on **2026-12-05**, before sales tax. Nothing was bought. Temu was browsed signed in on the `search` browser profile; the other stores with no account.

**Total: about $203.79** across four orders.

| Order | Store | Total |
|---|---|---|
| 1 | Alibaba (Feetech's own store) | $88.20 |
| 2 | AliExpress | $12.99 |
| 3 | Temu | $22.16 |
| 4 | Amazon US | $80.44 |

## Order 1: Alibaba, Feetech's own store ($88.20)

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| Feetech STS3215 servo | 6 | `STS3215-C018 1/345 12V 30kg` | 6 x $14.70 = **$88.20** | [Alibaba, Shenzhen Feite Model](https://www.alibaba.com/product-detail/6pcs-12V-30KG-1-345-STS3215_1601900233170.html) |

- The page showed "FREE shipping" to the US, "Import charges included in shipping fee", delivery Dec 14 to Jan 05. Minimum order is 1 piece. The same store has a second listing of the same servo at $15.97, so use this link.
- **Set on the same page:** `6pcs STS3215-C018 and 1pcs URT-2` for **$94.00**. That is the six servos plus Feetech's USB servo programmer for $5.80 more (the board alone is $6.52). The board is useful for setting up servos in later projects. It only makes this build cheaper if it can replace the $12.47 Waveshare adapter, and that was not confirmed: the page does not say whether the URT-2 has a power input for the servos, and the printed `WaveShare_Mounting_Plate_SO101` is shaped for the Waveshare board. So the totals here use the plain servos plus the Waveshare.
- **No bulk discount on servos:** the price is flat from 2 to 499 pieces, so buy servos per project. A spare is $14.70.
- Other stores were dearer. WowRobo's six servos are $90.94 but its only US shipping rate is $40.00. On AliExpress six were $132.94 (a new-shopper price; $141.39 regular) plus $10.08 shipping. Temu does not sell this servo.

## Order 2: AliExpress ($12.99)

Regular prices. Each page showed "Free shipping" for the item on its own; the cart total was not checked.

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| LED ring light, 12V COB, 40 mm | 1 | `4W Cold White 40mm` | $4.86 | [3256808998963687](https://www.aliexpress.us/item/3256808998963687.html) |
| M3 heat-set inserts, brass | 100 | `M3xL5xOD4.5`, `100PCS` | $4.75 | [3256805885174058](https://www.aliexpress.us/item/3256805885174058.html) |
| DC cable 5.5x2.1 mm, male to female, 20AWG (cut one in half for the e-stop) | 3 | `Black 20AWG`, `3pcs`, `0.5m` | $3.38 | [3256804563543659](https://www.aliexpress.us/item/3256804563543659.html) |
| | | **Order total** | **$12.99** | |

- **New account:** each item showed a "New shoppers" price of $1.09, which would take about $9.70 off. AliExpress usually limits how many such deals one order can use.
- **Ring light:** this replaces the 70 mm Adafruit ring in sourcing.md. `mech/camera_mount.py` has a seat for a 40 mm ring, so the 70 mm one would not fit it. This ring runs on **12V**, so wire it to the 12V line after the e-stop, not to USB. It has no switch or dimmer of its own, which is why the dimmer and wire are in Order 3. At full power it is 4 W next to the lens on a PLA seat, so run it dimmed. Its inner diameter and thickness were not on the page; the mount assumes 20 mm and 1.6 mm, so measure it before printing the mount. Temu had no 40 mm ring.
- **Inserts:** 4.5 mm outer diameter for the 4.0 mm hole in `docs/printer.md`, 5 mm long for the 5.5 mm deep hole. The 100-pack is $0.79 more than 50.
- **DC cable:** three cables are $1.41 more than one.

## Order 3: Temu ($22.16)

Temu needs a $20.00 minimum order for items it ships itself; this order clears it. All five items showed free shipping. The prices are the "Est." prices after Temu's promos, which the pages marked "LAST DAY", so they may be higher tomorrow.

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| 6" mini bar clamps, 2-pack (ELEAD, 75 lb) | 1 | only one | $7.74 | [607248160017096](https://www.temu.com/goods.html?goods_id=607248160017096) |
| Silicone wire, red and black, 2 rolls of 8 m (12V up to the ring light) | 1 | `2pcs 22AWG-8M/26FT` | $5.59 | [605742539085820](https://www.temu.com/goods.html?goods_id=605742539085820) |
| USB-C to USB-C cable, 60W, 3-pack (adapter to the Mac) | 1 | any colour, `50cm` | $3.85 | [605707709565293](https://www.temu.com/goods.html?goods_id=605707709565293) |
| PWM dimmer with knob and on/off switch, 12 to 24V, in a case | 1 | `Black` | $3.05 | [601099677517675](https://www.temu.com/goods.html?goods_id=601099677517675) |
| Black braided cable sleeve, 10 m | 1 | choose 6 mm | $1.93 | [601099608073270](https://www.temu.com/goods.html?goods_id=601099608073270) |
| | | **Order total** | **$22.16** | |

- **Sleeve:** $1.93 was the price with the 2 mm size selected. The 6 mm price was not read.
- **Clamps:** these are light one-handed clamps. They cost $1.11 less than the Amazon steel pair in sourcing.md. See the value packs below for a steel 4-pack.
- **Why Temu for these:** this basket is about $1 more than the cheapest single pieces on AliExpress, but it gives 3 cables instead of 1, 10 m of sleeve instead of 5 m, 16 m of wire, and a cased dimmer with a switch.

## Order 4: Amazon US ($80.44)

All pages were reloaded for this list and showed these prices. Amazon showed free delivery on orders over $25. The adapter showed "Only 8 left" and the e-stop "Only 5 left".

| Item | Qty | Price | Link |
|---|---|---|---|
| innomaker 16MP IMX298 autofocus USB camera, 32x32 mm board | 1 | $32.00 | [B0G2VZP6SL](https://www.amazon.com/dp/B0G2VZP6SL) |
| 12V 5A power supply, UL listed, 5.5x2.1 mm plug | 1 | $15.99 | [B0BPSQ84TT](https://www.amazon.com/dp/B0BPSQ84TT) |
| Waveshare Bus Servo Adapter (A) | 1 | $12.47 | [B0CTMM4LWK](https://www.amazon.com/dp/B0CTMM4LWK) |
| 22 mm latching e-stop in a box, 10 A | 1 | $9.99 | [B07RGFG3KP](https://www.amazon.com/dp/B07RGFG3KP) |
| M3 socket-head screw assortment, 1120 pieces, 6 to 30 mm, with nuts and washers | 1 | $9.99 | [B0FGV5FCBN](https://www.amazon.com/dp/B0FGV5FCBN) |
| | | **$80.44** | |

Why these stay on Amazon:

- **Camera and adapter:** Temu sells neither. AliExpress has the adapter at $9.75 plus $6.45 shipping ($16.20), and its IMX298 autofocus boards start at $34.39 without stating a 32x32 mm board.
- **Power supply:** Temu's 12V 5A adapter was $17.72. A cheaper AliExpress one is in the table further down.
- **E-stop:** Temu has a boxed one at $6.63, but with 1 sold and no current rating on the page. The line carries up to 5 A, so the list keeps the 10 A rated one.
- **Screws:** the 1120-piece box is $1.10 more than a 392-piece kit on AliExpress.

## Value packs worth adding for later projects

Not needed for this arm. Each one is cheap per piece and covers sizes the next builds are likely to use.

| Pack | Price | Note | Link |
|---|---|---|---|
| 1200 screws, nuts and washers in M2, M3 and M4, black button head | $10.93 + $2.99 shipping | Could replace the Amazon M3 box if you want M2 and M4 as well. Seller-shipped; shipping is free over $30 from that seller. | [601105486093540](https://www.temu.com/goods.html?goods_id=601105486093540) |
| 440 heat-set inserts, M2 to M6, with soldering-iron insert tips | $13.33 + $2.99 shipping | The tips make inserts easier to set straight. Insert outer diameters were not checked against our 4.0 mm hole, so still buy the M3 pack in Order 2. | [601101341250223](https://www.temu.com/goods.html?goods_id=601101341250223) |
| 4 Jorgensen 6" steel bar clamps, 300 lb | $14.83 + $2.99 shipping | Stronger than the mini clamps in Order 3; would replace them. | [601099888432991](https://www.temu.com/goods.html?goods_id=601099888432991) |
| 4 PWM dimmer and motor-speed modules, 3 to 35V, 5 A, with switch | $5.87 | Bare boards. Would replace the single cased dimmer. | [607089850162749](https://www.temu.com/goods.html?goods_id=607089850162749) |
| Feetech URT-2 servo programmer, as part of the servo set | +$5.80 | See Order 1. | |

Already reusable as bought: the power supply, servo adapter, camera and e-stop all move to the next project unchanged.

## Ways to go lower, and what each one costs you

| Change | Saves | Trade-off |
|---|---|---|
| AliExpress 12V 5A supply, `12V` / `5A` / `US plug`, $10.95: [3256810255608955](https://www.aliexpress.us/item/3256810255608955.html) | $5.04 | No safety listing on the page. It plugs into the wall and stays on, so the UL-listed one is the one place this list does not take the cheapest option. |
| 7.4V servos instead of 12V: variant `STS3215-C001 1/345 7.4V 19KG` on the same Alibaba page, $13.89 each | $4.86 | About 19 kg.cm instead of 30, so more sag and heat when the arm holds the camera out. Needs a 5V supply instead of 12V, and the 12V ring light no longer works from the same supply. |
| Fixed-focus camera, [B0CNCSFQC1](https://www.amazon.com/dp/B0CNCSFQC1), $18.99 | $13.01 | No autofocus; weak for close inspection. |
| AliExpress new-shopper prices | up to about $10 | Only on a new account, and probably not on every item. |

## Not checked

- Sales tax, and the final cart totals at each store.
- Whether AliExpress adds import charges at checkout (Alibaba says its price includes them).
- The Temu sleeve's price in 6 mm, and whether Temu's promo prices hold after today.
- The ring light's inner diameter and thickness, and the camera's minimum focus distance.
- Whether the Feetech URT-2 board can power the servos.
