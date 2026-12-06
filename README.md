# 🍽️ Zomato AI Reviews Sentiment Analyzer

An AI-powered application that analyzes restaurant customer reviews and identifies whether the feedback is Positive, Negative, or Neutral using a locally running Large Language Model.

## 🚀 Features

- Analyze individual customer reviews
- Upload CSV files containing multiple reviews
- AI-powered sentiment classification
- Process reviews in small batches
- Sentiment distribution dashboard
- Identify customer pain points
- Generate business improvement suggestions
- Download analysis results as JSON
- Supports multiple output languages

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Ollama
- Qwen 2.5 3B
- REST API
- JSON

## 📂 Project Structure

```text
Zomato_Reviews_Analyzer/
│
├── app.py
├── requirements.txt
├── zomato_sample_reviews_40.csv
├── .gitignore
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Suja-Marri/Zomato-Reviews-Sentiment-Analyzer.git
```

### 2. Open the project folder

```bash
cd Zomato-Reviews-Sentiment-Analyzer
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment (Windows)

```powershell
.\venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Install and start Ollama

Install Ollama, then run:

```bash
ollama pull qwen2.5:3b
```

### 7. Run the application

```bash
streamlit run app.py
```

## 📊 Sample Dataset

This project includes a sample CSV dataset with 40 test reviews.

**Note:** The included reviews are sample data created for testing and demonstration, not actual Zomato customer reviews.

## 🎯 Project Objective

To demonstrate how local Large Language Models can analyze customer feedback, identify sentiment patterns, and generate useful business insights.

## 👩‍💻 Author

Suja Marri

GitHub: [https://github.com/Suja-Marri](https://github.com/Suja-Marri)

LinkedIn: [https://www.linkedin.com/in/suja-marri-683131389/](https://www.linkedin.com/in/suja-marri-683131389/)
