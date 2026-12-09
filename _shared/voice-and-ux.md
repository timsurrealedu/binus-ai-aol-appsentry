# Voice, Indonesian UX & Reporting Rules

## AppSentry UI & Security Report Copy (Bahasa Indonesia)
- **Audience:** Non-technical Indonesian Windows users and UMKM owners (no SOC-analyst jargon).
- **Risk Tiers (calibrated on Validation only):**
  - *Risiko Rendah* (`p < tau_low`): Low static anomaly score; remind user static analysis is not a 100% guarantee.
  - *Risiko Sedang* (`tau_low <= p < tau_high`): Mixed indicators (e.g., unsigned utility); advise verifying official publisher before installing.
  - *Risiko Tinggi* (`p >= tau_high`): Strong static similarity to malicious samples; advise against running without expert/sandbox verification.
- **Mandatory Disclaimer:** Clearly state on UI and exported PDF/HTML reports that predictions are static risk estimates, not absolute proof of safety or malware.

## PKM-KC Report & Docs Writing Style (`timmy-voice` Formal Academic)
- Direct opening on the point; zero AI warm-ups (*"Di era digital..."*, *"Tak dapat dipungkiri..."*).
- Zero em-dashes, en-dashes, semicolons, curly quotes, or AI clichés (*krusial, vital, holistik, komprehensif, menggarisbawahi, menyoroti*).
- Alternate crisp 9-16 word anchor sentences with longer comma-chained reasoning sentences.
- End sections on concrete facts or practical outcomes, never summary filler.
