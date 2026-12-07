
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pyproject.toml setup.cfg README.md ./
COPY src/ ./src/

RUN pip install --no-cache-dir .

ENTRYPOINT ["3R-package"]
