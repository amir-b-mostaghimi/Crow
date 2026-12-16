# Scouting Inbox

Automated feed pulls from [scout.py](../scripts/scout.py) land here as dated Markdown digests (`YYYY-MM-DD-feed-digest.md`).

## Triage Workflow
1. Run the scout script locally (`python3 scripts/scout.py --track startups`) or wait for the scheduled GitHub Action.
2. Skim the latest digest in `inbox/`.
3. Promote promising startups or projects into `startups/profiles/` using [startup-profile.md](../templates/startup-profile.md).
4. Group recurring patterns into a new thematic brief in `startups/briefs/`.
