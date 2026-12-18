# Radio & RF Expert Knowledge Curriculum

This curriculum defines every domain area required for the local Ollama RAG to act as a **professional GMRS & RF technician**. Each section maps directly to target documents in `sources/catalog.yaml` and `data/curated/`.

---

## 1. Radio Hardware Coverage

### 1.1 Dedicated Reference: Baofeng UV-5R
- **Legal reality check**: Part 97 Amateur (Ham) HT — NOT FCC Part 95E type-accepted for GMRS or FRS transmit. Explain why people own it (monitoring, emergency study, ham license, comparing with Baofeng's legal Part 95E **UV-5G / UV-5G Plus**).
- **Complete Menu 0–40 reference**: exact options, defaults, and practical effects (`SQL`, `STEP`, `TXP`, `WN`, `TDR`, `SFT-D`, `OFFSET`, `R-CTCS`/`T-CTCS`, `R-DCS`/`T-DCS`, `BCL`, `STE`, `RP-STE`, `RPT-RL`, `ROGER`, `TOT`, etc.).
- **Modes & operation**: VFO (Frequency) vs MR (Channel) mode, manual simplex & repeater memory saving, dual-watch (`TDR`) pitfalls.
- **Hardware nuances**: Direct-conversion SoC (RDA1846) front-end overload near strong signals, SMA-Male radio body connector (needs SMA-Female antenna), spurious emissions, CHIRP programming + FTDI cable requirement.

### 1.2 Top 10 Popular GMRS Handhelds (HTs)
1. **Wouxun KG-935G Plus** — Enthusiast all-rounder, 5.5W, IP66, USB-C, custom tones/menus.
2. **Wouxun KG-UV9G Pro** — Superheterodyne receiver, 7-band receive scanner, SHTF/pre-programmed banks.
3. **BTECH GMRS-PRO** *(+ GMRS-V2 comparison)* — Bluetooth app programming, GPS sharing, text/SMS bursts, IP67.
4. **Baofeng UV-5G Plus** — Legal Part 95E counterpart to the UV-5R, budget friendly, USB-C, CHIRP support.
5. **Radioddity GM-30 / GM-30 Plus** — Popular budget GMRS HT, NOAA weather, DIY repeater slots.
6. **Tidradio TD-H3 GMRS & TD-H8 GMRS** — Bluetooth Odmaster app + direct USB-C programming.
7. **Rocky Talkie 5 Watt GMRS** — Ultra-rugged backcountry HT, cold-weather battery, simplified UI, no PC required.
8. **Midland GXT1000VP4 & GXT67 GMRS Pro** — Consumer blister-pack (non-repeater, fixed antenna, "extra channels" explained) vs heavy-duty 5W repeater-capable Pro model + Midland privacy code mapping.
9. **Rugged Radios GMR2 Plus** — Off-road / UTV handheld with helmet/intercom ecosystem.
10. **Wouxun KG-S88G** — Compact IP67 superheterodyne GMRS HT.

### 1.3 Top 5 Common Truck / Mobile GMRS Radios
1. **Midland MXT275** (15W) — Ultra-popular hidden-mount dash unit with all controls on the hand mic (include hardware revision notes on narrowband vs wideband).
2. **Midland MXT575** (50W) — Full legal GMRS max power with hidden-mount form factor and hand-mic controls; direct-to-battery power requirements.
3. **Wouxun KG-1000G Plus** (50W) — Enthusiast superheterodyne mobile/base with detachable faceplate, wide scanner RX, and dual-receive.
4. **BTECH GMRS-50V2** (50W) — Feature-rich, full-keypad mic, CHIRP-programmable 50W mobile.
5. **Rugged Radios GMR45** (45W) *(with sidebars on Midland MXT500 IP66 & Radioddity DB40-G/DB20-G)* — Off-road/overland staple with intercom compatibility.

---

## 2. Core RF Physics: "Range vs. Wall Penetration" & Settings

Many newcomers ask: *"What setting makes my radio reach farther vs. punch through walls at short distances?"* A true radio expert breaks this into **five distinct physical levers**:

1. **Frequency Band & Wavelength (VHF vs. UHF)**
   - **UHF (462–467 MHz, GMRS/FRS, ~65 cm wavelength)**: Shorter waves fit better through building apertures (windows, doorways, rebar gaps) and bounce cleanly via indoor multipath — **better wall & urban penetration**.
   - **VHF (136–174 MHz, MURS / 2m Ham, ~2 m wavelength)**: Longer waves diffract better over terrain ridges and suffer less foliage absorption — **better open-terrain & wooded line-of-sight range**.
   - *Key takeaway for GMRS*: GMRS is fixed on UHF, so you get strong urban/building performance inherently, while outdoor distance depends heavily on height, antenna pattern, and repeaters.

2. **Bandwidth: Wideband (25 kHz / ±5 kHz dev) vs. Narrowband (12.5 kHz / ±2.5 kHz dev)**
   - **Wideband** (allowed on GMRS Ch 1–7, Ch 15–22, and repeaters) produces louder, fuller audio and better signal-to-noise ratio when signals are strong/moderate.
   - **Narrowband** (mandatory on FRS and GMRS interstitial Ch 8–14) concentrates RF energy in half the spectrum width. Mismatching Wide on TX with Narrow on RX causes clipped/distorted audio; Narrow TX into Wide RX sounds quiet.

3. **Transmit Power (0.5W vs. 5W vs. 15W vs. 50W)**
   - Power follows a logarithmic curve (dBm): doubling power = +3 dB; **4x power = +6 dB** (~1 S-unit); **10x power (5W -> 50W) = +10 dB**.
   - Higher power helps overcome **building attenuation / foliage loss / noisy urban floors** at medium distance, **NOT the Earth's curvature or a solid mountain**.
   - Rule of thumb: **Height beats watts** for open-air distance; power helps punch through local attenuation (walls/trees) and reach a distant repeater cleanly ("full quieting").

4. **Antenna Gain & Radiation Pattern (Flat Plains vs. Canyons/Buildings)**
   - **Unity / 1/4-wave (~0 dBd / ~2.15 dBi, ~6 inches on GMRS)**: Radiates in a tall, fat donut — sends energy upward and downward as well as out. **Best for steep mountains, canyons, dense trees, and multi-story buildings.**
   - **High-gain collinear (3 dB to 6 dB, taller whips)**: Flattens the donut horizontally toward the horizon. **Best for flat highways, open plains, and reaching distant horizon repeaters** — can actually perform *worse* inside valleys or steep terrain because the signal overshoots!

5. **Receiver Settings (Squelch, Monitor, Superheterodyne vs. SoC)**
   - **Squelch (`SQL`)**: Sets the signal threshold to open the speaker. High squelch silences static but blocks weak distant stations; **Monitor button** temporarily opens squelch to hear faint fringe signals.
   - **Superheterodyne vs. Direct-Conversion SoC**: Superheterodyne radios (e.g., Wouxun KG-UV9G Pro, KG-1000G Plus, KG-S88G) reject adjacent interference and pull weak signals out of RF noise much better than cheap SoC radios (e.g., UV-5R).

---

## 3. Standards, Frequency Selection & Legal Compliance (FCC Part 95)

- **GMRS vs. FRS**: Shared 22 channels (462/467 MHz), wattage limits (FRS: 2W on Ch 1–7 & 15–22, 0.5W on Ch 8–14; GMRS: 5W on Ch 1–7, 0.5W on Ch 8–14, 50W on Ch 15–22 & repeaters), narrow vs wide bandwidth, detachable antennas, and repeater access.
- **Frequency & Channel Selection Guide**:
  - Cross-band tradeoffs (CB 27 MHz vs. VHF/MURS 136–174 MHz vs. UHF/GMRS 462–467 MHz vs. 915 MHz/2.4 GHz).
  - Why all GMRS channels share virtually identical UHF physics (~65 cm wavelength), so channel choice is driven by **legal wattage, bandwidth, and repeater sharing** (Ch 1–7 5W simplex/FRS interop, Ch 8–14 0.5W handheld-only short range, Ch 15–22 50W truck/base simplex with repeater awareness, Ch 23–30/15R–22R repeaters, Ch 20 Travel Tone `141.3 Hz`, Ch 16 trail convention).
- **Licensing & Immediate Family Scope**: $35 fee, 10-year term, no exam, FRN registration via FCC CORES & ULS, exact immediate family coverage (`47 CFR §95.1705` — why friends/cousins/coworkers are excluded), and callsign ID every 15 minutes and end of transmission.
- **Prohibited Uses & Edge Cases**: Encryption/scrambling, music, broadcasting, profanity, willful interference, business use restrictions, FAA/FCC 200 ft antenna height rules, emergency-exception realities (`§95.1731`), and **cross-border travel rules** (Canada ISED 2W fixed-antenna/no-repeater caps & Mexico restrictions).
- **Type Acceptance**: Part 95E vs Part 95B vs Part 97 (why UV-5R is illegal to transmit on GMRS).
- **Service Comparison**: When to choose FRS vs GMRS vs MURS vs CB vs Amateur Radio.

---

## 4. Repeaters & Zero-Internet Field Discovery

- **How repeaters work**: Input on `467.550–467.725 MHz` (+5.000 MHz offset), simultaneous output on `462.550–462.725 MHz` (Channels 15R–22R), cavity duplexer isolation, antenna height advantage (mountain/tower line-of-sight = 20–60+ miles).
- **CTCSS & DCS tones**: Access tones (TX tone) vs receive tone squelch (RX tone), split tones, tone scanning, why tones are NOT encryption.
- **Travel Tone**: Channel 20 (`462.675 MHz` output / `467.675 MHz` input) with `141.3 Hz` CTCSS.
- **Etiquette & directories**: MyGMRS.com open vs permission repeaters, pausing for courtesy beep / repeater tail, callsign ID, no kerchunking, FCC rules on internet-linked repeaters.
- **Offline / Blind Repeater Discovery & Dead-Zone Recovery**:
  - Importing local & travel-corridor repeater CSV snapshots into the local RAG before leaving Wi-Fi (`scripts/import_repeaters_csv.py`).
  - Finding repeaters blind with zero cell signal: scanning Ch 15–22 for hang-tails/CW IDs, using CTCSS/DCS Tone Scan, testing Ch 20R Travel Tone (`141.3 Hz`), and **front-panel keypad programming** without CHIRP or a PC.
  - Escaping RF dead zones: clearing RX tones so you hear *everything*, using the Monitor button, stepping outside metal vehicle cabs with an HT, moving to ridges/high ground, improvised counterpoise ("tiger tail"), and scheduled battery-saving emergency call windows.

---

## 5. Antennas, Feedline (Coax), Truck Installs & Home Base Stations

- **Handheld antenna upgrades**: Why stock "rubber ducks" are inefficient; 1/4-wave vs 1/2-wave whips; SMA-M vs SMA-F vs BNC quick-disconnect; adding a counterpoise ("tiger tail").
- **Truck/Mobile mounting**: Center-of-roof NMO mount (ideal 360° ground plane) vs hood/ditch bracket (directional pattern) vs fiberglass/NGP setups.
- **SWR tuning**: What Standing Wave Ratio measures, reflected power damage to 50W finals, checking SWR with a UHF meter or NanoVNA.
- **Coax attenuation at 462 MHz**: Why RG-58 is okay for a 12-ft truck run (~1.2 dB loss) but terrible for a 100-ft base station run (~10 dB loss = 90% power gone!) where LMR-400 is required.
- **Home Base Stations & Lightning Grounding**: Elevated fiberglass base antennas (Ed Fong DBJ-GMRS, Tram 1486, Comet GP-6), coax surge arrestors (PolyPhaser), mast grounding, and **NEC Article 810** single-point bonding to the home electrical ground rod.
- **RF Exposure / MPE Safety**: Safe standoff distances for 5W HTs vs 50W mobiles/base stations (FCC OET Bulletin 65).

---

## 6. DC Electrical Fundamentals, Power & Batteries

- **Ohm's Law & Power Law**: $V = I \times R$ and $P = V \times I$ applied to radios (why a 50W RF transmitter draws ~10–12A DC at 13.8V).
- **Voltage Drop & Wire Gauge (AWG)**: Round-trip cable length sizing for 5A, 15A, and 25A — why thin wire or cigarette lighter sockets cause 50W mobiles to reboot or distort on transmit.
- **Duty Cycle & Battery Runtime**: 5/5/90 TX/RX/Standby runtime math for Li-Ion HTs and LiFePO4 off-grid/base banks; Li-Ion vs NiMH vs LiFePO4 vs AGM cold-weather behavior & charging safety.
- **Power Supplies & Fusing**: Linear vs switching bench PSUs (avoiding switching/MPPT RFI), Anderson Powerpole polarity standards, and proper fuse sizing near the battery positive terminal.

---

## 7. Radio Hardware Architecture & Diagnostics

- **Receiver Design**: Superheterodyne (IF stages & crystal filters) vs Direct-Conversion SoC (`RDA1846`/`BK4819`) and why budget HTs suffer front-end overload/desense near strong signals.
- **Transmitter Chain & Purity**: PA finals, low-pass harmonic filtering, why transmitting without an antenna/dummy load blows finals, and spurious emission testing.
- **Test Bench Essentials**: 50-ohm dummy loads, UHF SWR/wattmeters, NanoVNA (antenna & coax testing), and TinySA (harmonic checks & RFI hunting).
- **Accessory Hardware & Durability**: Kenwood K1 2-pin vs Motorola M1 vs Midland 2-pin vs RJ45 mic pinouts, speaker mics, headsets, IP54/IP66/IP67 ratings, and 50W thermal management.

---

## 8. Firmware, Programming & Compliance

- **Firmware Updates & Hardware Revisions**: Checking board/firmware versions before flashing, brick recovery, and why flashing another radio's raw `.img` can brick a unit.
- **Locked Part 95E vs. Unlocked / Custom Firmware**: What unlocking technically changes, why modifying certified RF parameters violates FCC Part 95E, and why transmitting out-of-band without matching low-pass filters causes illegal harmonic splatter.
- **Software & Cables**: CHIRP ("Download From Radio" first!), OEM CPS, RT Systems, Bluetooth apps (Odmaster, BTECH Programmer), FTDI vs counterfeit Prolific USB-serial drivers, and fleet CSV channel banks.

---

## 9. On-Air Behavior, Etiquette & Emergency Comms

- **On-Air Procedure**: Listening first, making your first call (`"<Callsign> monitoring"`, `"<Callsign> clear"`), natural 15-minute & end-of-transmission FCC callsign ID.
- **Mic & Repeater Discipline**: Holding mic 2–3 inches away, pressing PTT + pausing 0.5–1 second before speaking, waiting for courtesy beeps, leaving 2–3 second break-in gaps, no kerchunking, respecting TOT, and checking into local nets.
- **Language & Field Craft**: Why GMRS/NIMS uses **plain English** instead of CB 10-codes, ITU phonetic alphabet, signal reports, off-road convoy/spotter etiquette, and ignoring jammers ("don't feed the trolls").
- **NOAA Weather & Disaster Plans**: All 7 NOAA frequencies (`162.400–162.550 MHz`), SAME alerts, PACE family/neighborhood comms plans, and battery-saving check-in schedules.

---

## 10. RFI / Noise Hunting & Field Troubleshooting

- **Vehicle Interference Suppression**: Tracking down LED lightbar RFI, alternator whine, fuel pump noise, and noisy 12V USB-C chargers using Fair-Rite ferrites (Mix 31 vs Mix 43) and chassis bonding.
- **Field Diagnostic Playbooks**:
  - *"I can hear them, why can't they hear me?"* (50W vs 5W alligator asymmetry, TX CTCSS mismatch, offset error, high SWR).
  - *"Audio is clipped, muffled, or quiet"* (Wideband 25 kHz vs Narrowband 12.5 kHz mismatch).
  - *"Repeater won't open"* (offset direction, split tones, terrain line-of-sight).
