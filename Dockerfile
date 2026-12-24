FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY pyproject.toml .

ENV PYTHONPATH=/app/src
ENV SHORTENER_DB=/app/data/shortener.db
RUN mkdir -p /app/data

EXPOSE 8009
CMD ["uvicorn", "url_shortener.api:app", "--host", "0.0.0.0", "--port", "8009"]
