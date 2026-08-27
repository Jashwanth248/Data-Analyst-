FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

EXPOSE 8501
CMD ["sh", "-c", "python -m src.airline_ops.pipeline --days 30 --flights-per-day 900 && streamlit run dashboard/app.py --server.address=0.0.0.0"]
