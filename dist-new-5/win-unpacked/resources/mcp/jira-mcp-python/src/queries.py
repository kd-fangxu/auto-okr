import os
import yaml
from pathlib import Path
from typing import Optional
from .models import SavedQuery


class QueryManager:
    def __init__(self, config_path: Optional[str] = None):
        if config_path is None:
            base_dir = Path(__file__).parent.parent
            config_path = base_dir / "config" / "queries.yaml"
        self.config_path = Path(config_path)
        self._queries: list[SavedQuery] = []
        self._load_queries()

    def _load_queries(self):
        if not self.config_path.exists():
            return

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f) or {}
                queries_list = data.get("queries", [])
                for q in queries_list:
                    self._queries.append(
                        SavedQuery(
                            name=q.get("name", ""),
                            description=q.get("description"),
                            jql=q.get("jql", ""),
                        )
                    )
        except Exception:
            pass

    def get_query(self, name: str) -> Optional[SavedQuery]:
        for q in self._queries:
            if q.name == name:
                return q
        return None

    def list_queries(self) -> list[SavedQuery]:
        return self._queries
