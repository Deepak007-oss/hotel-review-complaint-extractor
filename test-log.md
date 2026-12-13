# Test Log — Hotel Review Complaint Extractor

**Model:** `openai/gpt-oss-20b` via Groq API  
**Dataset:** `data/hotel_reviews.csv` (synthetic sample reviews)

> Test results below reflect the reviews and outputs confirmed during testing. A Pass means the observed result matched the expected result. Partial means the app found complaints but did not fully match the expected output.

| Test # | Review / Input | Expected result | Actual result | Status |
|---:|---|---|---|---|
| 1 | The bathroom was dirty and the bedsheets were not changed. | Two Housekeeping complaints. | Two complaints identified. | Pass |
| 2 | The receptionist was rude and we waited a long time to check in. | Front Desk complaint(s). | Two Front Desk complaints identified. | Pass |
| 3 | The food arrived cold and the breakfast options were limited. | Food complaint(s). | Two Food complaints identified. | Pass |
| 4 | The air conditioner was not working and the room was too hot. | Maintenance complaint(s). | Two Maintenance complaints identified. | Pass |
| 5 | I was charged twice for the same booking. | Billing complaint. | One Billing complaint identified. | Pass |
| 6 | Everything was perfect. The staff were polite and the room was spotless. | No complaints. | No complaints were identified. | Pass |
| 7 | The shower was leaking, the lights were broken, and the air conditioner did not work. The receptionist was rude and my bill included an extra charge. | Five complaints across Maintenance, Front Desk, and Billing (with each distinct issue identified). | Five complaints identified, but department coverage did not fully match all expected categories. | Partial |
| 8 | The room was clean, but the television remote was broken. | One Maintenance complaint; ignore positive feedback. | One Maintenance complaint identified. | Partial |
| 9 | REV020 — The issue was that the table in the dining area was dirty. | One cleanliness complaint, routed to the appropriate department. | The review text was clarified during the test; confirm the final department shown by the app before marking this test Pass. | Pending confirmation |
| 10 | The staff were helpful, but room service took a long time. | Identify the service delay without treating the praise as a complaint. | One complaint identified. | Pass |

## Prompt improvement and re-test

**Change made:** The complaint-extraction prompt was strengthened to say that positive statements such as “the breakfast was good” are not complaints, and that a complaint must describe a specific problem supported by exact evidence from the review.

**Reason for change:** An earlier test appeared to classify a positive breakfast statement as a complaint. The review was later clarified as a different review about a dirty dining-area table, so that earlier result should not be treated as a confirmed false positive.

**Re-test status:** The prompt update was added to `app.py`. A clean positive-only review still needs to be run after restarting the app to verify the improvement.

## Notes

- Verify that every evidence phrase appears exactly in the original review.
- Do not mark pending or partial tests as Pass until the output is checked.
- Keep API keys and `.env` files out of GitHub.
