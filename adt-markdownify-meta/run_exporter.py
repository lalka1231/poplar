from scripts.config_loader import get_config, validate_config


def main():
    print("Запуск выгрузки META в Markdown...")
    config = get_config()
    validate_config(config)

    mode = config.get("mode", "cdp_existing")

    if mode == "cdp_existing":
        from scripts.scrape_meta import export_meta_from_existing_browser

        export_meta_from_existing_browser(config)
    elif mode == "browser":
        from scripts.scrape_meta import export_meta

        export_meta(config)
    else:
        raise ValueError(f"Неизвестный mode: {mode}")

    print("Выгрузка завершена.")


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as e:
        print(f"[CONFIG ERROR] {e}")
    except ValueError as e:
        print(f"[VALUE ERROR] {e}")
    except ImportError as e:
        print(f"[IMPORT ERROR] {e}")
        print("Проверьте зависимости: pip install -r requirements.txt")
    except Exception as e:
        print(f"[ERROR] {e}")
