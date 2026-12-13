# Hotel Review Complaint Extractor

An AI-powered web application that identifies complaints in hotel guest reviews, categorizes them by department, and helps hotel management understand guest feedback.

## Live Application

**Try the application here:**

[Hotel Review Complaint Extractor](https://hotel-review-complaint-extractor-quyradg5jfxa9nrjmexgf2.streamlit.app/)

## Project Overview

Hotels receive many guest reviews about room cleanliness, food quality, staff service, maintenance, and billing.

Manually reading and categorizing every review can be time-consuming.

This project uses Artificial Intelligence to extract complaints from hotel reviews, identify the responsible department, classify complaint severity, and organize the results for management.

## Features

- Upload hotel review datasets in CSV format.
- Validate required dataset columns.
- Preview uploaded review data.
- View rating statistics and summary information.
- Filter reviews by hotel branch and rating.
- Extract complaints from individual reviews using AI.
- Analyze multiple reviews.
- Categorize complaints by department.
- Classify complaint severity.
- Display complaint summaries and charts.
- Filter extracted complaints by department.
- Generate draft management responses.
- Download analysis results as CSV files.
- Validate extracted evidence against the original review.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| Pandas | Data processing and analysis |
| Groq API | AI model access |
| openai/gpt-oss-20b | Language model |
| python-dotenv | Environment variable management |

## Dataset

The project uses a sample hotel review dataset stored at:

`data/hotel_reviews.csv`

The dataset contains 100 sample hotel reviews with the following columns:

| Column | Description |
|---|---|
| review_id | Unique review identifier |
| hotel_branch | Hotel branch name |
| stay_month | Month of the guest stay |
| rating | Guest rating |
| review_text | Written guest review |

## Complaint Extraction

The AI model extracts complaints and organizes them into structured fields:

- **Issue:** Description of the complaint.
- **Department:** Responsible hotel department.
- **Severity:** Complaint severity.
- **Evidence:** Exact phrase from the original review supporting the complaint.

The application uses Python validation to check whether the extracted evidence exists in the original review.

### Supported Departments

1. Housekeeping
2. Front Desk
3. Food
4. Maintenance
5. Billing

## Project Structure

```text
hotel-review-complaint-extractor/
│
├── app.py
├── generate_data.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── test-log.md
│
├── data/
│   └── hotel_reviews.csv
│
└── prompts/
    └── prompts.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd hotel-review-complaint-extractor
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API Key

Create a `.env` file in the project root directory.

Add:

```env
GROQ_API_KEY=your_groq_api_key
```

Get your API key from:

https://console.groq.com/keys

Never upload your actual API key to GitHub.

### 5. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## Deployment

The application is deployed using Streamlit Community Cloud.

To deploy your own copy:

1. Upload the project to GitHub.
2. Open https://share.streamlit.io/
3. Connect your GitHub account.
4. Select the project repository.
5. Set the main file path to `app.py`.
6. Click Deploy.
7. Open App Settings → Secrets.
8. Add your Groq API key:

```toml
GROQ_API_KEY = "your_actual_groq_api_key"
```

9. Save the secret.

## Testing

The project includes a test log in `test-log.md`.

Testing covers:

- Normal complaint extraction.
- Positive-only reviews.
- Multiple complaints in one review.
- Department classification.
- Severity classification.
- Evidence validation.
- API error handling.
- Invalid or empty AI responses.

Individual test results and their status are documented in the test log. Partial or pending tests should not be considered passed.

## Error Handling and Responsible AI

- Handles API errors and invalid responses.
- Checks extracted evidence against the original review.
- Avoids treating positive feedback as a complaint.
- Removes guest names before sending review text to the AI model.
- Provides AI-generated results for human review rather than treating them as final management decisions.

## Future Improvements

- Support additional hotel branches.
- Improve complaint classification accuracy.
- Add more advanced reporting and analytics.
- Support larger review datasets.
- Improve management dashboards.

## Author

Developed as an AI-based hotel review complaint extraction project using Python, Streamlit, Pandas, and the Groq API.

---

**Live Application:** https://hotel-review-complaint-extractor-quyradg5jfxa9nrjmexgf2.streamlit.app/
