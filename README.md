# Диплой
Первый запуск
cp .env.example .env
## заполни секреты в .env
docker compose up -d --build
curl http://localhost:8000/health   # ожидаем {"status":"ok","redis":"ok"}
Секреты только в корневом .env. Файлы services/*/.env — для локального запуска без Docker, на сервер не копировать.

Trusted domains (Nextcloud)
Воркеры ходят на Nextcloud по имени сервиса: http://nextcloud (Host: nextcloud).

Свежий volume — достаточно в compose:
NEXTCLOUD_TRUSTED_DOMAINS: localhost 127.0.0.1 nextcloud
Уже существующий volume — env при старте не обновит config.php. Добавить вручную:
docker exec -u www-data ganbaru_nextcloud php occ config:system:get trusted_domains
docker exec -u www-data ganbaru_nextcloud php occ config:system:set trusted_domains 2 --value=nextcloud
## Загрузить образы tar.gz и установить внутрь контейнера nextcloud v29
1. Tasks (v0.16.1) — https://apps.nextcloud.com/apps/tasks
2. Collectives(wiki) - https://apps.nextcloud.com/apps/collectives
tar.gz: https://github.com/nextcloud/collectives/releases/download/v2.18.1/collectives-2.18.1.tar.gz
3. Deck (канбан) - https://apps.nextcloud.com/apps/deck
tar.gz: https://github.com/nextcloud-releases/deck/releases/download/v1.13.10/deck-v1.13.10.tar.gz
Релиз: https://github.com/nextcloud-releases/deck/releases/tag/v1.13.10
4. Calendar (v4.7.20) — https://apps.nextcloud.com/apps/calendar

## индекс 2 — свободный; 0/1 обычно localhost / 127.0.0.1
docker compose restart time_task_worker
Проверка:
docker run --rm --network <project>_ganbaru_net curlimages/curl:8.5.0 -s http://nextcloud/status.php
Ок: JSON со "installed":true. Плохо: "Trusted domain error" / HTTP 400.
Без nextcloud в trusted domains time_task_worker получает CalDAV 400 и уходит в restart loop.

Сервисы и URL внутри сети
Снаружи (dev)	Внутри Docker
localhost:8000
http://main_panel:8000
localhost:8080
http://nextcloud
localhost:5432
postgres:5432
localhost:6379
redis:6379
В compose URL для app-сервисов задаются через docker-DNS, не через localhost из .env.

Полезные команды
docker compose ps
docker compose logs -f main_panel time_task_worker notification_worker
docker compose up -d --build
Локальные ограничения (не прод)
VPN на Windows часто не прокидывается в контейнеры → Telegram из notification_worker может не открываться; на VPS с доступом к TG обычно ок.
Смена POSTGRES_PASSWORD / NC_POSTGRES_PASSWORD после первого init volume не меняет пароль в уже созданной БД.
После деплоя (чек)
/health у main_panel
Логин в NC (localhost:8080 или домен)
task_bot + app password, расшаренные календари/задачи
Привязка Telegram из панели
Логи time_task_worker: poll без 400; notification_worker: бот/отправка
Автоматизация позже (бэклог): init-скрипт/entrypoint для Nextcloud: occ config:system:set trusted_domains … при каждом старте (идемпотентно) — тогда пункт про ручной occ можно убрать.


## Бэклог «следующего патча»
### Nextcloud / воркер
Маппинг NC-user → unic_id (не только DEFAULT_UNIC_ID) — когда появятся разные получатели
README: сервисный task_bot + шаринг списка «Задачи»

### Качество
Тесты: auth, users CRUD/roles, warm cache, classify 1d/2h/overdue, parse stream, dispatch dedup

Логирование: structlog/loguru или std logging JSON, request_id, метрики/простые алерты

# Сознательно не в этот патч
Полный CalDAV «все юзеры под их паролями»
SSO (убрать 2 логина)
IoT / доп. WS-фичи

# Короткий список в тикет «Patch 2»
1. Тесты критичных модулей
2. Централизованное логирование
