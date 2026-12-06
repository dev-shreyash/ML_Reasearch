FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# libgomp1 is required by XGBoost and scikit-learn OpenMP runtime
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY app/ ./app/
COPY model/ ./model/
COPY data/ ./data/
COPY tests/ ./tests/
COPY docs/build_report_from_template.py ./docs/

EXPOSE 8501

CMD ["sh", "-c", "if [ ! -f model/artifacts/xgboost_optimized_model.pkl ]; then python model/train_pipeline.py; fi && streamlit run app/app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true"]
