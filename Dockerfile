FROM python:3.11-slim

ENV PIP_NO_CACHE_DIR=1     PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt ./
RUN apt-get update && apt-get install -y --no-install-recommends build-essential  && pip install -r requirements.txt  && apt-get purge -y build-essential && rm -rf /var/lib/apt/lists/*

COPY . .

# Streamlit config for LAN access
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0     STREAMLIT_SERVER_PORT=8501     STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
