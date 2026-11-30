from datetime import date, datetime
from dataclasses import dataclass

@dataclass(frozen=True)
class RuntimeParameters:

    env: str
    dataset: str
    run_date: str
    run_mode: str
    run_id: str
    dry_run: bool
    file_id: str = ""

    def validate(self):
        if self.env not in {"dev","test","prod"}:
            raise ValueError(f"invalid Environment {self.env}")

        if not self.dataset:
            raise ValueError(f"DATASET is mandetory")

        if not self.run_date:
            raise ValueError(f"RUN_DATE is mandatory")

        try:
            parsed_date = date.fromisoformat(self.run_date)

            if parsed_date.isoformat() != self.run_date:
                raise ValueError()

        except ValueError:
            raise ValueError("RUNDATE must be in YYYY-MM-DD format")

        if self.run_mode not in {"FULL","INCREMENTAL","REPLAY"}:
            raise ValueError(f"Invalid run mode {self.run_mode}")

        if not self.run_id:
            raise ValueError(f"RUN_ID is mandatory")

        if self.run_mode == "REPLAY" and not self.file_id:
            raise ValueError(f"for REPLAY mode FILE_ID is mandatory")

        if self.run_mode != "REPLAY" and self.file_id:
            raise ValueError(f"file_id is only supported in run_mode")

        return self