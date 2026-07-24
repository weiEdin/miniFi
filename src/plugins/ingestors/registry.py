

class IngestorRegistry:
    _parsers: dict[str, type] = {}
    _configs: dict[str, dict] = {}

    @classmethod
    def register(cls, parser_class: type, config: dict | None = None) -> None:
        parser_id = getattr(parser_class, "parser_id", None)
        if not parser_id:
            raise ValueError(f"{parser_class.__name__} must define parser_id")
        cls._parsers[parser_id] = parser_class
        if config:
            cls._configs[parser_id] = config

    @classmethod
    def get(cls, parser_id: str) -> type:
        if parser_id not in cls._parsers:
            raise KeyError(f"Parser '{parser_id}' not registered")
        return cls._parsers[parser_id]

    @classmethod
    def get_config(cls, parser_id: str) -> dict | None:
        return cls._configs.get(parser_id)

    @classmethod
    def is_registered(cls, parser_id: str) -> bool:
        return parser_id in cls._parsers

    @classmethod
    def validate_references(cls, parser_ids: list[str]) -> list[str]:
        errors = []
        for pid in parser_ids:
            if not cls.is_registered(pid):
                errors.append(f"Parser '{pid}' not registered")
        return errors

    @classmethod
    def clear(cls) -> None:
        cls._parsers.clear()
        cls._configs.clear()
