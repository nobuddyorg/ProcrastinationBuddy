FROM python:3.15-alpine3.23

WORKDIR /app
COPY pyproject.toml pyproject.toml
COPY uv.lock uv.lock

RUN apk upgrade --no-cache && apk add --no-cache build-base
RUN pip install --no-cache-dir uv==0.13.7 && uv sync --no-dev && pip uninstall -y pip

COPY .streamlit/ ./.streamlit/
COPY src/ ./src/

ENV BACKEND_URL=http://backend:5001

RUN addgroup -S app && adduser -S app -G app && chown -R app:app /app
USER app

ENTRYPOINT [ "uv", "run", "--no-dev", "streamlit", "run", "src/app.py", "--server.headless", "true" ]
