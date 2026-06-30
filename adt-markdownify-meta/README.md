# adt-markdownify-meta

Назначение:
Выгрузка уже открытой страницы META в Markdown.

Скрипт подключается к уже открытому SberBrowser через CDP, находит вкладку по части URL, сохраняет сырой HTML в `temp_html/`, конвертирует страницу в Markdown и создаёт индекс в `output/README.md`.

## Разработка на личном устройстве

На личном устройстве:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Для проверки синтаксиса:

```bash
python -m py_compile run_exporter.py scripts/config_loader.py scripts/scrape_meta.py scripts/html_to_markdown.py scripts/markdown_writer.py
```

Важно:
На личном устройстве можно проверить код и конвертацию, но реальную META-страницу получится выгрузить только на корпоративном ПК, где доступен SberBrowser и корпоративная сеть.

## Перенос на корпоративный ПК

1. Загрузить проект в GitHub.
2. На корпоративном ПК выполнить:

```bash
git clone <URL_РЕПОЗИТОРИЯ>
cd adt-markdownify-meta
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Если на корпоративном ПК внутренний node Playwright блокируется fapolicyd, использовать системный node:

```bash
export PLAYWRIGHT_NODEJS_PATH=/usr/bin/node
```

## Настройка конфига

Скопировать пример:

```bash
cp meta_exporter.yaml.example meta_exporter.yaml
```

Проверить в `meta_exporter.yaml`:

```yaml
mode: "cdp_existing"

cdp:
  endpoint_url: "http://127.0.0.1:9222"
  target_url_contains: "sberbank.ru"
  fallback_title: "META page"
  wait_timeout_seconds: 60
  poll_interval_seconds: 2
```

## Основной режим: cdp_existing

Сценарий:
1. Пользователь запускает SberBrowser вручную.
2. Пользователь открывает META.
3. Скрипт подключается к открытому браузеру.
4. Скрипт сохраняет HTML и Markdown.

Команда запуска SberBrowser на корпоративном Linux:

```bash
/opt/Sberbrowser/sberbrowser/sberbrowser \
  --remote-debugging-port=9222 \
  --user-data-dir=/tmp/sberbrowser-meta-profile \
  --no-sandbox \
  --disable-setuid-sandbox \
  --disable-dev-shm-usage \
  --disable-component-update \
  --disable-background-networking \
  --disable-sync \
  --password-store=basic \
  --use-mock-keychain
```

Важно:
терминал с SberBrowser не закрывать.

Потом открыть страницу META вручную.

Потом во втором терминале:

```bash
cd adt-markdownify-meta
source .venv/bin/activate
export PLAYWRIGHT_NODEJS_PATH=/usr/bin/node
python run_exporter.py
```

## Что создаётся

- `temp_html/*.html` — сырой HTML страницы
- `output/*.md` — Markdown
- `output/README.md` — индекс выгрузки

## Если вкладка не найдена

Проверить:
1. SberBrowser запущен с `--remote-debugging-port=9222`.
2. Страница META открыта именно в этом окне.
3. В URL есть `sberbank.ru`.
4. В `meta_exporter.yaml` стоит `target_url_contains: "sberbank.ru"`.
5. Проверить CDP вручную:
   `http://127.0.0.1:9222/json/version`
   `http://127.0.0.1:9222/json`

## Какие ошибки SberBrowser можно игнорировать

Если есть DevTools listening и браузер работает, можно игнорировать:
- failed to connect to MCS endpoint
- component updater errors
- password manager errors
- QUOTA_EXCEEDED
- DIRECTED_ENDPOINT
