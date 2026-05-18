FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install requests beautifulsoup4 kafka-python boto3 langdetect
CMD ["python", "scraper_batch.py"]