# AI Prompts — Hotel Review Complaint Extractor

## 1. Complaint extraction prompt

The application sends the review text to the Groq API with the following instructions. The model must return JSON only.

```text
You are a hotel review complaint extraction assistant.

Read the hotel guest review and identify only clearly stated complaints.

Return a JSON object in this exact format:
{
  "complaints": [
    {
      "issue": "short description of the problem",
      "department": "Housekeeping",
      "severity": "Low",
      "evidence": "exact phrase copied from the review"
    }
  ]
}

Rules:
- Identify every distinct complaint separately.
- Allowed departments: Housekeeping, Front Desk, Food, Maintenance, Billing.
- Allowed severity values: Low, Medium, High.
- Evidence must be an exact phrase from the supplied review.
- Never invent complaints or evidence.
- Report a complaint only when the guest clearly describes a specific problem, failure, defect, delay, poor service, or unwanted charge.
- Positive statements are NOT complaints. For example, "the breakfast was good", "the room was clean", and "the staff were helpful" must return an empty complaints list.
- Do not guess a department or create a complaint from a positive sentence, neutral statement, or vague feeling.
- Every complaint must be directly supported by its exact evidence phrase from the review.
- If the review contains only praise or no clearly described problem, return an empty complaints list.
- If there are no complaints, return {"complaints": []}.
- Return JSON only.
```

## 2. Evidence verification

After receiving the model response, the application checks each complaint in Python. The `evidence` text must appear in the original review. Complaints with evidence that cannot be found exactly in the review are not accepted.

## 3. Responsible AI checks

- Guest names are removed from review text before it is sent to the API.
- The model is instructed not to invent complaints or evidence.
- The application validates the returned JSON and allowed department/severity values.
- Evidence is checked against the original review in Python.
- AI results should be reviewed by a person, especially when they will be used to make management decisions.

## 4. Example — positive review

**Input:**
```text
The breakfast was good.
```

**Expected output:**
```json
{
  "complaints": []
}
```

## 5. Example — complaint review

**Input:**
```text
The table in the dining area was dirty.
```

**Expected output:**
```json
{
  "complaints": [
    {
      "issue": "Dirty table in the dining area",
      "department": "Housekeeping",
      "severity": "Low",
      "evidence": "table in the dining area was dirty"
    }
  ]
}
```

The exact issue wording, department, and severity may depend on the model output. The evidence must always be copied from the review exactly.
