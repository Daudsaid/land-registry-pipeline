FROM python:3.12-slim

# postgresql-client provides the `psql` binary that load.py shells out to.
RUN apt-get update && apt-get install -y --no-install-recommends \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY pyproject.toml README.md .
COPY src/ src/

RUN pip install --no-cache-dir -e .

COPY . .

ENTRYPOINT ["lrpipeline"]
CMD ["--help"]

