
import os
import json
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

# Load local .env file (VS Code)
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)


# Get API key from local environment or Streamlit Cloud Secrets
def get_groq_api_key():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            api_key = None

    if not api_key:
        raise ValueError(
            "Groq API key is missing. Configure GROQ_API_KEY "
            "in Streamlit Cloud Secrets or your local .env file."
        )

    return api_key


def extract_complaints(review_text):

    try:
        client = Groq(api_key=get_groq_api_key())

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are a hotel complaint extraction AI.

                    Analyze the customer review and identify
                    all genuine complaints.

                    Return ONLY valid JSON in this format:

                    {
                      "complaints": [
                        {
                          "issue": "Dirty room",
                          "department": "Housekeeping",
                          "severity": "High",
                          "evidence": "The room was not cleaned."
                        }
                      ]
                    }

                    Severity must be High, Medium or Low.

                    If there are no complaints, return:
                    {"complaints": []}
                    """
                },
                {
                    "role": "user",
                    "content": str(review_text)
                }
            ],
            response_format={"type": "json_object"},
            temperature=0.2
        )

        result = response.choices[0].message.content
        data = json.loads(result)

        complaints = data.get("complaints", [])

        if not isinstance(complaints, list):
            raise ValueError("Invalid complaints format.")

        required_fields = [
            "issue",
            "department",
            "severity",
            "evidence"
        ]

        for complaint in complaints:
            if not isinstance(complaint, dict):
                raise ValueError("Invalid complaint entry.")

            for field in required_fields:
                if field not in complaint:
                    raise ValueError(f"Missing field: {field}")

        return complaints

    except Exception as e:
        raise Exception(
            f"Complaint extraction failed: {str(e)}"
        )


def understand_review_query(question):

    try:
        client = Groq(api_key=get_groq_api_key())

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "system",
                    "content": """
                    You convert hotel review questions into filters.

                    Available dataset columns:
                    review_id, hotel_branch, stay_month,
                    rating, review_text.

                    Return ONLY valid JSON using this format:

                    {
                        "rating": 3,
                        "month": "January",
                        "branch": null,
                        "keyword": null,
                        "min_rating": null,
                        "max_rating": null
                    }

                    Rules:
                    - rating means exact rating from 1 to 5.
                    - month means a month mentioned by the user.
                    - branch means a hotel branch mentioned.
                    - keyword means a topic or phrase to search in review_text.
                    - min_rating and max_rating are optional.
                    - Use null for filters not requested.
                    - Never invent a branch or month.
                    - If the user asks for all reviews, use null filters.
                    - Do not answer the question. Only return filters.
                    """
                },
                {
                    "role": "user",
                    "content": str(question)
                }
            ],
            response_format={"type": "json_object"},
            temperature=0
        )

        filters = json.loads(
            response.choices[0].message.content
        )

        return filters

    except Exception as e:
        raise Exception(
            f"Review query processing failed: {str(e)}"
        )
