
import json
from pathlib import Path


class JSONLWriter:

    def __init__(self, output_directory="data/generated"):

        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(
            parents=True,
            exist_ok=True
        )

    def reset(self, filename="telemetry.jsonl"):
        output_path = self.output_directory / filename
        output_path.write_text("", encoding="utf-8")
        return output_path

    def write_events(self, events, filename="telemetry.jsonl"):

        output_path = self.output_directory / filename

        with output_path.open("a", encoding="utf-8") as file:

            for event in events:
                file.write(
                    json.dumps(event, separators=(",", ":")) + "\n"
                )

        return output_path
