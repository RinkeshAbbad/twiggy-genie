FROM node:24-bookworm-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 APP_ENV=production
WORKDIR /srv/backend
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/app ./app
COPY backend/scripts ./scripts
COPY backend/production.py .
COPY data/twiggy_genie_v1 /srv/data/twiggy_genie_v1
COPY --from=web /web/dist /srv/frontend/dist
USER 10001
EXPOSE 10000
CMD ["python", "production.py"]
