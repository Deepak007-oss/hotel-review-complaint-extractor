import os
import re
import json
from io import BytesIO

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# =========================================================
# 1. PAGE SETUP AND API CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Hotel Review Complaint Extractor",
    page_icon="🏨",
    layout="wide"
)

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# On Streamlit Community Cloud, read the key from App Secrets.
# Locally, the key continues to come from the .env file.
if not GROQ_API_KEY:
    try:
        GROQ_API_KEY = st.secrets.get("GROQ_API_KEY")
    except Exception:
        GROQ_API_KEY = None

client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

REQUIRED_COLUMNS = [
    "review_id",
    "hotel_branch",
    "stay_month",
    "rating",
    "review_text"
]

DEPARTMENTS = [
    "Housekeeping",
    "Front Desk",
    "Food",
    "Maintenance",
    "Billing"
]

SEVERITIES = ["Low", "Medium", "High"]


# =========================================================
# 2. PRIVACY HELPER
# Remove likely guest names before sending review text to AI.
# The original review remains unchanged in the uploaded data.
# =========================================================

def redact_guest_names(text):
    """Redact common name patterns; this is a basic safeguard, not perfect PII detection."""
    text = str(text)

    patterns = [
        r"\b(my name is|i am|i'm|this is)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?",
        r"\b(Mr\.|Mrs\.|Ms\.|Dr\.)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?"
    ]

    for pattern in patterns:
        text = re.sub(pattern, "[REDACTED]", text)

    return text


# =========================================================
# 3. AI COMPLAINT EXTRACTION
# =========================================================

@st.cache_data(show_spinner=False)
def extract_complaints(review_text):
    if client is None:
        raise RuntimeError("Groq API key is missing. Add GROQ_API_KEY to your .env file or Streamlit Cloud App Secrets.")

    safe_review = redact_guest_names(review_text)

    prompt = f"""
You analyse hotel guest reviews and identify complaints.

Return ONLY valid JSON in this exact structure:
{{
  "complaints": [
    {{
      "issue": "Short complaint description",
      "department": "Housekeeping",
      "severity": "High",
      "evidence": "Exact phrase copied from the guest review"
    }}
  ]
}}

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
- If the review contains only praise or no clearly described problem, return {{"complaints": []}}.
- If there are no complaints, return {{"complaints": []}}.
- Return JSON only.

Guest review:
{safe_review}
"""

    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)
        complaints = result.get("complaints", [])

        if not isinstance(complaints, list):
            return []

        valid = []
        for item in complaints:
            if not isinstance(item, dict):
                continue

            issue = str(item.get("issue", "")).strip()
            department = str(item.get("department", "")).strip()
            severity = str(item.get("severity", "")).strip()
            evidence = str(item.get("evidence", "")).strip()

            # Verify evidence against the original review, not the redacted copy.
            if (
                issue
                and evidence
                and evidence in str(review_text)
                and department in DEPARTMENTS
                and severity in SEVERITIES
            ):
                valid.append({
                    "issue": issue,
                    "department": department,
                    "severity": severity,
                    "evidence": evidence
                })

        return valid

    except Exception as exc:
        raise RuntimeError(f"Complaint extraction failed: {exc}") from exc


def extract_all_complaints(data, progress_bar, status_text):
    records = []
    total = len(data)

    for index, (_, row) in enumerate(data.iterrows(), start=1):
        complaints = extract_complaints(str(row["review_text"]))

        for complaint in complaints:
            records.append({
                **complaint,
                "review_id": row["review_id"],
                "hotel_branch": row["hotel_branch"],
                "stay_month": row["stay_month"],
                "rating": row["rating"]
            })

        progress_bar.progress(index / total)
        status_text.write(f"Analysed {index} of {total} reviews")

    return pd.DataFrame(
        records,
        columns=[
            "issue", "department", "severity", "evidence",
            "review_id", "hotel_branch", "stay_month", "rating"
        ]
    )


# =========================================================
# 4. AI MANAGEMENT RESPONSE
# =========================================================

