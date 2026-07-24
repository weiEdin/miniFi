

class PluginRegistry:
    _assets: dict[str, type] = {}
    _analyzers: dict[str, type] = {}
    _reporters: dict[str, type] = {}

    @classmethod
    def register_asset(cls, asset_class: type) -> None:
        asset_type_id = getattr(asset_class, "asset_type_id", None)
        if not asset_type_id:
            raise ValueError(f"{asset_class.__name__} must define asset_type_id")
        cls._assets[asset_type_id] = asset_class

    @classmethod
    def get_asset_class(cls, asset_type_id: str) -> type:
        if asset_type_id not in cls._assets:
            raise KeyError(f"Asset type '{asset_type_id}' not registered")
        return cls._assets[asset_type_id]

    @classmethod
    def register_analyzer(cls, analyzer_class: type) -> None:
        analyzer_id = getattr(analyzer_class, "analyzer_id", None)
        if not analyzer_id:
            raise ValueError(f"{analyzer_class.__name__} must define analyzer_id")
        cls._analyzers[analyzer_id] = analyzer_class

    @classmethod
    def get_analyzer_class(cls, analyzer_id: str) -> type:
        if analyzer_id not in cls._analyzers:
            raise KeyError(f"Analyzer '{analyzer_id}' not registered")
        return cls._analyzers[analyzer_id]

    @classmethod
    def register_reporter(cls, reporter_class: type) -> None:
        reporter_id = getattr(reporter_class, "reporter_id", None)
        if not reporter_id:
            raise ValueError(f"{reporter_class.__name__} must define reporter_id")
        cls._reporters[reporter_id] = reporter_class

    @classmethod
    def get_reporter_class(cls, reporter_id: str) -> type:
        if reporter_id not in cls._reporters:
            raise KeyError(f"Reporter '{reporter_id}' not registered")
        return cls._reporters[reporter_id]

    @classmethod
    def clear(cls) -> None:
        cls._assets.clear()
        cls._analyzers.clear()
        cls._reporters.clear()
