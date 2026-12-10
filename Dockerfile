FROM python:3.12-slim
WORKDIR /srv
COPY app ./app
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION
EXPOSE 8000
CMD ["python", "-m", "app.main"]
