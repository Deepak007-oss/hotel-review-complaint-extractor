# Hotel Review Complaint Extractor

A Streamlit application that uses the Groq API and an AI language model to identify complaints in hotel guest reviews, group them by department, and help hotel teams review recurring issues.

## Project overview

Hotels receive guest feedback about room cleanliness, staff service, food, maintenance, and billing. Reading every review manually can take time. This project helps extract clearly stated complaints and organize them for review.

## Features

- Upload a hotel review CSV file.
- Validate the required columns and preview the data.
- View summary information and rating statistics.
- Filter reviews by hotel branch and rating.
- Analyze one review with AI and extract individual complaints.
- Analyze multiple reviews and summarize complaints by department and severity.
- Filter extracted complaints by department.
- Generate a draft management response.
- Download analysis results as a CSV file.

## Technology used

- Python
- Streamlit
- Pandas
- Groq API
- `openai/gpt-oss-20b` model
- `python-dotenv`

## Dataset

The sample dataset is stored at `data/hotel_reviews.csv`.

It contains at least 100 sample review records and these required columns:

| Column | Description |
|
