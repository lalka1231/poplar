import time
from pathlib import Path

from playwright.sync_api import sync_playwright

from scripts.html_to_markdown import build_meta_markdown
from scripts.markdown_writer import safe_filename, write_index, write_markdown


def read_meta_urls(meta_urls_file: str) -> list:
    urls_path = Path(meta_urls_file)

    if not urls_path.exists():
        return []

    meta_urls = []

    for raw_line in urls_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        if " - " in line:
            name, url = line.split(" - ", 1)
            name = name.strip()
            url = url.strip()
        else:
            name = line
            url = line

        if url:
            meta_urls.append({"name": name, "url": url})

    return meta_urls


def save_html(temp_html_dir: str, title: str, html: str) -> Path:
    temp_html_path = Path(temp_html_dir)
    temp_html_path.mkdir(parents=True, exist_ok=True)

    filepath = temp_html_path / f"{safe_filename(title)}.html"
    filepath.write_text(html, encoding="utf-8")

    return filepath


def find_existing_page(browser, target_url_contains: str):
    pages = []

    for context in browser.contexts:
        pages.extend(context.pages)

    print("Открытые вкладки в CDP:")
    if pages:
        for index, page in enumerate(pages, start=1):
            print(f"{index}. {page.url or ''}")
    else:
        print("Нет открытых вкладок.")

    matched_pages = [
        page
        for page in pages
        if target_url_contains in (page.url or "")
    ]

    if matched_pages:
        print("Найдены подходящие вкладки:")
        for index, page in enumerate(matched_pages, start=1):
            print(f"{index}. {page.url or ''}")
        return matched_pages[0]

    print(
        "Подходящих вкладок по "
        f"target_url_contains='{target_url_contains}' не найдено"
    )
    return None


def export_meta_from_existing_browser(config: dict):
    endpoint_url = config["cdp"]["endpoint_url"]
    target_url_contains = config["cdp"]["target_url_contains"]
    fallback_title = config["cdp"].get("fallback_title", "META page")
    wait_timeout_seconds = int(config["cdp"].get("wait_timeout_seconds", 60))
    poll_interval_seconds = int(config["cdp"].get("poll_interval_seconds", 2))
    output_dir = config["output_dir"]
    temp_html_dir = config["temp_html_dir"]

    print(f"Подключение к браузеру: {endpoint_url}")

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(endpoint_url)

        try:
            target_page = find_existing_page(browser, target_url_contains)

            if target_page is None:
                print(f"Ожидаю открытую вкладку META до {wait_timeout_seconds} сек...")

                start_time = time.time()
                while time.time() - start_time < wait_timeout_seconds:
                    target_page = find_existing_page(browser, target_url_contains)
                    if target_page is not None:
                        break
                    time.sleep(poll_interval_seconds)

            if target_page is None:
                print("Не найдена открытая вкладка META.")
                print(
                    "Откройте META в SberBrowser, который запущен "
                    "с --remote-debugging-port=9222."
                )
                print(f"Искомая часть URL: {target_url_contains}")
                return

            print(f"Найдена вкладка: {target_page.url}")

            url = target_page.url

            try:
                title = target_page.title().strip()
            except Exception:
                title = ""

            if not title:
                title = fallback_title

            html = target_page.content()

            html_path = save_html(temp_html_dir, title, html)
            print(f"Сохранён HTML: {html_path}")

            result = build_meta_markdown(html, url)
            markdown_title = result.get("title") or title
            markdown_body = result["markdown"]

            filepath = write_markdown(output_dir, markdown_title, url, markdown_body)

            exported_files = [
                {
                    "title": markdown_title,
                    "url": url,
                    "path": filepath,
                }
            ]

            index_path = write_index(output_dir, exported_files)

            print(f"Сохранён Markdown: {filepath}")
            print(f"Создан индекс: {index_path}")

        finally:
            try:
                browser.disconnect()
                print("CDP-соединение закрыто. SberBrowser оставлен открытым.")
            except Exception:
                print("CDP-соединение завершено. SberBrowser не закрывался.")


def export_meta(config: dict):
    raise RuntimeError(
        "Режим browser сейчас не является основным. "
        "Используйте mode: cdp_existing и заранее открытый SberBrowser."
    )
