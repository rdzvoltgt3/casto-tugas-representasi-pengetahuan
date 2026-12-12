# Optional. Build from the CASTO-Tahap2 folder:  docker build -f recommender/Dockerfile -t casto .
FROM python:3.12-slim
WORKDIR /srv
COPY recommender/requirements.txt recommender/requirements.txt
RUN pip install --no-cache-dir -r recommender/requirements.txt
COPY ontology/src/ontology/artifacts/stco-inferred.ttl ontology/src/ontology/artifacts/stco-inferred.ttl
COPY recommender/app recommender/app
WORKDIR /srv/recommender
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
