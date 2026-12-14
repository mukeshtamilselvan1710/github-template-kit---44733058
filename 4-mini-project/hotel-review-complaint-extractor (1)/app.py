
import streamlit as st
import pandas as pd
from pathlib import Path

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="Hotel Review Complaint Extractor",
    page_icon="🏨",
    layout="wide"
)

st.title("🏨 Hotel Review Complaint Extractor")
st.write("Upload hotel reviews and analyse customer feedback.")

# -----------------------------
# REQUIRED COLUMNS
# -----------------------------
REQUIRED_COLUMNS = [
    "review_id",
    "hotel_branch",
    "stay_month",
    "rating",
    "review_text"
]

# -----------------------------
# CSV UPLOAD
# -----------------------------
st.sidebar.header("Upload Dataset")

uploaded_file = st.sidebar.file_uploader(
    "Choose hotel reviews CSV",
    type=["csv"]
)

# Load uploaded file or sample dataset
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)

else:
    sample_path = Path("data/hotel_reviews.csv")

    if sample_path.exists():
        df = pd.read_csv(sample_path)
        st.info("Using the sample hotel dataset.")
    else:
        st.warning("Please upload a hotel reviews CSV file.")
        st.stop()

# -----------------------------
# DATA VALIDATION
# -----------------------------
missing_columns = [
    col for col in REQUIRED_COLUMNS
    if col not in df.columns
]

if missing_columns:
    st.error(f"Missing columns: {missing_columns}")
    st.stop()

if df.empty:
    st.error("The uploaded CSV file is empty.")
    st.stop()

if df[REQUIRED_COLUMNS].isnull().any().any():
    st.error("Some required fields contain empty values.")
    st.stop()

df["rating"] = pd.to_numeric(df["rating"], errors="coerce")

if df["rating"].isnull().any() or not df["rating"].between(1, 5).all():
    st.error("Ratings must be numbers between 1 and 5.")
    st.stop()

if not df["review_text"].astype(str).str.strip().ne("").all():
    st.error("Some reviews contain empty text.")
    st.stop()

# -----------------------------
# DATA PREVIEW
# -----------------------------
st.subheader("📋 Hotel Reviews Dataset")

st.dataframe(df, use_container_width=True)

# -----------------------------
# SUMMARY METRICS
# -----------------------------
st.subheader("📊 Overall Statistics")

col1, col2, col3 = st.columns(3)

col1.metric("Total Reviews", len(df))

col2.metric(
    "Average Rating",
    round(df["rating"].mean(), 2)
)

col3.metric(
    "Hotel Branches",
    df["hotel_branch"].nunique()
)

# -----------------------------
# BRANCH-WISE AVERAGE RATING
# -----------------------------
st.subheader("🏨 Average Rating Per Branch")

branch_rating = (
    df.groupby("hotel_branch")["rating"]
    .mean()
    .round(2)
    .reset_index()
)

st.dataframe(branch_rating, use_container_width=True)

st.bar_chart(
    branch_rating.set_index("hotel_branch")
)

# -----------------------------
# MONTH-WISE AVERAGE RATING
# -----------------------------
st.subheader("📅 Average Rating Per Month")

month_rating = (
    df.groupby("stay_month")["rating"]
    .mean()
    .round(2)
    .reset_index()
)

st.dataframe(month_rating, use_container_width=True)

# -----------------------------
# BRANCH AND MONTH COMPARISON
# -----------------------------
st.subheader("Branch and Month Rating Comparison")

comparison = (
    df.groupby(["hotel_branch", "stay_month"])["rating"]
    .mean()
    .round(2)
    .reset_index()
)

st.dataframe(comparison, use_container_width=True)

# -----------------------------
# CSV EXPORT
# -----------------------------
st.subheader("📥 Download Dataset")

csv_data = df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Hotel Reviews CSV",
    data=csv_data,
    file_name="hotel_reviews.csv",
    mime="text/csv"
)

