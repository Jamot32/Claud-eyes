# Shopping list: cheapest route (ship to US)

What to buy for the four-servo camera arm, at the lowest price found for a part that meets the numbers in
[parts-needed.md](parts-needed.md), section 2. This list replaces the old one for the six-servo arm.

Prices were read on **2026-12-06**, before sales tax, shipping to the US. **Nothing was bought** and nothing is in a
cart. AliExpress prices are the regular prices, not the $1.09 "New shoppers" prices. Filament is on hand.

**Total: $155.98** across three orders (rows 1 to 12). Tools and the optional items are not in it.

| Order | Store | Total |
|---|---|---|
| 1 | Alibaba (Feetech's own store) | $59.98 |
| 2 | AliExpress | $33.05 |
| 3 | Amazon US | $62.95 |
| | **All three** | **$155.98** |

If your desk has no power strip with a switch, add row 13 (below): **$165.46**.

## Assumptions

- The computer is a Mac with **USB-C ports**, and two of them are free (one for the driver board, one for the
  camera). With USB-A ports, row 10 becomes a USB-A to USB-C cable and row 11 an ordinary USB-A extension.
  Neither was priced.
- The arm's base sits **no more than 0.7 m** from the computer. Rows 10 and 11 are 1 m long, and each needs the
  distance plus 0.3 m.
- The desk is **no more than 56 mm thick**. The clamps open to 3 in (76 mm), and row 3 asks for the desk plus 20 mm.
- The desk already has a power strip or socket **with a switch** (row 13).
- The ring light found has bare pads, so **you solder** its two wires. That is why a soldering iron is in the
  tools table.
- Alibaba's shipping discount ($1.18 instead of $21.18) holds at checkout. If it does not, the total is $175.98.
- AliExpress shows "Free shipping" on each item page on its own. The cart total was not checked.

## How the orders were planned

- **Amazon:** free delivery needs $25 of Amazon-shipped items. The camera alone is $32.00, so the power supply
  and the clamps ride along free: $32.00 + $15.99 + $14.96 = **$62.95**.
- **No Temu order.** Temu needs $20 of Temu-shipped items. Its cheaper picks for this list are the USB-C cable
  $1.93, the resistor $1.96 and the ties $2.80: $6.69, against $9.19 for the same three on AliExpress. That saves
  $2.50, but the basket is $13.31 short of $20, and filling it costs more than it saves.
- **AliExpress:** everything small goes here. Only the ring light's store charges shipping ($5.71):
  $7.06 + $3.26 + $4.93 + $2.17 + $1.70 + $3.76 + $2.45 + $2.01 + $5.71 = **$33.05**.
- **Alibaba:** the servos only: $58.80 + $1.18 = **$59.98**, import charges included.
- Other stores were dearer for every row: the adapter on eBay is $10.95 (+$3.89), on Amazon $12.47 (+$5.41);
  the screws on eBay are $5.90 (+$3.45); every other servo seller is $94.81 or more for four (Walmart, unbranded).

## Order 1: Alibaba, Feetech's own store ($59.98)

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| Feetech STS3215-C018 servo (row 1) | 4 | "Select variations and quantity", then `STS3215-C018 1/345 12V 30kg`. Not the `C049 1/191 12V 22kg` at the same price. | 4 x $14.70 = $58.80 | [Shenzhen Feite Model](https://www.alibaba.com/product-detail/6pcs-12V-30KG-1-345-STS3215_1601900233170.html) |
| Shipping, import charges included | | | $1.18 | |
| | | | **$59.98** | |

- Before paying, check that the shipping line still reads $1.18 (it is a discount on $21.18).
- Delivery Dec 15 to Jan 04.
- The page states 12 V, 30 kg·cm and 1/345 in words. What is in the box is only pictured. **Check each box when it
  arrives:** 2 metal horns, 9 M3x6 machine screws, 8 small pointed screws, 1 larger pointed screw, 1 cable. The
  arm uses all 36 M3x6. Also measure the cables: the listing shows 20 cm, parts-needed.md assumes 150 mm.

## Order 2: AliExpress ($33.05)

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| Waveshare Bus Servo Adapter (A) (row 2) | 1 | `Bus Servo Adapter (A` | $7.06 | [3256812608156869](https://www.aliexpress.us/item/3256812608156869.html) |
| USB-C to USB-C data cable, 1 m (row 10) | 1 | `Black`, `1m` | $3.26 | [3256809328949441](https://www.aliexpress.us/item/3256809328949441.html) |
| USB-A socket to USB-C plug extension, 1 m (row 11) | 1 | `1m` | $4.93 | [3256808804603500](https://www.aliexpress.us/item/3256808804603500.html) |
| 100 ohm 5 W cement resistor, 10-pack (row 6) | 1 | `100R` | $2.17 | [3256802889410438](https://www.aliexpress.us/item/3256802889410438.html) |
| Two-core stranded wire, red and black (row 8) | 1 m | `2PIN WIRE`, `1M` | $1.70 | [3256808901853791](https://www.aliexpress.us/item/3256808901853791.html) |
| Cable ties, 2.5 x 150 mm, 100-pack (row 9) | 1 | `(2.5) 3x150mm`, `100Pieces Black` | $3.76 | [3256809096168943](https://www.aliexpress.us/item/3256809096168943.html) |
| M3x6 socket-head screws, stainless, 50-pack (row 12) | 1 | `M3 x 50Pieces`, `6mm` | $2.45 | [3256808399236240](https://www.aliexpress.us/item/3256808399236240.html) |
| 12 V COB ring light, 40 mm, cold white (row 5) | 1 | `DC12v`, `4W 40mm`, `Coldwhite` | $2.01 | [3256808377170070](https://www.aliexpress.us/item/3256808377170070.html) |
| Shipping for the ring light (BS Light Store) | | | $5.71 | |
| | | **Order total** | **$33.05** | |

- **Adapter:** the photos show the board's own print, "Bus Servo Adapter (A) Waveshare V1.1". The page does not
  print the 37 x 28 mm hole pattern; check it on the printed plate.
- **USB extension:** the title reads "Type-C to USB 3.0 A ... Male to Female". Before ordering, check in the
  photos that the C end is the plug and the A end the socket.
- **Wire:** sold as 22 AWG, but its 17 strands of 0.1 mm come to about 26 AWG. That still meets row 8, only just.
- **Ties:** the title says 2.5 mm wide, the variant name says 3 x 150 mm. Either fits the head's 4 x 2 mm slots.
- **Screws:** the page's table gives DIN 912 heads of 5.32 to 5.68 mm, but its pictures show an assortment kit, so the table may not be for this item. Row 12 asks for 5.0 to 5.6: measure one on arrival. A socket head also needs a 2.5 mm hex key, which is not in the tools table. The pan-head screws in "Ways to go lower" take the Phillips #1 driver, cost $0.07 less and fit row 12's 5.0 to 5.6 mm: prefer them if the price still holds.
- **Ring light:** the pictures state 40 mm outside, 24 mm hole, 2 mm thick, aluminium board, DC 12 V. It has bare
  pads and no wires. Measure it with calipers on arrival (parts-needed.md section 8). $2.01 is a sale price.
- Each store ships separately. Delivery about Dec 14 to 23.

## Order 3: Amazon US ($62.95)

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| innomaker U20-16MP-AF autofocus USB camera, 32 x 32 mm board (row 4) | 1 | `Bare Board` (not "Enclosed Version") | $32.00 | [B0G2VZP6SL](https://www.amazon.com/dp/B0G2VZP6SL) |
| Meiyue 12 V 5 A power supply, UL listed, 5.5 x 2.1 mm, centre positive (row 7) | 1 | only one | $15.99 | [B0BPSQ84TT](https://www.amazon.com/dp/B0BPSQ84TT) |
| Pony Jorgensen 2630 C-clamp, 3 in, 800 lb load limit (row 3) | 2 | `3-Inch` | 2 x $7.48 = $14.96 | [B001KPVFJE](https://www.amazon.com/dp/B001KPVFJE) |
| | | **Order total, free delivery over $25** | **$62.95** | |

- **Camera:** the page gives a 32 x 32 mm board with 4 M2 holes, a 77.8° diagonal view, MJPEG up to 4656 x 3496,
  and a 1 m cable. It does not give the 28 mm hole spacing, the USB-A plug, the lens width or the closest focus.
  Measure them on arrival (row 4 and section 8).
- **Power supply:** check for the UL mark on its label, and the centre pin positive with a multimeter, before it
  touches the board.
- **Clamps:** the only cheap clamp page that states a force (800 lb, far above the 100 lb asked), with a 3 in
  opening and a 2 in throat. No clamp page gives the screw diameter or the jaw height. On arrival: the screw
  should be 8 mm or thicker, and the jaw on the ear no more than 50 mm tall with its pad. Fit it with the fixed jaw
  on the ear and the screw coming up from under the desk. The Bessey CM30 (B0006694I2, `3 in.`, 1,200 lb) is
  as good at $14.98 for two.

## Only if your desk has no switched power strip (row 13)

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| HOPOW wall outlet extender, 6 outlets, on/off switch (Temu, shipped by the seller) | 1 | `White`, `6 AC Outlets` | $6.49 + $2.99 shipping = $9.48 | [601101207932479](https://www.temu.com/goods.html?goods_id=601101207932479) |

- It plugs into the wall, so the wall socket must be in reach of your free hand. No UL or ETL mark on the page.
  Seller-shipped, so Temu's $20 minimum does not apply.
- A corded strip with a safety mark: GE 86933 at Walmart, $9.88 plus a pickup fee that was not read ($16.87 shipped).

## Camera class

The total uses the **16-megapixel autofocus class** (innomaker U20-16MP-AF, $32.00). It is also the cheapest
board found that fits row 4:

- **Cheaper class (8 or 5 MP):** no 5 MP autofocus board on a 32 x 32 mm board was found at all; every cheap one
  is a strip or a smaller board the head cannot hold. The only 32 x 32 mm 8 MP board is dearer (next point).
  So a lower class saves nothing today and reads less: 13 px (8 MP) or 10 px (5 MP) for 0.5 mm print from 100 mm,
  against 18 px.
- **Arducam B0560 (8 MP):** $64.99, $32.99 more. Its maker states focus from 10 cm, which the innomaker does not,
  but it ships in a metal case that has to come off, and its hole spacing was not read.
- 16 MP is the top class in parts-needed.md; nothing dearer is needed.

## Tools, only if you do not have them

Not in the total. Buy only what is missing.

| Item | Qty | Variant to select | Price | Link |
|---|---|---|---|---|
| Precision screwdriver kit with a 60 mm extension (PH0, PH1, flat) | 1 | only one | $6.49, free shipping | [eBay 840178174030](https://www.ebay.com/itm/840178174030) |
| Digital calipers, 150 mm, 0.1 mm | 1 | only one | $3.29 (listed as AU $4.99), free shipping, import fees included | [eBay 397588475008](https://www.ebay.com/itm/397588475008) |
| Multimeter DT-830D, with continuity buzzer | 1 | only one | $7.82 (in the Amazon order) | [B0GKFL2PT5](https://www.amazon.com/dp/B0GKFL2PT5) |
| Pocket scale, 200 g x 0.01 g | 1 | `Max 200g` | $5.97, free shipping | [eBay 920145838701](https://www.ebay.com/itm/920145838701) |
| Wire stripper and cutter, 22 to 30 AWG | 1 | only one | $9.63, free shipping | [eBay 147660963224](https://www.ebay.com/itm/147660963224) |
| Soldering iron kit, 60 W, with solder | 1 | only one | $4.00, free shipping | [eBay 206273267126](https://www.ebay.com/itm/206273267126) |
| Heat-shrink tube, 2.4 mm, 3:1, 1 m | 1 | `black`, `2.4mm` | $1.31 (in the AliExpress order) | [2255800712253350](https://www.aliexpress.us/item/2255800712253350.html) |
| | | **All of them** | **$38.51** | |

- **Screwdriver:** PH0, PH1 and the flat bit are only seen in the photos. Check them on arrival, and that the
  extension fits between the head's side walls.
- **Calipers:** need an LR44 cell, not included and not priced. Without one, take the Esydon on Amazon
  (B0C86NSBDK, $7.18, batteries included) in the Amazon order.
- **Wire stripper:** the page states 22 to 30 AWG and ships free from Michigan. If the wire measures 22 to 24 AWG, the ICC on Amazon
  (B00GJXW1Y0, $4.14) is enough.
- **Soldering iron:** no stand in the kit.

## Optional

Not needed now, not in the total.

| Item | Qty | When | Variant to select | Price | Link |
|---|---|---|---|---|---|
| M2.5 x 10 socket screws with nuts and washers, 30 sets | 1 | The driver board's standoffs do not hold (row 2) | `M2.5 30sets`, `10mm` | $2.02 + $2.51 shipping = $4.53 | [3256807412839579](https://www.aliexpress.us/item/3256807412839579.html) |
| 4-port USB-C hub with USB-A sockets (Lemorele) | 1 | The computer has fewer than two free ports | not read | about $8.43, shipping not read | [3256806852272455](https://www.aliexpress.us/item/3256806852272455.html) |

- **Longer servo cables:** skip until the boxed ones are measured. No 200 mm 3-pin 5264 cable is sold on its own;
  the nearest is Feetech's 260 mm one (DZ-XC00-0047, 2 x $0.33 on Alibaba), longer than parts-needed.md names.
- **Lever connectors:** only if you would rather not solder the resistor-to-wire joint: 5 x NC-222M,
  $2.42 ([3256804197498006](https://www.aliexpress.us/item/3256804197498006.html)). The ring's own pads still need
  solder.
- A hub with USB-A sockets can replace row 11 only if it sits within about 0.25 m of the base: that is all the camera cable left past the base.

## Ways to go lower, and what each one costs you

| Change | Saves | Trade-off |
|---|---|---|
| Ring light from SUMBULBS, `40mm 4W` / `Cold White 6500K`, $4.50 with free shipping: [3256805702729664](https://www.aliexpress.us/item/3256805702729664.html) | $3.22 | The page gives no thickness and no aluminium board. A ring thinner than 2.0 mm rattles in the head's rails. Measure on arrival. |
| Zeromall 3 in C-clamp 2-pack, $9.79: [B0H2V7MQ16](https://www.amazon.com/dp/B0H2V7MQ16) | $5.17 | No force rating and no screw size on the page, and it contradicts itself on the material. |
| AliExpress new-shopper prices ($1.09, max 1 per shopper) | about $6 on one item (the adapter) | Needs a new account. |
| AliExpress "$2.00 off on $15.00" coupon | $2.00 | Seen on the pages; not checked in a cart. |
| Temu basket for the USB-C cable, resistor and ties | $2.50 | Only if a Temu order of $20 or more is being placed anyway. The Temu resistor's page does not say it has wire leads. |
| M3x6 pan head, ISO 7045, A2-70, `M3x6 A2-70` / `50pcs Polished`, $2.38: [3256809786680210](https://www.aliexpress.us/item/3256809786680210.html) | $0.07 | Its drawing shows a 5.6 mm head (for M3x10). It was marked as failing a 5.5 mm limit; row 12 allows 5.0 to 5.6, so it may well be the better pick. |

## Not checked

- Sales tax, and the final cart totals at every store.
- Whether Alibaba keeps the $1.18 shipping at checkout, and whether AliExpress adds shipping or import charges in
  the cart.
- What is in each servo box, and how long the boxed servo cables are.
- The camera's 28 mm hole spacing, USB-A plug, lens width and closest focus.
- The adapter's 37 x 28 mm hole pattern (only on Waveshare's own page and a dearer AliExpress listing).
- The clamps' screw diameter and jaw height (no clamp page gives them).
- The M3x6 head width.
- Amazon prices for the resistor, wire, ties, screws and USB cables (Amazon showed a human check and was not
  read for those).
- Braided sleeve, barrel splitter and red stop button (optional in parts-needed.md): not priced.
- USB-A versions of rows 10 and 11.
- A 40 mm ring sold with its wires fitted: none found.
- Links outside the order and tools tables (the alternatives named in notes, "Optional" and "Ways to go lower"):
  not re-checked. Every link in the order and tools tables was re-opened on 2026-12-06.
- The calipers' US price follows the Australian dollar (the seller lists AU $4.99).
