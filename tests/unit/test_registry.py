import pytest

from src.core.registry import PluginRegistry
from src.plugins.analyzers.base import AnalyzerBase, HealthDimension
from src.plugins.assets.base import AssetBase
from src.plugins.ingestors.base import IngestorBase, ParsedRecord
from src.plugins.ingestors.registry import IngestorRegistry
from src.plugins.reporters.base import ReporterBase


class TestAsset:
    asset_type_id = "test_asset"
    asset_type_name = "Test Asset"


class NoIdAsset(AssetBase):
    def get_balance(self, as_of):
        return 0

    def get_holdings(self, as_of):
        return []

    def get_liquidity_tier(self):
        return "liquid"


def test_register_asset_plugin():
    PluginRegistry.clear()
    PluginRegistry.register_asset(TestAsset)
    assert PluginRegistry.get_asset_class("test_asset") is TestAsset


def test_register_asset_without_id():
    PluginRegistry.clear()
    with pytest.raises(ValueError):
        PluginRegistry.register_asset(NoIdAsset)


def test_get_unregistered_asset():
    PluginRegistry.clear()
    with pytest.raises(KeyError):
        PluginRegistry.get_asset_class("nonexistent")


class TestAnalyzer:
    analyzer_id = "test_analyzer"
    analyzer_name = "Test Analyzer"

    def analyze(self, snapshot):
        return HealthDimension(
            name="test", score=80, status="green", confidence="high", message="ok"
        )


def test_register_analyzer_plugin():
    PluginRegistry.clear()
    PluginRegistry.register_analyzer(TestAnalyzer)
    assert PluginRegistry.get_analyzer_class("test_analyzer") is TestAnalyzer


class TestReporter:
    reporter_id = "test_reporter"
    reporter_name = "Test Reporter"

    def generate(self, snapshot, health_result):
        return {"report": "data"}


def test_register_reporter_plugin():
    PluginRegistry.clear()
    PluginRegistry.register_reporter(TestReporter)
    assert PluginRegistry.get_reporter_class("test_reporter") is TestReporter


def test_clear_all():
    PluginRegistry.register_asset(TestAsset)
    PluginRegistry.register_analyzer(TestAnalyzer)
    PluginRegistry.register_reporter(TestReporter)
    PluginRegistry.clear()
    with pytest.raises(KeyError):
        PluginRegistry.get_asset_class("test_asset")


class TestIngestor:
    parser_id = "test_parser"
    parser_name = "Test Parser"

    def detect(self, file_path):
        return True

    def parse(self, file_path):
        return []


def test_register_ingestor():
    IngestorRegistry.clear()
    IngestorRegistry.register(TestIngestor)
    assert IngestorRegistry.get("test_parser") is TestIngestor


def test_register_ingestor_without_id():
    class NoIdIngestor(IngestorBase):
        def detect(self, file_path):
            return True

        def parse(self, file_path):
            return []

    IngestorRegistry.clear()
    with pytest.raises(ValueError):
        IngestorRegistry.register(NoIdIngestor)


def test_validate_references():
    IngestorRegistry.clear()
    IngestorRegistry.register(TestIngestor)
    errors = IngestorRegistry.validate_references(["test_parser", "unknown_parser"])
    assert len(errors) == 1
    assert "unknown_parser" in errors[0]
