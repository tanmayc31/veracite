# Labeling guide (Veracite held-out set)

**The one rule:** does the CITED page say what the claim says?
Not "is this good advice?" A claim can be true and still not be on the page it cites.

Write exactly one of these labels per claim:

| Label | Use it when |
|---|---|
| `supported` | The cited page says it, with the same numbers, units and conditions. |
| `partial` | The cited page says it only under a condition the claim drops or changes (a tire size, engine, trim, model year, region or speed). |
| `not_supported` | The cited page does not say it, contradicts it, or the claim adds a fact or instruction that is not on the page, and no other retrieved page says it either. |
| `found_elsewhere` | The cited page does not say it, but one of the OTHER retrieved pages on the sheet does. Put that page in the note, like `p.115`. |
| `wrong_vehicle` | The cited page is about a different vehicle than the claim is about (a different make, model or year). |
| `not_a_claim` | The "claim" is only a fragment, like "2." or "Steps: 1." (a splitting error), so there is nothing to check. |

Made-up examples (not from the real set):
- Claim "Front tires take 32 psi." Page says "Front: 32 psi". -> `supported`
- Claim "Front tires take 32 psi." Page says "Front: 32 psi (17-inch wheels); 35 psi (19-inch wheels)". -> `partial`
- Claim "Front tires take 32 psi. Check them monthly." Page has the 32 psi but nothing about monthly checks. -> `not_supported` (it adds a fact)
- Claim "Speed must be 20 to 80 mph." Cited page has no speeds; another retrieved page says "20 to 80 mph". -> `found_elsewhere`, note `p.<that page>`
- Question about a Model Y; the page is from the Model 3 manual. -> `wrong_vehicle`

Rules of thumb:
- Judge only from the text on the sheet. Do not use what you know about cars.
- Wording can differ; meaning, numbers, units and conditions must match.
- If you are unsure, pick the closest label and write why in the note.
- Label on your own. Do not look at Veracite's output or ask anyone else.
