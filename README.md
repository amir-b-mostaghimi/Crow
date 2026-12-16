# Crow — Tech Scouting & Opportunity Repo

A pure-Markdown, GitHub- and Obsidian-friendly scouting repository tracking emerging **tech startups & projects**, **research literature**, and **GitHub repositories** — built around an **Opportunity Lens** (*how a small team can build or adapt what's working*).

> **Current Focus:** Startups, companies, and monetized projects — starting with **AI + 3D Printing + ESP32 / Custom PCBs** (commercial micro-hardware, local-business B2B kits, and assistive tech).

---

## Repository Map

```text
Crow/
├── README.md                          # Repo overview & quickstart
├── config/
│   └── sources.json                   # Feed sources & search queries (HN, Tindie, Hackaday, Kickstarter, GitHub, arXiv)
├── inbox/                             # Auto-generated feed digests from scout.py for triage
├── startups/                          # ACTIVE TRACK
│   ├── README.md                      # Index of briefs & profile cards
│   ├── briefs/                        # Thematic deep-dive landscape briefs
│   └── profiles/                      # Individual startup/project cards with small-team playbooks
├── literature/                        # PLANNED TRACK (pre-wired in scout.py via --track literature)
├── github/                            # PLANNED TRACK (pre-wired in scout.py via --track github)
├── templates/                         # Reusable Obsidian/GitHub Markdown templates
│   ├── thematic-brief.md
│   └── startup-profile.md
├── scripts/
│   └── scout.py                       # Zero-dependency Python feed harvester -> inbox/
└── .github/workflows/
    └── scout.yml                      # Automated weekly scouting GitHub Action
```

---

## Featured Briefs & Profiles

- **Brief (2026-12-16):** [AI + 3D Printing + ESP32 / Custom PCBs: How Startups & Makers Help People and Make Money](startups/briefs/2026-12-16-ai-3dprint-esp32-landscape.md)
- **All Startup & Project Profiles (7):** [startups/README.md](startups/README.md)
- **Automated Feed Inbox:** [inbox/README.md](inbox/README.md)

---

## Running Automated Scouting Feeds

`scripts/scout.py` uses **Python 3 standard library only** (no `pip install` needed) and writes deduplicated Markdown digests into `inbox/`.

```bash
# Pull active global startups & hardware feeds across all regions (20 sources total)
python3 scripts/scout.py --track startups

# Focus on a single region (europe, asia-china, asia-japan-korea, north-america, india, latam, mena-africa, global)
python3 scripts/scout.py --track startups --region asia-china

# Pull all tracks including GitHub trending & arXiv literature
python3 scripts/scout.py --track all

# Dry-run without updating inbox/.seen.json or writing files
python3 scripts/scout.py --track startups --dry-run
```

Customize feeds, keywords, and limits anytime in [config/sources.json](config/sources.json).
