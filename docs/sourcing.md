# Sourcing archive for the six-servo arm

> For the four-servo camera arm, use the [current shopping list](shopping-list.md) and
> [part specifications](parts-needed.md). The 70 mm ring and six-servo quantities below belong to the older design.

All prices were checked on **2026-12-05**, before tax and shipping unless a row says otherwise. Nothing was bought, and no account was used or created.

- **Amazon** prices are from amazon.com (US store) with no delivery address set. Amazon showed "FREE delivery ... on orders over $25" to its default US location.
- **AliExpress** prices are from the item page for the exact variant named, at the regular price. The site also showed lower "new shopper" prices, which are left out here. No ship-to country was set, so shipping is **not confirmed**.
- **Kit stores** (Seeed, WowRobo, PartaBot, Autodiscovery, Robonine, RobotEd) price shipping at checkout. Shipping is **not confirmed** for any of them.
- Prices copied from the official SO-ARM100 README (for example Alibaba at $13.89 per servo) were **not re-checked today** and are labelled that way.

The [December 5 shopping list](shopping-list.old-2026-12-05.md) includes US shipping for the older build.

Source for the official parts list: [TheRobotStudio/SO-ARM100 README](https://github.com/TheRobotStudio/SO-ARM100), sections "Parts for One Follower Arm" and "Kits".

## Summary table (individual route, picks)

| # | Item | Pick | Price (USD) | Link |
|---|---|---|---|---|
| 1 | 6x servo | Feetech STS3215 **C018, 12V 30 kg.cm, 1/345**. A 5-pack plus 1 single from WowRobo | 74.95 + 15.99 = **90.94** | [WowRobo C018](https://shop.wowrobo.com/products/feetech-sts3215-servo-12v-30kg-high-torque-servo-for-so-arm100) |
| 2 | Bus servo adapter | Waveshare Bus Servo Adapter (A) | **12.47** (Amazon) / 4.99 (Waveshare direct) | [Amazon B0CTMM4LWK](https://www.amazon.com/dp/B0CTMM4LWK) |
| 3 | Power supply | 12V 5A 60W UL listed, 5.5x2.1 mm plug | **15.99** | [Amazon B0BPSQ84TT](https://www.amazon.com/dp/B0BPSQ84TT) |
| 4 | Wrist camera | innomaker 16MP IMX298 PDAF autofocus, 32x32 mm board, UVC | **32.00** | [Amazon B0G2VZP6SL](https://www.amazon.com/dp/B0G2VZP6SL) |
| 5 | Ring light | Adafruit 5137 cool white ring, 70 mm, 5V USB with switch | **9.95** | [Adafruit 5137](https://www.adafruit.com/product/5137) |
| 6 | E-stop | 22 mm latching red mushroom e-stop in a box (2NC, 10A) + 5.5x2.1 18AWG pigtail pairs | 9.99 + 6.99 = **16.98** | [Amazon B07RGFG3KP](https://www.amazon.com/dp/B07RGFG3KP), [pigtails B0DVLLVBVH](https://www.amazon.com/dp/B0DVLLVBVH) |
| 7a | M3 heat-set inserts | ruthex RX-M3x5.7, 100 pcs | **9.99** | [Amazon B08BCRZZS3](https://www.amazon.com/dp/B08BCRZZS3) |
| 7b | M3 screws | M3 socket head assortment, 1120 pcs (6-30 mm) | **9.99** | [Amazon B0FGV5FCBN](https://www.amazon.com/dp/B0FGV5FCBN) |
| 7c | USB cable (adapter to PC) | etguuds USB-A to USB-C, 2 ft, 2-pack | **6.99** | [Amazon B0B8D4DS19](https://www.amazon.com/dp/B0B8D4DS19) |
| 7d | 2 table clamps | Mr. Pen 6" bar clamps, 2-pack (the official BOM's link) | **8.85** | [Amazon B092L925J4](https://www.amazon.com/dp/B092L925J4) |
| 8 | Filament | Bambu Lab PLA Matte, 1 kg each: Ivory White, Ash Grey, Mandarin Orange | 3 x 15.99 = **47.97** | [Bambu US store](https://us.store.bambulab.com/products/pla-matte) |

### Totals

| Route | What it includes | Total |
|---|---|---|
| **Individual (12V, picks above)** | Servos, adapter, PSU, USB cable and clamps ($135.24), plus extras ($126.88) | **$262.12** + shipping |
| Individual, official 7.4V variant | Same, but with 6x C001 from WowRobo ($90.94) and the Facmogu 5V 4A PSU ($12.34) | **$258.47** + shipping |
| **Kit: Autodiscovery follower-only (EU)** | Kit €210.00 (6x C001 7.4V, controller board, USB-C cable, power cable, table clamp), plus the same extras ($126.88) | **€210.00 + $126.88** + shipping |
| Kit: PartaBot follower-only (US) | Kit $249.00 (12V, includes printed PLA+ parts; **out of stock**), plus extras | **$375.88** + shipping |

The extras are the camera, ring light, e-stop with pigtails, inserts, screws and 3 kg of filament. Both routes need them, because we print our own matte parts either way.

The EUR and USD amounts are not added together, because no exchange rate was checked today. At any rate near 1 EUR = 1.0-1.2 USD, the Autodiscovery kit costs about $210-252, against $135 for the same core parts bought individually.

**Verdict: the individual route is cheaper by roughly $75-115 on the core parts.** It also lets us choose the 12V servos. A kit only makes sense if you want a single EU seller and one parcel.

---

## 1. Servos: Feetech STS3215 (6 pcs)

**What the official BOM says:** the follower uses **6x STS3215 7.4V, 1/345 gear (C001)**, powered by a **5V** supply (README note: about 16.5 kg.cm at 6V). The README also offers a **12V 30 kg.cm** version (C018, also 1/345) as the stronger option. That version needs a **12V 5A+** supply instead of the 5V one.

The C044 (1/191) and C046 (1/147) servos are **for the leader arm only**, so we do not need them. All 6 follower servos must be the same voltage.

| Option | Store | Price | Notes |
|---|---|---|---|
| **C018 12V**: 5-pack + 1 single | [WowRobo](https://shop.wowrobo.com/products/feetech-sts3215-servo-12v-30kg-high-torque-servo-for-so-arm100) | $74.95 + $15.99 = **$90.94** ($139.90 for a 10-pack, which leaves 4 spares) | In stock on 2026-12-05. Shipping is calculated at checkout (not confirmed). |
| C001 7.4V: 5-pack + 1 | [WowRobo](https://shop.wowrobo.com/products/feetech-sts3215-c001-servo-7-4v-19-5kg-high-torque-servo-for-so-arm100-101) | $90.94 | Same pricing as the C018 |
| 6pcs C018 (variant "6pcs STS3215-C018") | [AliExpress 3256812634240613](https://www.aliexpress.com/item/3256812634240613.html) | **$141.39** | 4.1 stars, 500+ sold. The same listing has "6pcs STS3215-C001" at $138.56. Shipping not confirmed. |
| 6pcs C001 7.4V | [AliExpress 3256809204674483](https://www.aliexpress.com/item/3256809204674483.html) | $137.65 | 5.0 stars, 143 sold |
| 6pcs 12V 30 kg | [AliExpress 3256811512253302](https://www.aliexpress.com/item/3256811512253302.html) | $155.60 | 4.7 stars, 191 sold |
| C018 single | [Amazon B0FGNTDV3Y](https://www.amazon.com/dp/B0FGNTDV3Y) | $29.99 each ($179.94 for 6) | Spec on the page: 1/345, 30 kg.cm @12V, stall 2.7 A @12V |
| C001 (official BOM link) | [Alibaba](https://www.alibaba.com/product-detail/Top-Seller-Low-Cost-Feetech-STS3215_1600999461525.html) | $13.89 each (README price, **not checked today**) | Minimum order and shipping vary |

**Pick: 6x C018 12V from WowRobo, $90.94.**

- **Same price as the 7.4V parts.** WowRobo sells C001 and C018 at the same price.
- **More torque and less heat.** The C018 gives about 30 kg.cm against 16.5-19.5 kg.cm. An inspection arm holds poses for a long time, with the camera and ring light at the wrist, so the extra margin means less sag and less heating at the shoulder.
- **Commercial kits use 12V.** Seeed's Pro kits and PartaBot ship 12V C018 servos in the follower.
- **Cost of choosing 12V:** a 12V 5A supply (item 3) instead of 5V.

Choose C001 + 5V only if you want to match the official BOM exactly.

## 2. Bus servo adapter

| Option | Store | Price | Notes |
|---|---|---|---|
| **Waveshare Bus Servo Adapter (A)** | [Amazon B0CTMM4LWK](https://www.amazon.com/dp/B0CTMM4LWK) | **$12.47** | The official BOM board. Has a DC5521 jack and a screw terminal, plus a USB-C port to the PC. |
| Same board, direct | [Waveshare SKU 25514](https://www.waveshare.com/bus-servo-adapter-a.htm) | $4.99 | Cheapest, but Waveshare shipping is extra and not confirmed. Worth it only if you combine it with other Waveshare items. |
| Same board, AliExpress | [AliExpress 3256812406174054](https://www.aliexpress.com/item/3256812406174054.html) | $9.75 | Reseller, 9 sold |
| Feetech FE-URT-1 | [Seeed](https://www.seeedstudio.com/Feetech-FE-URT-1-p-6705.html) $10.00; [AliExpress 3256809430282004](https://www.aliexpress.com/item/3256809430282004.html) $10.69 | | Feetech's own USB-to-TTL/485 programmer. Bulkier, and not the board the LeRobot docs show. |

**Pick: Waveshare Bus Servo Adapter (A).** It is the board in the official BOM and the LeRobot assembly guide.

Power note: Waveshare's wiki lists the input as "9~12.6V (should match servo voltage)". The board passes the supply straight to the servos, so the supply voltage must match the servos. The official 7.4V build runs it from 5V. With C018 servos, feed it 12V.

## 3. Power supply

The adapter jack is **5.5x2.1 mm**. Size the supply for 6 servos. Stall current is 2.7 A per servo at 12V, but the servos rarely stall together, which is why the README asks for 5A+.

| Option | Store | Price | Plug | Notes |
|---|---|---|---|---|
| **12V 5A 60W, UL listed** | [Amazon B0BPSQ84TT](https://www.amazon.com/dp/B0BPSQ84TT) | **$15.99** | 5.5x2.1 (native) | The listing says "original DC output size is 5.5mm x 2.1mm" |
| Facmogu 12V 5A | [Amazon B0711Q5B49](https://www.amazon.com/dp/B0711Q5B49) | $11.99 | 5.5x2.5, "also compatible" with 5.5x2.1 | A 2.5 mm plug can sit loose on a 2.1 mm jack, so avoid it |
| Waysse 12V 5A | [Amazon B08C594VNP](https://www.amazon.com/dp/B08C594VNP) | $9.99 | 5.5x2.5 ("compatible with 2.1") | Same caveat |
| *7.4V route:* Facmogu 5V 4A (official BOM) | [Amazon B087LY41PV](https://www.amazon.com/dp/B087LY41PV) | $12.34 | 5.5x2.1 | Only for C001 servos |

**Pick: the 12V 5A UL-listed supply (B0BPSQ84TT), $15.99.** It has a native 2.1 mm plug and a safety listing. All of these are US-plug units; see the local notes below for other countries.

## 4. Wrist USB camera

**Fit:** the official SO-101 wrist camera mounts (`Optional/Wrist_Cam_Mount_32x32_UVC_Module`, `SO101_Wrist_Cam_Hex-Nut_Mount_32x32_UVC_Module`) take a **32x32 mm board with 4x M2 holes**. Their recommended camera is innomaker B0CNCSFQC1, which is 1080p, 130° and **fixed focus**. That is good for an overview, but weak for close-range inspection.

| Option | Store | Price | Notes |
|---|---|---|---|
| **innomaker 16MP IMX298, phase-detect autofocus** | [Amazon B0G2VZP6SL](https://www.amazon.com/dp/B0G2VZP6SL) | **$32.00** | 32x32 mm PCBA with 4x M2 holes (2.2 mm). FOV 77.8° diagonal. The listing says "native UVC driver on Windows 11/10/7, Mac OS, Linux". **Minimum focus distance not stated** in the listing. |
| innomaker 1080p 130° fixed focus (official mount's recommendation) | [Amazon B0CNCSFQC1](https://www.amazon.com/dp/B0CNCSFQC1) | $18.99 | 32x32 mm, M12 lens. Cheapest sure fit, but fixed focus and wide angle. |
| ELP OV2710 1080p autofocus board | [Amazon B07PMJY6Q4](https://www.amazon.com/dp/B07PMJY6Q4) | $48.99 | Listing gives the size as "32x32mm/38*38". UVC on Win/Mac/Linux. |
| Arducam 8MP IMX219 autofocus, metal case | [Amazon B09BR1RNSN](https://www.amazon.com/dp/B09BR1RNSN) | $38.99 | Focus range 10 cm to infinity (stated). The case is **not** a 32x32 bare board, so the official mounts won't fit without a custom mount. |
| 8MP IMX179 autofocus module | [AliExpress 3256805285191434](https://www.aliexpress.com/item/3256805285191434.html) | $34.27 | Board size not confirmed |

**Pick: innomaker IMX298 PDAF, $32.** It has the same footprint and brand as the official mount's recommended camera, and adds autofocus. Over USB 2.0, expect about 1080p30 MJPEG in practice. Check the minimum focus distance on arrival; the fallback is the Arducam, which states 10 cm.

## 5. LED ring light

The ring needs to fit **around the 32x32 board** (diagonal about 45 mm) or around the lens barrel.

| Option | Store | Price | Notes |
|---|---|---|---|
| **Adafruit 5137 cool white ring, 70 mm, 5V USB, on/off switch** | [Adafruit](https://www.adafruit.com/product/5137) | **$9.95** | 70 mm outer diameter. Core Electronics lists the PCB ring width as 5 mm, which gives about 60 mm inner diameter (**not verified**). Not addressable, but can be PWM-dimmed. Also sold by The Pi Hut, Core Electronics and other resellers. |
| HIGH CLOUD 48-LED USB ring (microscope type), dimmable, 5V | [AliExpress 3256808510177541](https://www.aliexpress.com/item/3256808510177541.html) | $19.74 | Larger and heavier for a wrist. Inner diameter not confirmed. |
| USB microscope LED ring, adjustable | [Amazon B0CP6FXRCL](https://www.amazon.com/dp/B0CP6FXRCL) | $12.99 | Same caveats |

**Pick: Adafruit 5137.** It is light, runs from USB 5V, and is white only, which suits neutral inspection photos. It needs a small printed bezel that holds the ring around the camera board. Measure the real inner diameter before designing the bezel.

## 6. Emergency stop / inline DC switch

The switch goes in series on the **DC+ line between the PSU and the adapter**, so it must carry the full supply current (5 A).

| Option | Store | Price | Rating | Notes |
|---|---|---|---|---|
| **22 mm latching mushroom e-stop in a box, 2NC** | [Amazon B07RGFG3KP](https://www.amazon.com/dp/B07RGFG3KP) | **$9.99** | 10 A | Wire one NC contact in series, using a male/female 5.5x2.1 pigtail pair |
| 5.5x2.1 18AWG pigtails, 2 pairs, "12V 5A" | [Amazon B0DVLLVBVH](https://www.amazon.com/dp/B0DVLLVBVH) | $6.99 | 5 A | For the e-stop wiring |
| Inline rocker switch, 5.5x2.1, 16 AWG | [Amazon B0BZJ5CKXG](https://www.amazon.com/dp/B0BZJ5CKXG) | $9.99 | "max 100W" (about 8 A at 12V) | Plug-and-play, but not a real e-stop |
| Corpco inline switch | [Amazon B01K2Q71TY](https://www.amazon.com/dp/B01K2Q71TY) | $5.49 | **2 A, too low; do not use** | |
| Pi Hut / SparkFun inline barrel switch | [Pi Hut](https://thepihut.com/products/in-line-power-switch-for-2-1mm-barrel-jack) £2.20; [SparkFun](https://www.sparkfun.com/barrel-jack-power-switch-m-f-3.html) $3.50 | | Rating not checked; probably low | |

**Pick: the e-stop box plus pigtails, $16.98.** A latching red button is what you want to hit in a hurry. Cutting power makes the arm go limp, so it will drop onto the workpiece. Keep the work area clear below the arm.

## 7. Screws, inserts, cables, clamps

- **Stock SO-101 hardware:** the servos ship with the screws the frame needs. The official hex-nut wrist camera mount additionally needs **2x M3x8 screws and 2x M3 nuts**.
- **Heat-set inserts:** `docs/printer.md` specifies a 4.0 mm hole, 5.5 mm deep.
  - **Pick: [ruthex RX-M3x5.7, 100 pcs, Amazon B08BCRZZS3](https://www.amazon.com/dp/B08BCRZZS3), $9.99.** ruthex designs these for a 4.0 mm hole. The insert is 5.7 mm long, so make the hole **at least 6.5 mm deep**, not 5.5.
  - Alternative: [Prusa M3 heat-set inserts, 100 pcs](https://www.prusa3d.com/en/product/heat-set-inserts-m3-standard-100-pcs/), $11.99.
  - Alternative: [AliExpress 3256806651793931](https://www.aliexpress.com/item/3256806651793931.html), 4.9 stars, 10,000+ sold, sold in several M3 sizes (OD 4.2/4.5/5 mm, L 3-6 mm). The price per variant was not checked; the listed regular price is $8.32. OD 5 parts need a bigger hole than 4.0 mm.
- **Screws:**
  - **Pick: [M3 socket head assortment, 1120 pcs, Amazon B0FGV5FCBN](https://www.amazon.com/dp/B0FGV5FCBN), $9.99.**
  - Alternative: [400 pcs, B0B51BFSWZ](https://www.amazon.com/dp/B0B51BFSWZ), $7.99.
  - Get M3 nuts too, if the assortment lacks them.
- **USB cable (adapter to PC):**
  - **Pick: [etguuds USB-A to USB-C 2-pack, B0B8D4DS19](https://www.amazon.com/dp/B0B8D4DS19), $6.99.**
  - If your computer has only USB-C ports, take a C-to-C cable instead: [Anker 2-pack B088NMR44C](https://www.amazon.com/dp/B088NMR44C), $9.99.
  - The camera and ring light bring their own cables. Bundle them with the black braided sleeve chosen in `decisions.md`.
- **2 table clamps:**
  - **Pick: [Mr. Pen 6" bar clamps 2-pack, B092L925J4](https://www.amazon.com/dp/B092L925J4), $8.85.** This is the official BOM's link, and it is orange, which matches the optional accents.
  - Alternative: [IRWIN Quick-Grip 6" C-clamp B0000CCXVU](https://www.amazon.com/dp/B0000CCXVU), $14.28 each.

## 8. Filament: matte PLA, 1.75 mm

The official guide specifies **PLA+**. Matte PLA has somewhat weaker layer adhesion, so print the load-bearing links with 4+ walls. [strength.md](strength.md) puts numbers on that (22 MPa across layers for Bambu PLA Matte against 31 to 37 for standard PLA and PLA+) and recommends PLA+ or standard PLA for the load-bearing parts, keeping matte PLA for the camera mount, clips and covers. The follower prints use well under 1 kg; buy 1 kg of each colour.

| Option | Store | Price per kg | Colours checked | Notes |
|---|---|---|---|---|
| **Bambu Lab PLA Matte** | [Bambu US store](https://us.store.bambulab.com/products/pla-matte) | **$15.99** (MSRP). Mix and match: $15.34 each for 4+, $11.99 each for 6+ | Ivory White confirmed on the page. Ash Grey and Mandarin Orange are in Bambu's matte range but **were not checked on today's page**. | RFID is irrelevant on the QIDI. Prints fine as normal PLA. |
| Elegoo PLA Matte | [Elegoo US](https://us.elegoo.com/products/pla-matte-filament-1-75mm-colored-1kg) $17.99; [Amazon](https://www.amazon.com/dp/B0CFV3WF7P) about $15.99 | | Matte White, Slate Grey, Orange (confirmed in the store) | Slate Grey is likely **darker** than "light grey" |
| Polymaker PolyTerra / Panchroma Matte | [Amazon search](https://www.amazon.com/s?k=Polymaker+panchroma+matte+PLA+1.75) about $17.39-17.99 | | **Not verified** (fetch failed) | Widely sold in the EU and UK too (e.g. Rapid, Galaxus, TME) |

**Pick: Bambu PLA Matte in Ivory White, Ash Grey and Mandarin Orange, 3 x $15.99.** It has a true light grey, and the price is lowest per kg. Elegoo is the fallback if Ash Grey is out of stock, but its grey is darker.

---

## Kit options compared

| Kit | Store | Price | Follower only? | What's in it |
|---|---|---|---|---|
| **LeRobot SO(101) Follower Arm, parts (unassembled)** | [Autodiscovery (EU)](https://autodiscovery.eu/en/products/so-101-kit) | **€210.00** (assembled €268.82) | Yes | 6x STS3215 1/345 (C001 7.4V), 1 motor board, 1 USB-C cable, 1 power cable, 1 table clamp. The follower-only parts list does **not** clearly mention printed parts. |
| SO-ARM101 (Follower only) | [PartaBot (US)](https://partabot.com/products/so-arm101-follower-only) | $249 unassembled / $299 assembled | Yes | 12V servos, printed in PLA+. **Out of stock** on 2026-12-05. |
| SO-ARM101 Package 1 | [WowRobo](https://shop.wowrobo.com/products/so-arm101-diy-kit-assembled-version-1) | $199 | No | Printed parts plus 12 servos for both arms. Package 2 (both arms + camera) is $259. |
| SO-101 Pro Servo Motor Kit / Pro Unassembled Bundle | [Seeed](https://www.seeedstudio.com/SO-101-Low-Cost-AI-Arm-Kit-Pro-p-6427.html) | $249.90 / $312.80 | No | Leader + follower, with a 12V 1/345 follower. The page's comparison table says $189 / $295, which **does not match** the structured price, so check at checkout. |
| SO-ARM101 Black & White | [Robonine](https://robonine.com/shop/so-arm101-black-white-robotic-arm-kit/) | $329 | No | Both arms plus a wrist camera |
| SO-101 Electronics Only / Full Kit | [RobotEd (CH)](https://roboted.ch/en/shop/so-101-robot-arm-kit) | CHF 299.95 / 349.95 | No | Both arms |

**Conclusion:** only Autodiscovery and PartaBot sell a follower-only kit, and PartaBot is out of stock. Every other kit includes a leader arm or printed parts that we would not use.

Autodiscovery costs **€210 for parts that cost about $135 individually**, and it only comes with 7.4V servos. **Go individual** unless a single EU parcel matters more than about $75-115.

## Local seller checklist (country not yet confirmed)

- **Mains plug and voltage on the PSU.** The Amazon US picks have US plugs. Buy a 12V 5A, 5.5x2.1 mm, CE/UKCA/PSE/RCM-marked adapter locally instead.
- **Official local kit sellers** (from the SO-ARM100 README):
  - EU: Autodiscovery, RobotEd (CH)
  - Japan: Akizuki Denshi
  - Korea: RoboSEasy, BrainUs
  - China: Taobao links in the README
  - US: PartaBot, ForgeMotion Labs
- **Local resellers of the same parts:**
  - Waveshare adapter and Feetech servos: Switch Science (JP), Core Electronics or Little Bird (AU), Pakronics (NZ), RobotShop, OpenELAB (EU)
  - Adafruit ring light: The Pi Hut (UK), Core Electronics (AU), Pimoroni
- **Import costs:** WowRobo and AliExpress ship from China, so check duty or VAT thresholds and delivery time to your country. Robonine estimates import duty at checkout.
- **Filament:** buy locally (for example 3DJake or Galaxus in the EU). Filament is heavy, so international shipping often costs more than the spool.
- **Prices change.** Re-check before ordering, especially AliExpress, where prices differ by ship-to country and by account.
