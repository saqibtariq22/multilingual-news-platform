# Multilingual News Analysis Platform

A full-stack NLP-powered web application that analyzes news articles across **10+ languages** using state-of-the-art transformer models. Built with Flask and HuggingFace Transformers, it provides deep insights into any text — from sentiment and emotion detection to credibility scoring and named entity recognition.

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.3-000000?logo=flask&logoColor=white)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Transformers-FFD21E?logo=huggingface&logoColor=black)
![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-EE4C2C?logo=pytorch&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## What It Does

Drop in a news article — paste text, provide a URL, upload a file, or pick from an RSS feed — and the platform runs a full NLP pipeline on it:

| Feature | Model / Approach | What You Get |
|---|---|---|
| **Language Detection** | `langdetect` | Identifies 20+ languages with confidence scores |
| **Summarization** | `facebook/bart-large-cnn` + `mT5_multilingual_XLSum` | Abstractive summary with compression ratio |
| **Sentiment Analysis** | `cardiffnlp/twitter-xlm-roberta-base-sentiment` | Positive / Negative / Neutral with chunked long-text support |
| **Emotion Detection** | `j-hartmann/emotion-english-distilroberta-base` | 7 emotions (joy, sadness, anger, fear, surprise, disgust, neutral) |
| **Named Entity Recognition** | `dslim/bert-base-NER` | Persons, Organizations, Locations, Misc — deduplicated & scored |
| **Topic Classification** | `facebook/bart-large-mnli` (zero-shot) | 12 topic categories with multi-label classification |
| **Keyword Extraction** | `KeyBERT` | Top keyphrases (1-3 grams) ranked by relevance |
| **Credibility Scoring** | Heuristic engine | Clickbait, sensationalism, bias, writing quality, structure checks |
| **Semantic Similarity** | `all-MiniLM-L6-v2` (sentence-transformers) | Cosine similarity with embedding caching |
| **Text Statistics** | Custom | Word count, reading time, sentence/paragraph counts, word frequency |

---

## Tech Stack

**Backend**
- Python 3.9+ / Flask 2.3
- HuggingFace Transformers (BART, RoBERTa, mT5, BERT-NER, DistilRoBERTa)
- PyTorch (CPU & CUDA support)
- KeyBERT + sentence-transformers for keyword & similarity features
- feedparser for RSS, BeautifulSoup4 for web scraping, pypdf for PDF extraction

**Frontend**
- Jinja2 templates with Bootstrap 5
- Custom CSS design system (dark glassmorphism theme with Poppins/Inter typography)
- Chart.js for interactive visualizations (topic doughnut, emotion radar, credibility bar charts)
- Vanilla JS handling input toggling, form validation, clipboard, and file downloads

---

## Project Structure

```
multilingual-news-platform/
├── app.py                  # Flask application — routes, analysis orchestration
├── config.py               # App configuration (upload limits, model cache, API rate limiting)
├── requirements.txt        # Python dependencies
├── templates/
│   ├── base.html           # Base layout with navbar + Bootstrap/FA CDN links
│   ├── index.html          # Landing page — input form with 4 input methods
│   └── results.html        # Analysis results — tabbed interface with all NLP outputs
├── static/
│   ├── css/
│   │   └── style.css       # Full design system — glassmorphism, animations, responsive
│   └── js/
│       ├── main.js         # Input switching, form validation, clipboard, RSS handling
│       └── visualizations.js  # Chart.js: topic, emotion, credibility charts
├── utils/
│   ├── __init__.py
│   ├── language_detector.py   # langdetect wrapper with text cleaning
│   ├── summarizer.py          # BART-CNN + mT5 multilingual summarization
│   ├── sentiment_analyzer.py  # XLM-RoBERTa sentiment with chunked analysis for long texts
│   ├── emotion_analyzer.py    # DistilRoBERTa emotion classification (7 emotions)
│   ├── ner_extractor.py       # BERT-NER with entity deduplication and categorization
│   ├── topic_classifier.py    # BART-MNLI zero-shot classification (12 topics)
│   ├── keyword_extractor.py   # KeyBERT keyphrase extraction
│   ├── credibility_scorer.py  # Rule-based credibility assessment (5 sub-scores)
│   ├── similarity_engine.py   # sentence-transformers cosine similarity with caching
│   ├── rss_processor.py       # RSS feed parsing with HTML cleanup
│   └── text_extractor.py      # URL scraping + PDF text extraction
└── uploads/                # Temp directory for file uploads (auto-cleaned)
```

---

## Getting Started

### Prerequisites

- Python 3.9 or higher
- pip
- ~4 GB disk space for transformer model downloads (cached after first run)
- GPU optional but recommended for faster inference

### Installation

```bash
# Clone the repo
git clone https://github.com/saqibtariq22/multilingual-news-platform.git
cd multilingual-news-platform

# Create a virtual environment
python -m venv venv

# Activate it
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running Locally

```bash
python app.py
```

The app starts on `http://localhost:5000`. On first launch, transformer models will be downloaded automatically from HuggingFace Hub — this only happens once.

### Environment Variables (Optional)

| Variable | Default | Description |
|---|---|---|
| `FLASK_ENV` | `development` | Set to `production` for production logging |
| `PORT` | `5000` | Server port |
| `SECRET_KEY` | fallback key | Flask secret key |
| `TRANSFORMERS_CACHE` | `./model_cache` | Where HF models are cached |

---

## Input Methods

The platform accepts content through four different input methods:

1. **Direct Text** — Paste any article or text block directly into the textarea
2. **URL** — Provide a news article URL; the app scrapes and cleans the content automatically
3. **File Upload** — Upload `.txt` or `.pdf` files (up to 16 MB)
4. **RSS Feed** — Enter any RSS feed URL or pick from popular feeds (BBC, CNN, TechCrunch, etc.) to browse and select articles

---

## API Usage

The platform exposes a JSON API for programmatic access:

```bash
curl -X POST http://localhost:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "Your news article text goes here..."}'
```

Returns a JSON object with all analysis results (language, summary, sentiment, emotions, entities, topics, keywords, credibility, statistics).

---

## NLP Models Used

| Model | Source | Task |
|---|---|---|
| `facebook/bart-large-cnn` | HuggingFace | Text summarization (English) |
| `csebuetnlp/mT5_multilingual_XLSum` | HuggingFace | Multilingual summarization |
| `cardiffnlp/twitter-xlm-roberta-base-sentiment` | HuggingFace | Multilingual sentiment |
| `cardiffnlp/twitter-roberta-base-sentiment-latest` | HuggingFace | English sentiment |
| `j-hartmann/emotion-english-distilroberta-base` | HuggingFace | Emotion classification |
| `dslim/bert-base-NER` | HuggingFace | Named entity recognition |
| `facebook/bart-large-mnli` | HuggingFace | Zero-shot topic classification |
| `all-MiniLM-L6-v2` | sentence-transformers | Semantic similarity |
| KeyBERT | KeyBERT | Keyword extraction |

All models are downloaded and cached locally on first run. No API keys required.

---

## Supported Languages

Full analysis support for: **English**, **Spanish**, **French**, **German**, **Italian**, **Portuguese**, **Arabic**, **Hindi**, **Urdu**, **Chinese**

Language detection works for 20+ languages including Japanese, Korean, Russian, Turkish, Dutch, Swedish, Danish, Norwegian, Finnish, and Polish.

---

## Deployment

The app includes a health check endpoint (`/health`) and is configured for deployment on platforms like Railway:

```bash
# Production start
FLASK_ENV=production gunicorn app:app --bind 0.0.0.0:$PORT
```

---

## Contributing

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/something-new`)
3. Commit your changes (`git commit -m 'Add something new'`)
4. Push to the branch (`git push origin feature/something-new`)
5. Open a Pull Request

---

## License

This project is open source and available under the [MIT License](LICENSE).

---

## Author

**Saqib Tariq** — [GitHub](https://github.com/saqibtariq22) · [saqibtariq545@gmail.com](mailto:saqibtariq545@gmail.com)

Built as a university NLP lab project exploring real-world applications of transformer-based text analysis.
