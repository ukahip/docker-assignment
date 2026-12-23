# Start with a small system that already has Python
FROM python:3.13-slim
WORKDIR /app

# Install Flask and redis
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the app in, then run it as a normal user
COPY app.py .
USER nobody
EXPOSE 8000
CMD ["python", "app.py"]
