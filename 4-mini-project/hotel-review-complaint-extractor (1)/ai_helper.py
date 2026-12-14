
import os
import json
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# Load API key
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


def extract_complaints(review_text):

    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    try:
        client = Groq(api_key=GROQ_API_KEY)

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
        raise Exception(f"Complaint extraction failed: {str(e)}")

def understand_review_query(question):

    if not GROQ_API_KEY:
        raise ValueError("Groq API key is missing.")

    client = Groq(api_key=GROQ_API_KEY)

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
                "content": question
            }
        ],
        response_format={"type": "json_object"},
        temperature=0
    )

    import json

    filters = json.loads(
        response.choices[0].message.content
    )

    return filters
