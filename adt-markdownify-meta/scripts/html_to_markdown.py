from bs4 import BeautifulSoup
import html2text


META_CHECKLIST = """## Проверка разделов META

- Иерархия АС > ФП > Модуль > Подмодуль > ТК: Не проверено
- Точки взаимодействия + API: Не проверено
- Интеграционные взаимодействия + API: Не проверено
- Стенды: Не проверено
- Технические ресурсы: Не проверено

---"""


def clean_html(html: str) -> str:
    soup = BeautifulSoup(html or "", "html.parser")

    for tag in soup(["script", "style", "noscript", "svg", "canvas"]):
        tag.decompose()

    return str(soup)


def extract_title(html: str, fallback: str = "META page") -> str:
    soup = BeautifulSoup(html or "", "html.parser")

    h1 = soup.find("h1")
    if h1:
        h1_text = h1.get_text(" ", strip=True)
        if h1_text:
            return h1_text

    title = soup.find("title")
    if title:
        title_text = title.get_text(" ", strip=True)
        if title_text:
            return title_text

    return fallback


def normalize_blank_lines(text: str) -> str:
    lines = (text or "").splitlines()
    normalized_lines = []
    blank_count = 0

    for line in lines:
        if line.strip():
            blank_count = 0
            normalized_lines.append(line.rstrip())
        else:
            blank_count += 1
            if blank_count <= 2:
                normalized_lines.append("")

    return "\n".join(normalized_lines).strip()


def html_to_markdown(html: str) -> str:
    cleaned_html = clean_html(html)

    converter = html2text.HTML2Text()
    converter.ignore_links = False
    converter.ignore_images = True
    converter.body_width = 0

    markdown = converter.handle(cleaned_html)
    return normalize_blank_lines(markdown)


def build_meta_markdown(html: str, url: str) -> dict:
    cleaned_html = clean_html(html)
    title = extract_title(cleaned_html)
    markdown_page = html_to_markdown(cleaned_html)
    markdown = normalize_blank_lines(f"{META_CHECKLIST}\n\n{markdown_page}")

    return {
        "title": title,
        "markdown": markdown,
    }
