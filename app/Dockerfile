FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8080
# Tek işçi/tek iş parçacığı: Pod başına eşzamanlılık sabit tutulur, ölçeklenme
# yalnızca replika sayısından kaynaklanır.
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "1", "app:app"]
