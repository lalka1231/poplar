import re
from pathlib import Path


def safe_filename(name: str) -> str:
    safe_name = re.sub(r'[\\/:*?"<>|]', "_", name or "")
    safe_name = re.sub(r"\s+", " ", safe_name).strip()

    if not safe_name:
        safe_name = "meta_page"

    return safe_name[:120]


def write_markdown(output_dir: str, title: str, url: str, markdown_body: str) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    filename = f"{safe_filename(title)}.md"
    filepath = output_path / filename

    content = f"# {title}\n\nИсточник: {url}\n\n---\n\n{markdown_body}\n"
    filepath.write_text(content, encoding="utf-8")

    return filepath


def write_index(output_dir: str, exported_files: list) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    index_path = output_path / "README.md"
    lines = [
        "# META export",
        "",
        "## Выгруженные страницы",
        "",
    ]

    if exported_files:
        for exported_file in exported_files:
            title = exported_file["title"]
            url = exported_file["url"]
            path = Path(exported_file["path"])
            lines.append(f"- [{title}]({path.name}) — {url}")
    else:
        lines.append("Нет выгруженных страниц.")

    index_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return index_path
