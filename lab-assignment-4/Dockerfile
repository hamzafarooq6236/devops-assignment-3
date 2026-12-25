FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY model.pkl inference.py train.py metrics.json ./
# Sample input used only to seed the Kubernetes PersistentVolume on first run.
COPY cicd_build_test_data.csv ./cicd_build_test_data.csv

RUN mkdir -p /input/data /output

EXPOSE 8000

# Run inference (reads /input/data/cicd_build_test_data.csv and writes
# /output/predictions.csv). In Kubernetes, SERVE_AFTER_INFERENCE=true keeps
# the container running and serves /output over HTTP for the Service.
CMD ["sh", "-c", "python inference.py && if [ \"$SERVE_AFTER_INFERENCE\" = \"true\" ]; then exec python -m http.server 8000 --directory /output; fi"]