# ==========================================
# AI COMPLAINT EXTRACTION
# ==========================================

from ai_helper import extract_complaints, understand_review_query

st.divider()

st.header("🤖 AI Complaint Extraction")

st.write(
    "Select a customer review and let AI identify "
    "the complaints and responsible departments."
)

# Select a review
selected_review_id = st.selectbox(
    "Choose Review ID",
    df["review_id"].astype(str).tolist()
)

selected_review = df[
    df["review_id"].astype(str) == selected_review_id
].iloc[0]

st.info(selected_review["review_text"])

# Analyze selected review
if st.button("Extract Complaints Using AI"):

    with st.spinner("AI is analysing the review..."):

        try:
            complaints = extract_complaints(
                selected_review["review_text"]
            )

            if complaints:
                st.success(
                    f"{len(complaints)} complaints extracted!"
                )

                for number, complaint in enumerate(
                    complaints, start=1
                ):
                    with st.expander(
                        f"Complaint {number}: {complaint['issue']}",
                        expanded=True
                    ):
                        st.write(
                            "**Department:**",
                            complaint["department"]
                        )

                        st.write(
                            "**Severity:**",
                            complaint["severity"]
                        )

                        st.write(
                            "**Supporting Evidence:**",
                            complaint["evidence"]
                        )

            else:
                st.success(
                    "No valid complaints found in this review."
                )

        except Exception as e:
            st.error(f"Complaint extraction failed: {e}")


# ==========================================
# AI NATURAL LANGUAGE DATA QUERY
# ==========================================

st.divider()

st.header("🔎 Ask Your Hotel Review Data")

st.write(
    "Ask questions in normal English and explore "
    "your hotel review dataset."
)

question = st.text_input(
    "Enter your question",
    placeholder="Example: Show all 3-star reviews in January"
)

if st.button("Search My Data"):

    if not question.strip():
        st.warning("Please enter a question.")

    else:
        try:
            with st.spinner("AI is understanding your question..."):

                filters = understand_review_query(question)

                results = df.copy()

                # Exact rating filter
                rating = filters.get("rating")
                if rating is not None:
                    results = results[
                        results["rating"] == float(rating)
                    ]

                # Minimum rating
                min_rating = filters.get("min_rating")
                if min_rating is not None:
                    results = results[
                        results["rating"] >= float(min_rating)
                    ]

                # Maximum rating
                max_rating = filters.get("max_rating")
                if max_rating is not None:
                    results = results[
                        results["rating"] <= float(max_rating)
                    ]

                # Month filter
                month = filters.get("month")
                if month:
                    results = results[
                        results["stay_month"].astype(str)
                        .str.contains(str(month), case=False, na=False)
                    ]

                # Branch filter
                branch = filters.get("branch")
                if branch:
                    results = results[
                        results["hotel_branch"].astype(str)
                        .str.contains(str(branch), case=False, na=False)
                    ]

                # Keyword filter
                keyword = filters.get("keyword")
                if keyword:
                    results = results[
                        results["review_text"].astype(str)
                        .str.contains(str(keyword), case=False, na=False)
                    ]

            st.subheader("📊 Search Results")

            st.success(
                f"{len(results)} matching reviews found!"
            )

            st.metric("Matching Reviews", len(results))

            st.dataframe(
                results,
                use_container_width=True
            )

            if not results.empty:

                st.subheader("⭐ Rating Summary")

                col1, col2 = st.columns(2)

                col1.metric(
                    "Average Rating",
                    round(results["rating"].mean(), 2)
                )

                col2.metric(
                    "Hotel Branches",
                    results["hotel_branch"].nunique()
                )

                # Download filtered reviews
                filtered_csv = results.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "📥 Download Filtered Reviews",
                    data=filtered_csv,
                    file_name="filtered_hotel_reviews.csv",
                    mime="text/csv"
                )

            else:
                st.info(
                    "No reviews match your search. "
                    "Try changing your question."
                )

        except Exception as e:
            st.error(f"Search failed: {e}")
