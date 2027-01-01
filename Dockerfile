# First-slice validation and coded outputs only. Build from a clean checkout.
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY pipeline/*.py ./pipeline/
COPY scripts/*.py ./scripts/
COPY sql/*.sql ./sql/
COPY tests/*.py ./tests/
USER 65532:65532
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]
