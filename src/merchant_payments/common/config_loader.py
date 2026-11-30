import json
import re

from pathlib import Path
from functools import lru_cache


class ConfigLoader:

    def __init__(self, config_root):

        self.config_root = Path(config_root)

        if not self.config_root.is_dir():
            raise FileNotFoundError(
                f"Config directory not found: "
                f"{self.config_root}"
            )

    @staticmethod
    def validate_identifier(value):

        if not isinstance(value, str) or not re.fullmatch(
            r"[A-Za-z_][A-Za-z0-9_]*",
            value
        ):
            raise ValueError(
                f"Invalid identifier: {value}"
            )

        return value

    @staticmethod
    def read_json(file_path):

        file_path = Path(file_path)

        if not file_path.is_file():
            raise FileNotFoundError(
                f"Configuration not found: {file_path}"
            )

        with file_path.open(
            "r",
            encoding="utf-8"
        ) as file:
            return json.load(file)

    @lru_cache(maxsize=10)
    def load_environment(self, env):

        if env not in {"dev", "test", "prod"}:
            raise ValueError(
                f"Invalid environment: {env}"
            )

        config_path = (
            self.config_root
          
            / "environments"
            / f"{env}.json"
        )

        config = self.read_json(config_path)

        if config["environment"] != env:
            raise ValueError(
                "Environment configuration mismatch"
            )

        return config

    @lru_cache(maxsize=1)
    def load_registry(self):

        return self.read_json(
            self.config_root
            / "sources"
            / "source_registry.json"
        )

    @lru_cache(maxsize=100)
    def load_dataset(self, dataset):

        self.validate_identifier(dataset)

        registry = self.load_registry()

        datasets = registry["datasets"]

        if dataset not in datasets:
            raise ValueError(
                f"Dataset not registered: {dataset}"
            )

        metadata = datasets[dataset]

        if not metadata["enabled"]:
            raise ValueError(
                f"Dataset is disabled: {dataset}"
            )

        config_file = metadata["config_file"]

        if config_file != f"{dataset}.json":
            raise ValueError(
                f"Unexpected config filename: {config_file}"
            )

        config_path = (
            self.config_root
            / "sources"
            / config_file
        )

        config = self.read_json(config_path)

        if config["dataset"] != dataset:
            raise ValueError(
                "Dataset configuration mismatch"
            )

        return config

    def get_enabled_datasets(self):

        registry = self.load_registry()

        return [
            dataset
            for dataset, metadata
            in registry["datasets"].items()
            if metadata["enabled"]
        ]