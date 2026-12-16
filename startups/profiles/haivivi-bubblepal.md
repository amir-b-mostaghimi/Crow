---
title: "Haivivi (BubblePal)"
type: startup-profile
track: startups
date_added: 2026-12-16
category: "AI Companion Hardware / Toys"
stage: "series-a"
hardware_stack:
  - Low-cost Wi-Fi/audio MCU module
  - Clip-on silicone/plastic puck enclosure
ai_stack:
  - Cloud conversational LLMs
  - Voice cloning & character personas
monetization: "Hardware ($129–$149) + recurring AI membership / lifetime software tier"
url: "https://www.haivivi.com"
tags:
  - startup
  - ai-companions
  - modular-hardware
  - hardware-plus-saas
---

# Haivivi (BubblePal)

- **Category:** AI Companion Hardware / Toys
- **Stage / Scale:** ~$28M Series A (200M RMB); 10,000+ units sold in month one and **200,000+ total units sold** globally.
- **Hardware & Fab Stack:** Compact, low-complexity Wi-Fi/audio pendant that attaches onto *existing* plush toys (rather than manufacturing full plush lines).
- **AI Stack:** Cloud conversational voice models with character personas and companion app configuration.
- **Business Model / Impact:** ~$129–$149 retail hardware margin paired with membership/subscription revenue to cover ongoing LLM inference costs.
- **Related Briefs:** [AI + 3D Printing + ESP32 / Custom PCBs Landscape](../briefs/2026-12-16-ai-3dprint-esp32-landscape.md)

## What They Built
BubblePal is a small conversational AI "brain puck" that straps onto any child's existing stuffed animal, instantly turning a static plushie into an interactive voice companion. By decoupling the electronics from the plush body, Haivivi avoided complex textile SKUs and scaled rapidly.

## Why It Works
- **"Modular parasitism" strategy:** Instead of replacing things people already love and own, attach an intelligent $15-BOM puck to them.
- **Clean subscription justification:** Parents understand that continuous voice AI has ongoing cloud costs, allowing Haivivi to bundle recurring software tiers.

## Opportunity Lens — Small-Team Build / Adapt Playbook
- **What a 1–3 person team can replicate:** The **clip-on / strap-on AI puck** architecture using an ESP32-S3, MEMS microphone (INMP441), I2S amp (MAX98357A), small speaker, and a 3D-printed snap-fit enclosure.
- **How to adapt or specialize it:** Apply "modular parasitism" outside children's toys (which carry heavy COPPA/toy-safety certification burdens):
  - **Local museum / boutique retail / tour-guide talker:** Branded 3D-printed ESP32 voice pucks clipped onto exhibits, store displays, or rental bikes that answer visitor questions in multiple languages.
  - **Language-practice desk puck:** Push-to-talk ESP32-S3 puck for adult language learners (Spanish/Japanese/English) with a dedicated 3D-printed shell and bring-your-own-key or low-cost subscription.
- **Estimated MVP path (30–60 days):** Start with open-source **Xiaozhi AI** firmware on ESP32-S3 + custom 3D-printed puck enclosure (2–3 weeks) -> pilot with 1 local museum, language school, or Airbnb host network -> transition to a single small custom PCB via JLCPCB once 25+ units are pre-sold.
- **Watch-outs / Constraints:** Children's products trigger strict safety (choking, battery certification) and privacy laws (COPPA/GDPR-K). Small teams should target **adult, B2B hospitality, or educational-institution** niches first.
