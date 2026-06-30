from pathlib import Path

import yaml


CONFIG_NAME = "meta_exporter.yaml"
EXAMPLE_CONFIG_NAME = "meta_exporter.yaml.example"


def find_config(start_dir: Path, max_depth: int = 3) -> Path:
    current_dir = start_dir.resolve()
    found_example = None

    for depth in range(max_depth + 1):
        config_path = current_dir / CONFIG_NAME
        example_path = current_dir / EXAMPLE_CONFIG_NAME

        if config_path.exists():
            return config_path

        if example_path.exists() and found_example is None:
            found_example = example_path

        if current_dir.parent == current_dir:
            break

        if depth < max_depth:
            current_dir = current_dir.parent

    if found_example is not None:
        raise FileNotFoundError(
            "Найден только meta_exporter.yaml.example. "
            "Скопируйте его в meta_exporter.yaml"
        )

    raise FileNotFoundError(
        "Не найден meta_exporter.yaml. "
        "Скопируйте meta_exporter.yaml.example в meta_exporter.yaml"
    )


def load_config(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if config is None:
        raise ValueError(f"Файл конфигурации пустой: {path}")

    if not isinstance(config, dict):
        raise ValueError(f"YAML-конфигурация должна быть словарём: {path}")

    return config


def get_config() -> dict:
    config_path = find_config(Path.cwd())
    return load_config(config_path)


def _require_string(config: dict, key: str) -> None:
    value = config.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"В конфиге должен быть непустой строковый параметр: {key}")


def _require_positive_number(config: dict, key: str) -> None:
    value = config.get(key)
    if value is None:
        raise ValueError(f"В конфиге должен быть параметр: {key}")

    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Параметр {key} должен быть числом") from exc

    if number <= 0:
        raise ValueError(f"Параметр {key} должен быть больше нуля")


def validate_config(config: dict) -> None:
    _require_string(config, "output_dir")
    _require_string(config, "temp_html_dir")

    mode = config.get("mode", "cdp_existing")
    if not isinstance(mode, str) or not mode.strip():
        raise ValueError("В конфиге параметр mode должен быть непустой строкой")

    if mode == "cdp_existing":
        cdp_config = config.get("cdp")
        if not isinstance(cdp_config, dict):
            raise ValueError("Для mode: cdp_existing нужен раздел cdp")

        _require_string(cdp_config, "endpoint_url")
        _require_string(cdp_config, "target_url_contains")
        _require_positive_number(cdp_config, "wait_timeout_seconds")
        _require_positive_number(cdp_config, "poll_interval_seconds")
    elif mode == "browser":
        return
    else:
        raise ValueError(f"Неизвестный mode: {mode}")
