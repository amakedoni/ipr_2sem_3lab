# Lab7 FastAPI Observability

Лабораторная поднимает локальный стек наблюдаемости для FastAPI-сервиса:

- `backend` - приложение с `/health`, `/api/stats` и `/metrics`;
- `prometheus` - сбор метрик с backend;
- `grafana` - просмотр метрик и трейсов;
- `tempo` - прием OTLP-трейсов от backend.

## Требования

- Docker;
- Docker Compose v2.

## Запуск

Из корня проекта выполните:

```bash
docker compose up --build -d
```

Проверить, что контейнеры запущены:

```bash
docker compose ps
```

Ожидаемый результат: сервисы `backend`, `prometheus`, `grafana` и `tempo` находятся в состоянии `Up`.

## Адреса сервисов

- API: http://localhost:8080
- Metrics: http://localhost:8080/metrics
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001
- Tempo: http://localhost:3200

Логин и пароль Grafana:

```text
admin / admin
```

## Проверка API

Проверить healthcheck:

```bash
curl http://localhost:8080/health
```

Ожидаемый ответ:

```json
{"status":"ok"}
```

Проверить бизнес-эндпоинт:

```bash
curl http://localhost:8080/api/stats
```

Ожидаемый ответ содержит поле `tickets`, например:

```json
{"tickets":42}
```

## Проверка метрик

Открыть endpoint метрик:

```bash
curl http://localhost:8080/metrics
```

В выводе должны быть метрики:

- `http_requests_total` - counter HTTP-запросов;
- `http_request_duration_seconds` - histogram длительности запросов;
- `support_requests_total` - бизнес-метрика обращений.

Быстрая проверка через `grep`:

```bash
curl -s http://localhost:8080/metrics | grep -E "http_requests_total|http_request_duration_seconds|support_requests_total"
```

## Генерация нагрузки

Чтобы в Prometheus и Tempo появились данные, выполните несколько запросов:

```bash
for i in {1..10}; do
  curl -s http://localhost:8080/health > /dev/null
  curl -s http://localhost:8080/api/stats > /dev/null
done
```

После этого подождите 10-20 секунд, чтобы Prometheus успел собрать метрики, а Tempo получил трейсы.

## Проверка Prometheus

Откройте Prometheus:

```text
http://localhost:9090
```

Проверка цели сбора:

1. Откройте `Status -> Target health`.
2. Найдите jobs `backend` и `prometheus`.
3. Убедитесь, что targets `backend:8080` и `localhost:9090` находятся в состоянии `UP`.

Проверка PromQL:

```promql
http_requests_total
```

```promql
support_requests_total
```

```promql
histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))
```

Успешная проверка: PromQL-запросы возвращают данные.

## Проверка Grafana

Откройте Grafana:

```text
http://localhost:3001
```

Войдите с учетными данными `admin / admin`.

Источники данных создаются автоматически через provisioning:

- Prometheus:
  - type: `Prometheus`;
  - URL: `http://prometheus:9090`.
- Tempo:
  - type: `Tempo`;
  - URL: `http://tempo:3200`.

Откройте `Dashboards -> Lab7 -> Lab7 Backend Observability`.

На дашборде должны быть панели с PromQL-запросами:

```promql
sum by (route) (rate(http_requests_total[1m]))
```

```promql
support_requests_total
```

```promql
histogram_quantile(0.95, sum by (le, route) (rate(http_request_duration_seconds_bucket[5m])))
```

На дашборде должны отображаться метрики backend после генерации нагрузки.

## Проверка трейсов в Tempo

Перед проверкой выполните запрос к API:

```bash
curl http://localhost:8080/api/stats
```

Затем в Grafana:

1. Откройте `Explore`.
2. Выберите datasource `Tempo`.
3. Найдите трейсы по сервису `telegram-support-backend`.
4. Откройте найденный trace и проверьте, что внутри есть span-ы HTTP-запроса к API.

Успешная проверка: trace открывается и содержит span-ы backend.


Нужно приложить:

- Prometheus `Status -> Target health`, где jobs `backend` и `prometheus` находятся в состоянии `UP`;
- Grafana dashboard `Lab7 Backend Observability` с метриками backend;
- Grafana `Explore -> Tempo` с открытым trace и span-ами запроса к API.

## Остановка

Остановить стек:

```bash
docker compose down
```

Остановить стек и удалить volumes:

```bash
docker compose down -v
```
