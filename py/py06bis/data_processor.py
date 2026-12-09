from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    def __init__(self) -> None:
        self.entries: list[tuple[int, str]] = []
        self.counter = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        return self.entries.pop(0)


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, bool):
            return False
        if isinstance(data, (int, float)):
            return True
        if isinstance(data, list):
            return all(
                isinstance(e, (int, float)) and not isinstance(e, bool)
                for e in data
            )
        return False

    def ingest(self, data: int | float | list[int] | list[float]) -> None:
        if not self.validate(data):
            raise ValueError("Improper numeric data")
        if isinstance(data, list):
            values = data
        else:
            values = [data]
        for value in values:
            self.entries.append((self.counter, str(value)))
            self.counter += 1


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, str):
            return True
        if isinstance(data, list):
            return all(
                isinstance(e, str) for e in data
            )
        return False

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")
        if isinstance(data, list):
            values = data
        else:
            values = [data]
        for value in values:
            self.entries.append((self.counter, value))
            self.counter += 1


class LogProcessor(DataProcessor):
    def _valid_log(self, entry: Any) -> bool:
        if not isinstance(entry, dict):
            return False
        return all(
            isinstance(k, str) and isinstance(v, str)
            for k, v in entry.items()
        )

    def validate(self, data: Any) -> bool:
        if isinstance(data, dict):
            return self._valid_log(data)
        if isinstance(data, list):
            return all(self._valid_log(e) for e in data)
        return False

    def ingest(
        self, data: dict[str, str] | list[dict[str, str]]
    ) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")
        if isinstance(data, list):
            values = data
        else:
            values = [data]
        for value in values:
            line = f"{value['log_level']}: {value['log_message']}"
            self.entries.append((self.counter, line))
            self.counter += 1


def extract(proc: DataProcessor, count: int, label: str) -> None:
    plural = "value" if count == 1 else "values"
    print(f" Extracting {count} {plural}...")
    for _ in range(count):
        rank, value = proc.output()
        print(f" {label} {rank}: {value}")


def try_validate(proc: DataProcessor, data: Any) -> None:
    print(f" Trying to validate input '{data}': {proc.validate(data)}")


if __name__ == "__main__":
    print("=== Code Nexus - Data Processor ===")

    print("\nTesting Numeric Processor...")
    numeric = NumericProcessor()
    try_validate(numeric, 42)
    try_validate(numeric, "Hello")
    print(" Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric.ingest("foo")
    except ValueError as e:
        print(f" Got exception: {e}")
    numbers = [1, 2, 3, 4, 5]
    print(f" Processing data: {numbers}")
    numeric.ingest(numbers)
    extract(numeric, 3, "Numeric value")

    print("\nTesting Text Processor...")
    text = TextProcessor()
    try_validate(text, 42)
    words = ["Hello", "Nexus", "World"]
    print(f" Processing data: {words}")
    text.ingest(words)
    extract(text, 1, "Text value")

    print("\nTesting Log Processor...")
    log = LogProcessor()
    try_validate(log, "Hello")
    logs = [
        {"log_level": "NOTICE", "log_message": "Connection to server"},
        {"log_level": "ERROR", "log_message": "Unauthorized access!!"},
    ]
    print(f" Processing data: {logs}")
    log.ingest(logs)
    extract(log, 2, "Log entry")
