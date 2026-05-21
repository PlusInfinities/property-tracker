FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY extract_arkansas_properties.py trim_csv_columns.py ./

CMD ["python", "extract_arkansas_properties.py"]
