# Skill: adt-markdownify-meta

## Назначение
Выгружает открытую страницу META в Markdown.

## Вход
Открытая вкладка META в SberBrowser, запущенном с remote-debugging-port=9222.

## Выход
Markdown-файл в output/ и raw HTML в temp_html/.

## Ограничения
- Не использует API.
- Не сохраняет cookies/tokens.
- Не выполняет авторизацию.
- Не закрывает браузер.
