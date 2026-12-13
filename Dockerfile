# syntax=docker/dockerfile:1
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    NLTK_DATA=/usr/share/nltk_data \
    PORT=8080

WORKDIR /app

# psycopg2 needs libpq
RUN apt-get update && apt-get install -y --no-install-recommends build-essential gcc libpq-dev \
  && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# NLTK data used by the review preprocessing (text_preprocessing.py)
RUN python -m nltk.downloader -d "$NLTK_DATA" stopwords punkt_tab wordnet omw-1.4 averaged_perceptron_tagger_eng

COPY . .

# Run as an unprivileged user (Hugging Face Spaces requires uid 1000)
RUN useradd -m -u 1000 app && mkdir -p /app/temp && chown -R app:app /app
USER app

EXPOSE 8080
CMD ["./docker-entrypoint.sh"]
