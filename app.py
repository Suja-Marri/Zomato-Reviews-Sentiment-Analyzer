
import streamlit as st
import pandas as pd
import requests
import json

# -------------------------------
# 1. APP SETTINGS
# -------------------------------

st.set_page_config(
    page_title="Zomato AI Reviews Analyzer",
    page_icon="🍽️",
    layout="wide"
)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:3b"
BATCH_SIZE = 5

st.title("🍽️ Zomato AI Reviews Sentiment Analyzer")
st.caption("Analyze customer reviews using a local AI model.")

# -------------------------------
# 2. SIDEBAR SETTINGS
# -------------------------------

st.sidebar.header("⚙️ Settings")

temperature = st.sidebar.slider(
    "AI Creativity",
    min_value=0.0,
    max_value=1.0,
    value=0.2,
    step=0.1
)

output_language = st.sidebar.selectbox(
    "Output Language",
    ["English", "Telugu", "Hindi", "Tamil"]
)

if st.sidebar.button("Clear Results"):
    st.session_state.pop("analysis_result", None)
    st.rerun()

# -------------------------------
# 3. CHECK OLLAMA CONNECTION
# -------------------------------

def check_ollama():
    try:
        response = requests.get(
            "http://localhost:11434/api/tags",
            timeout=5
        )
        return response.status_code == 200
    except requests.RequestException:
        return False


if check_ollama():
    st.sidebar.success("Ollama Connected")
else:
    st.sidebar.error("Ollama Not Connected")
    st.info("Start Ollama before analyzing reviews.")

# -------------------------------
# 4. INPUT SECTION
# -------------------------------

st.subheader("📝 Enter Review Details")

restaurant_name = st.text_input(
    "Restaurant Name",
    placeholder="Enter restaurant name"
)

manual_review = st.text_area(
    "Enter a customer review",
    placeholder="Example: Food was delicious and service was excellent..."
)

uploaded_file = st.file_uploader(
    "Or upload a CSV file",
    type=["csv"]
)

# -------------------------------
# 5. READ AND VALIDATE CSV
# -------------------------------

def load_csv(file):
    dataframe = pd.read_csv(file)

    if "review" not in dataframe.columns:
        raise ValueError("CSV must contain a 'review' column.")

    dataframe = dataframe.dropna(subset=["review"])

    return dataframe


if uploaded_file is not None:
    try:
        preview_df = load_csv(uploaded_file)

        st.success(f"{len(preview_df)} reviews loaded successfully!")

        st.write("CSV Preview")
        st.dataframe(preview_df, use_container_width=True)

    except Exception as error:
        st.error(f"CSV Error: {error}")
        preview_df = None
else:
    preview_df = None

# -------------------------------
# 6. PREPARE REVIEWS
# -------------------------------

def prepare_reviews(dataframe):
    reviews = []

    for _, row in dataframe.iterrows():
        review = str(row["review"]).strip()

        if not review:
            continue

        name = row.get("restaurant_name", restaurant_name)
        rating = row.get("rating", None)

        if pd.isna(name) or not str(name).strip():
            name = restaurant_name

        if pd.isna(rating):
            rating = None

        reviews.append({
            "restaurant_name": str(name),
            "review": review,
            "original_rating": rating
        })

    return reviews


# -------------------------------
# 7. ANALYZE REVIEWS USING OLLAMA
# -------------------------------

def analyze_batch(reviews):

    system_prompt = """
    You are an expert restaurant review sentiment analyst.

    Analyze each customer review carefully.

    Return valid JSON only.
    Do not include markdown or extra explanations.

    Use these sentiment labels:
    Positive, Negative, Neutral.

    Follow this exact JSON structure:

    {
        "results": [
            {
                "review": "original review",
                "sentiment": "Positive",
                "reason": "short explanation"
            }
        ],
        "customer_pain_points": [
            "problem mentioned by customers"
        ],
        "business_suggestions": [
            "practical improvement suggestion"
        ],
        "summary": "short batch summary"
    }

    Include exactly one result for each input review.
    Do not invent customer experiences.
    Write the explanations and insights in the requested language.
    """

    user_prompt = f"""
    Output language: {output_language}

    Analyze these restaurant reviews:

    {json.dumps(reviews, ensure_ascii=False)}
    """

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "format": "json",
        "stream": False,
        "options": {
            "temperature": temperature
        }
    }

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=600
    )

    response.raise_for_status()

    result = response.json()

    ai_content = result["message"]["content"]

    return json.loads(ai_content)


# -------------------------------
# 8. PROCESS REVIEWS IN BATCHES
# -------------------------------

