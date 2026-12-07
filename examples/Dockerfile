FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml ./
RUN useradd --create-home appuser
USER appuser
CMD ["python", "-m", "http.server"]
