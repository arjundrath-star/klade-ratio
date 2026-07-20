Read CLAUDE.md, METHODOLOGY.md, and DATA_SPEC.md in full. Then generate demo/data/firm_data.json exactly per DATA_SPEC.md — Meridian Ridge Capital, 8 workflows, 4 planted waste findings, 90-day window.

Before showing me anything, verify every consistency requirement in DATA_SPEC.md's final section: workflow spends sum to the total, every Tier 2 and Tier 3 value recomputes from the raw fields in the same entry, ratio_low < ratio_high everywhere, at least one workflow below 1.0x, trend arrays are 13 points with direction matching the narrative, and all pricing follows one internal fictional rate card (do not copy real provider price lists).

Write a small Python script (demo/data/validate.py) that programmatically checks all of these and run it — do not verify by eye. Commit both files only when the validator passes clean, with the validator output in your final report.
