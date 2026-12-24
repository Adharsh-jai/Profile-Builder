
FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY app.py .
COPY index.html .

# Create upload directory
RUN mkdir -p uploads

EXPOSE 5000

CMD ["python", "app.py"]
