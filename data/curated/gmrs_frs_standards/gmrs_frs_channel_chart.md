---
id: "gmrs-frs-channel-chart"
title: "GMRS & FRS Official Channel Chart, Power Limits, and Bandwidth Rules"
category: "gmrs_frs_standards"
doc_type: "standard"
radio_model: "General"
fcc_part: "Part 95E (GMRS) & Part 95B (FRS)"
status: "verified"
last_updated: "2026-12-17"
tags:
  - gmrs
  - frs
  - channel-chart
  - frequencies
  - fcc-part-95
  - repeaters
  - bandwidth
  - power-limits
sources:
  - title: "47 CFR Part 95 Subpart E — General Mobile Radio Service (GMRS), §§95.1763, 95.1767, 95.1773"
    url: "https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-95/subpart-E"
  - title: "47 CFR Part 95 Subpart B — Family Radio Service (FRS), §§95.563, 95.567, 95.573"
    url: "https://www.ecfr.gov/current/title-47/chapter-I/subchapter-D/part-95/subpart-B"
---

# GMRS & FRS Official Channel Chart, Power Limits, and Bandwidth Rules

## GMRS & FRS Channel Chart — Summary of Key Rules

- **Shared Simplex Spectrum**: GMRS and FRS share the exact same **22 UHF simplex channels** in the 462 MHz and 467 MHz bands. An FRS radio and a GMRS radio tuned to the same channel (with matching bandwidth and CTCSS/DCS privacy code, or tones off) can legally talk to each other.
- **Repeater Exclusivity**: Only **GMRS** is permitted to use the **8 repeater input channels** (`467.5500–467.7250 MHz`, which pair with outputs on Channels 15–22 via a **+5.000 MHz offset**). FRS radios cannot transmit on repeater inputs.
- **Interstitial Channels (8–14)**: Both GMRS and FRS are strictly limited to **0.5 W ERP**, **12.5 kHz narrowband**, and **handheld-only** operation on Channels 8–14 (mobile/base stations cannot transmit on Ch 8–14).
- **Bandwidth Matching**: Channels 8–14 are always **Narrowband (12.5 kHz)**. Channels 1–7 and 15–22 are **Narrowband (12.5 kHz)** for FRS, while GMRS permits **Wideband (20 kHz authorized / 25 kHz channel spacing)** or Narrowband. When talking between GMRS and FRS, setting the GMRS radio to **Narrowband** prevents clipped/distorted audio on the FRS receiver.

## GMRS & FRS Channel Chart — All 22 Simplex Channels

| Channel | Frequency (MHz) | FRS Max Power (ERP) | GMRS Max Power (ERP) | FRS Max Bandwidth | GMRS Max Bandwidth | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| **1** | 462.5625 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **2** | 462.5875 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **3** | 462.6125 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **4** | 462.6375 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **5** | 462.6625 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **6** | 462.6875 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **7** | 462.7125 | 2 W | 5 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Shared interstitial |
| **8** | 467.5625 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only (no mobiles/bases) |
| **9** | 467.5875 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only |
| **10** | 467.6125 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only |
| **11** | 467.6375 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only |
| **12** | 467.6625 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only |
| **13** | 467.6875 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only |
| **14** | 467.7125 | 0.5 W | 0.5 W | 12.5 kHz (Narrow) | 12.5 kHz (Narrow) | Handheld only |
| **15** | 462.5500 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 15R output |
| **16** | 462.5750 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 16R output |
| **17** | 462.6000 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 17R output |
| **18** | 462.6250 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 18R output |
| **19** | 462.6500 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 19R output |
| **20** | 462.6750 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 20R output (Travel Tone 141.3 Hz) |
| **21** | 462.7000 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 21R output |
| **22** | 462.7250 | 2 W | 50 W | 12.5 kHz (Narrow) | 20 kHz (Wide/Narrow) | Main channel / Repeater 22R output |

## GMRS & FRS Channel Chart — 8 GMRS Repeater Pairs (GMRS Only)

On a GMRS repeater channel, your radio **receives** on the `462 MHz` output frequency and **transmits** `+5.000 MHz` higher on the `467 MHz` input frequency.

| Standard Slot | Repeater Label | RX Output (MHz) | TX Input (MHz) | Offset | Max Power (GMRS) | Max Bandwidth | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Ch 23** | **15R** | 462.5500 | 467.5500 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |
| **Ch 24** | **16R** | 462.5750 | 467.5750 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |
| **Ch 25** | **17R** | 462.6000 | 467.6000 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |
| **Ch 26** | **18R** | 462.6250 | 467.6250 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |
| **Ch 27** | **19R** | 462.6500 | 467.6500 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |
| **Ch 28** | **20R** | 462.6750 | 467.6750 | +5.000 MHz | 50 W | 20 kHz (Wide) | Common "Travel Tone" repeater channel (141.3 Hz CTCSS) |
| **Ch 29** | **21R** | 462.7000 | 467.7000 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |
| **Ch 30** | **22R** | 462.7250 | 467.7250 | +5.000 MHz | 50 W | 20 kHz (Wide) | GMRS only |

## GMRS & FRS Channel Chart — Practical Operator Notes

- **Why "Channels 23–50" on blister-pack radios (like Midland GXT1000VP4) are NOT repeaters**: Many consumer radios label preset combinations of Channels 1–22 + pre-programmed privacy codes as "extra channels" (e.g., Ch 23–50). On standard programmable GMRS radios (Wouxun, BTECH, Baofeng UV-5G, Radioddity, Midland MXT mobiles), Channels **23–30** correspond to **15R–22R** repeater pairs instead.
- **Channel 20 / 462.675 MHz + 141.3 Hz ("Travel Tone")**: Historically used as the GMRS highway/travel calling frequency and widely adopted by open travel repeaters. Always check `MyGMRS.com` for local repeater access policies and exact CTCSS/DCS tones before transmitting.
- **Avoid Simplex Interference on Active Local Repeaters**: Because Channels 15–22 share their frequency with repeater outputs (`462.550–462.725 MHz`), listen first or prefer Channels 1–7 for local simplex chats when near busy GMRS repeaters.