def generate_management_response(review_text):
    if client is None:
        raise RuntimeError("Groq API key is missing. Add GROQ_API_KEY to your .env file or Streamlit Cloud App Secrets.")

    safe_review = redact_guest_names(review_text)

    prompt = f"""
You are a professional hotel manager. Write a polite, empathetic
response to this guest review in 3 to 5 sentences.

Thank the guest. Apologise when a problem is reported. Say the hotel
will look into the concern. Do not claim an action is already complete.
Do not invent facts or promise compensation.

Guest review:
{safe_review}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()


# =========================================================
# 5. APP TITLE AND DATA UPLOAD
# =========================================================

st.title("🏨 Hotel Review Complaint Extractor")
st.write(
    "Upload hotel reviews, analyse guest feedback, identify complaints, "
    "and help hotel teams prioritise service improvements."
)

if not GROQ_API_KEY:
    st.warning("Groq API key not found. Add GROQ_API_KEY to your .env file or Streamlit Cloud App Secrets to use AI features.")

uploaded_file = st.file_uploader(
    "Upload hotel_reviews.csv",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Upload a CSV file to begin.")
    st.stop()

try:
    df = pd.read_csv(uploaded_file)
except Exception as exc:
    st.error(f"Could not read the CSV file: {exc}")
    st.stop()

# =========================================================
# 6. DATA VALIDATION
# =========================================================

missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]

if missing_columns:
    st.error(f"Missing required columns: {', '.join(missing_columns)}")
    st.stop()

if df.empty:
    st.error("The uploaded CSV file is empty.")
    st.stop()

if df[REQUIRED_COLUMNS].isnull().any().any():
    st.error("Required columns contain empty values. Please correct the CSV and upload it again.")
    st.stop()

if df["review_id"].duplicated().any():
    st.error("Duplicate review_id values found. Each review_id must be unique.")
    st.stop()

df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

if df["rating"].isnull().any() or not df["rating"].between(1, 5).all():
    st.error("Ratings must be numeric values between 1 and 5.")
    st.stop()

for column in ["review_id", "hotel_branch", "stay_month", "review_text"]:
    df[column] = df[column].astype(str).str.strip()

if (df[["review_id", "hotel_branch", "stay_month", "review_text"]] == "").any().any():
    st.error("Required text fields cannot be blank.")
    st.stop()

st.success(f"CSV validated successfully: {len(df)} reviews loaded.")

# =========================================================
# 7. REVIEW PREVIEW AND OVERALL SUMMARY
# =========================================================

with st.expander("Review Data Preview", expanded=False):
    st.dataframe(df, use_container_width=True)

st.subheader("Overall Hotel Summary")
c1, c2, c3 = st.columns(3)
c1.metric("Total Reviews", len(df))
c2.metric("Average Rating", f"{df['rating'].mean():.2f} / 5")
c3.metric("Hotel Branches", df["hotel_branch"].nunique())

# =========================================================
# 8. BRANCH AND MONTH PERFORMANCE
# =========================================================

st.subheader("Branch Performance")
branch_ratings = (
    df.groupby("hotel_branch", as_index=False)["rating"]
    .mean()
    .rename(columns={"rating": "Average Rating"})
)
branch_ratings["Average Rating"] = branch_ratings["Average Rating"].round(2)
st.dataframe(branch_ratings, use_container_width=True)
st.bar_chart(branch_ratings.set_index("hotel_branch"))

st.subheader("Monthly Performance")
monthly_ratings = (
    df.groupby("stay_month", as_index=False)["rating"]
    .mean()
    .rename(columns={"rating": "Average Rating"})
)
monthly_ratings["Average Rating"] = monthly_ratings["Average Rating"].round(2)
st.dataframe(monthly_ratings, use_container_width=True)

# =========================================================
# 9. REVIEW FILTERS
# =========================================================

st.subheader("Filter Reviews")
f1, f2 = st.columns(2)

with f1:
    branch_options = ["All Branches"] + sorted(df["hotel_branch"].unique().tolist())
    selected_branch = st.selectbox("Hotel branch", branch_options)

with f2:
    rating_options = ["All Ratings", 1, 2, 3, 4, 5]
    selected_rating = st.selectbox("Rating", rating_options)

filtered_reviews = df.copy()

if selected_branch != "All Branches":
    filtered_reviews = filtered_reviews[filtered_reviews["hotel_branch"] == selected_branch]

if selected_rating != "All Ratings":
    filtered_reviews = filtered_reviews[filtered_reviews["rating"] == selected_rating]

st.dataframe(filtered_reviews, use_container_width=True)
st.caption(f"Reviews displayed: {len(filtered_reviews)}")

# =========================================================
# 10. SINGLE REVIEW AI COMPLAINT EXTRACTION
# =========================================================

st.subheader("AI Complaint Extraction – Single Review")
selected_review_id = st.selectbox(
    "Select a review for complaint extraction",
    df["review_id"].tolist(),
    key="single_review_selector"
)
single_review = df[df["review_id"] == selected_review_id].iloc[0]
st.write(single_review["review_text"])

if st.button("Extract Complaints for Selected Review"):
    if client is None:
        st.error("Configure the Groq API key first.")
    else:
        with st.spinner("AI is analysing the selected review..."):
            try:
                single_results = extract_complaints(str(single_review["review_text"]))
                if single_results:
                    st.success(f"Found {len(single_results)} complaint(s).")
                    st.dataframe(pd.DataFrame(single_results), use_container_width=True)
                else:
                    st.info("No complaints were identified in this review.")
            except Exception as exc:
                st.error(str(exc))

# =========================================================
# 11. ANALYSE ALL REVIEWS AND DASHBOARDS
# =========================================================

st.divider()
st.subheader("Analyse All Hotel Reviews")

if st.button("Analyse All Reviews Using AI", type="primary"):
    if client is None:
        st.error("Configure the Groq API key first.")
    else:
        progress = st.progress(0)
        status = st.empty()
        try:
            results_df = extract_all_complaints(df, progress, status)
            st.session_state["all_complaints_df"] = results_df
            st.session_state["analysis_source_ids"] = df["review_id"].tolist()
            status.success("All reviews analysed successfully!")
        except Exception as exc:
            status.empty()
            st.error(str(exc))

results_df = st.session_state.get("all_complaints_df")
source_ids = st.session_state.get("analysis_source_ids")

if results_df is not None and source_ids == df["review_id"].tolist():
    st.success("Complaint analysis results are ready.")

    if results_df.empty:
        st.info("No complaints were identified in the uploaded reviews.")
    else:
        st.metric("Total Complaints Identified", len(results_df))

        st.subheader("All Extracted Complaints")
        st.dataframe(results_df, use_container_width=True)

        # Department summary
        st.subheader("Department-wise Complaint Summary")
        department_counts = (
            results_df["department"].value_counts()
            .reindex(DEPARTMENTS, fill_value=0)
            .rename_axis("Department")
            .reset_index(name="Complaint Count")
        )
        st.dataframe(department_counts, use_container_width=True)
        st.bar_chart(department_counts.set_index("Department"))

        # Severity summary
        st.subheader("Complaint Severity Analysis")
        severity_counts = (
            results_df["severity"].value_counts()
            .reindex(["High", "Medium", "Low"], fill_value=0)
            .rename_axis("Severity")
            .reset_index(name="Complaint Count")
        )
        st.dataframe(severity_counts, use_container_width=True)
        st.bar_chart(severity_counts.set_index("Severity"))

        # Department details
        st.subheader("Department-wise Complaint Details")
        selected_department = st.selectbox(
            "Choose a department",
            DEPARTMENTS,
            key="department_details_selector"
        )
        department_details = results_df[
            results_df["department"] == selected_department
        ]
        st.caption(f"Complaints in {selected_department}: {len(department_details)}")
        st.dataframe(
            department_details[
                ["issue", "severity", "evidence", "hotel_branch", "review_id"]
            ],
            use_container_width=True
        )

        # CSV export
        st.subheader("Download Complaint Report")
        csv_bytes = results_df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="Download All Complaints as CSV",
            data=csv_bytes,
            file_name="hotel_complaint_report.csv",
            mime="text/csv"
        )

else:
    if results_df is not None:
        st.warning("The uploaded review data has changed. Please run AI analysis again to refresh the complaint results.")

# =========================================================
# 12. MANAGEMENT RESPONSE GENERATOR
# =========================================================

st.divider()
st.subheader("AI Management Response Generator")

response_review_id = st.selectbox(
    "Select a review for a management response",
    df["review_id"].tolist(),
    key="management_response_selector"
)
response_review = df[df["review_id"] == response_review_id].iloc[0]
st.write("**Selected guest review:**")
st.write(response_review["review_text"])

if st.button("Generate Management Response"):
    if client is None:
        st.error("Configure the Groq API key first.")
    else:
        with st.spinner("Preparing a professional response..."):
            try:
                management_response = generate_management_response(
                    str(response_review["review_text"])
                )
                st.success("Management response generated.")
                st.write(management_response)
            except Exception as exc:
                st.error(f"Unable to generate response: {exc}")

# =========================================================
# 13. FOOTER
# =========================================================

st.divider()
st.caption(
    "AI-generated results should be reviewed by hotel staff before operational decisions. "
    "Name redaction uses basic pattern matching and may not detect every personal detail."
)
