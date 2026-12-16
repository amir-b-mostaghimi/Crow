---
title: "Based Hardware (Omi / OpenGlass)"
type: startup-profile
track: startups
date_added: 2026-12-16
category: "Open-Source AI Wearables"
stage: "startup"
hardware_stack:
  - Seeed XIAO ESP32-S3 Sense
  - Custom wearable PCB
  - 3D-printed glasses mount / enclosure
ai_stack:
  - Cloud LLMs (OpenAI)
  - Local LLMs (Ollama)
  - Real-time speech transcription & vision
monetization: "D2C wearable hardware + developer kits + open app ecosystem"
url: "https://www.omi.me"
tags:
  - startup
  - esp32
  - 3d-printing
  - wearables
  - open-source
  - assistive-potential
---

# Based Hardware (Omi / OpenGlass)

- **Category:** Open-Source AI Wearables
- **Stage / Scale:** Venture-backed / community-driven startup
- **Hardware & Fab Stack:** Started as *OpenGlass* using a Seeed Studio XIAO ESP32-S3 Sense, tiny LiPo battery, and a 3D-printed clip-on glasses mount (~$20–$25 BOM); evolved into the Omi wearable necklace and developer kit line.
- **AI Stack:** Real-time audio capture, transcription, and vision queries routed to cloud LLMs or local models (e.g., Ollama).
- **Business Model / Impact:** Direct-to-consumer hardware sales + open-source developer community that builds plugins/apps on top.
- **Related Briefs:** [AI + 3D Printing + ESP32 / Custom PCBs Landscape](../briefs/2026-12-16-ai-3dprint-esp32-landscape.md)

## What They Built
OpenGlass went viral by proving anyone could turn ordinary eyeglasses into AI smart glasses for roughly $25 using an off-the-shelf ESP32-S3 camera board and a 3D-printed housing. The team turned that momentum into Based Hardware and **Omi**, a broader open-source wearable ecosystem for always-on conversation capture, memory, and AI assistance.

## Why It Works
- **Zero-tooling viral validation:** A 3D-printed mount + XIAO ESP32-S3 Sense created an immediately buildable, shareable hardware demo before committing to injection molding.
- **Open-source wedge vs. closed giants:** Developers and privacy-focused users adopt it because they can inspect firmware and swap AI backends instead of being locked into a proprietary subscription.

## Opportunity Lens — Small-Team Build / Adapt Playbook
- **What a 1–3 person team can replicate:** The exact hardware pattern — clip-on XIAO ESP32-S3 Sense + custom 3D-printed ergonomic shell + phone companion app — costs under $25 in parts and can be prototyped in a single weekend.
- **How to adapt or specialize it:** Don't compete head-on with general-purpose AI wearables. Specialize the exact same clip-on hardware for a high-value vertical:
  - **Field-service / trades clip-on camera:** Hands-free HVAC, plumbing, or auto-repair inspection logger that turns photos + voice notes into structured job reports/invoices for local contractors.
  - **Low-cost assistive reader:** Clip-on glasses/collar badge for visually impaired users that reads medication bottles, menus, or bus numbers aloud on a single button press.
- **Estimated MVP path (30–60 days):**
  1. Weeks 1–2: Print ergonomic PETG/TPU clip shell for XIAO ESP32-S3 Sense + tactile button + 300mAh LiPo.
  2. Weeks 3–4: Pair with a minimal mobile PWA/app over BLE/Wi-Fi calling a multimodal vision/voice API.
  3. Weeks 5–8: Pilot with 5 local technicians or an occupational therapy clinic; validate willingness to pay before spinning a custom PCB.
- **Watch-outs / Constraints:** Battery thermal limits and continuous Wi-Fi drain kill wearable UX — use **push-to-capture** (button-triggered) instead of always-on streaming for a 10x easier v1.