def analyze_all_reviews(reviews):

    all_results = []
    all_pain_points = []
    all_suggestions = []
    summaries = []

    total_batches = (
        len(reviews) + BATCH_SIZE - 1
    ) // BATCH_SIZE

    progress = st.progress(0)

    for start in range(0, len(reviews), BATCH_SIZE):

        batch = reviews[start:start + BATCH_SIZE]

        batch_result = analyze_batch(batch)

        batch_reviews = batch_result.get("results", [])

        if len(batch_reviews) != len(batch):
            raise ValueError(
                "AI returned an unexpected number of review results."
            )

        for item in batch_reviews:

            sentiment = item.get("sentiment", "").capitalize()

            if sentiment not in ["Positive", "Negative", "Neutral"]:
                raise ValueError("AI returned an invalid sentiment.")

            all_results.append(item)

        all_pain_points.extend(
            batch_result.get("customer_pain_points", [])
        )

        all_suggestions.extend(
            batch_result.get("business_suggestions", [])
        )

        summaries.append(batch_result.get("summary", ""))

        completed_batches = (start // BATCH_SIZE) + 1

        progress.progress(completed_batches / total_batches)

    return {
        "results": all_results,
        "customer_pain_points": list(dict.fromkeys(all_pain_points)),
        "business_suggestions": list(dict.fromkeys(all_suggestions)),
        "summary": " ".join(summaries)
    }


# -------------------------------
# 9. ANALYZE BUTTON
# -------------------------------

if st.button("🚀 Analyze Reviews", type="primary"):

    if not check_ollama():
        st.error("Please start Ollama first.")

    else:
        try:
            if uploaded_file is not None:

                if preview_df is None:
                    st.stop()

                reviews = prepare_reviews(preview_df)

            elif manual_review.strip():

                reviews = [{
                    "restaurant_name": restaurant_name,
                    "review": manual_review.strip(),
                    "original_rating": None
                }]

            else:
                reviews = []

            if not reviews:
                st.warning("Please enter a review or upload a CSV file.")

            else:
                with st.spinner("AI is analyzing customer reviews..."):

                    result = analyze_all_reviews(reviews)

                    st.session_state["analysis_result"] = {
                        "analysis": result,
                        "original_reviews": reviews
                    }

                st.success("Analysis completed successfully!")

        except requests.RequestException as error:
            st.error(f"Ollama API Error: {error}")

        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
            st.error(f"Analysis Error: {error}")

        except Exception as error:
            st.error(f"Unexpected Error: {error}")


# -------------------------------
# 10. DISPLAY RESULTS
# -------------------------------

if "analysis_result" in st.session_state:

    saved_data = st.session_state["analysis_result"]

    analysis = saved_data["analysis"]
    original_reviews = saved_data["original_reviews"]

    results = analysis["results"]

    results_df = pd.DataFrame(results)

    st.divider()
    st.header("📊 Sentiment Dashboard")

    sentiment_counts = (
        results_df["sentiment"]
        .value_counts()
        .reindex(
            ["Positive", "Negative", "Neutral"],
            fill_value=0
        )
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("😊 Positive", int(sentiment_counts["Positive"]))
    col2.metric("😞 Negative", int(sentiment_counts["Negative"]))
    col3.metric("😐 Neutral", int(sentiment_counts["Neutral"]))

    st.subheader("Sentiment Distribution")

    st.bar_chart(sentiment_counts)

    st.subheader("🔍 Individual Review Analysis")

    st.dataframe(
        results_df,
        use_container_width=True
    )

    # Show original customer ratings separately

    ratings = [
        float(item["original_rating"])
        for item in original_reviews
        if item["original_rating"] is not None
    ]

    if ratings:
        st.metric(
            "Average Original Customer Rating",
            f"{sum(ratings) / len(ratings):.2f} / 5"
        )

    st.subheader("📝 Overall Summary")
    st.write(analysis["summary"])

    st.subheader("⚠️ Customer Pain Points")

    for point in analysis["customer_pain_points"]:
        st.write(f"- {point}")

    st.subheader("💡 Business Suggestions")

    for suggestion in analysis["business_suggestions"]:
        st.write(f"- {suggestion}")

    # -------------------------------
    # 11. DOWNLOAD RESULTS
    # -------------------------------

    download_data = json.dumps(
        analysis,
        indent=4,
        ensure_ascii=False
    )

    st.download_button(
        label="⬇️ Download Analysis as JSON",
        data=download_data,
        file_name="zomato_sentiment_analysis.json",
        mime="application/json"
    )
