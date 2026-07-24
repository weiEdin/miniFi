
from src.core.config import load_accounts_config, load_reports_config
from src.core.registry import PluginRegistry
from src.plugins.ingestors.registry import IngestorRegistry


def validate_parser_references() -> list[str]:
    errors = []
    try:
        accounts_config = load_accounts_config()
    except Exception as e:
        return [f"Failed to load accounts config: {e}"]

    for account in accounts_config.accounts:
        if account.ingest and account.ingest.parser:
            if not IngestorRegistry.is_registered(account.ingest.parser):
                parser = account.ingest.parser
                account_id = account.id
                errors.append(
                    f"Parser '{parser}' referenced by account '{account_id}' is not registered"
                )
    return errors


def validate_analyzer_references() -> list[str]:
    errors = []
    try:
        reports_config = load_reports_config()
    except Exception as e:
        return [f"Failed to load reports config: {e}"]

    for template in reports_config.templates:
        for section in template.sections:
            if section.analyzer_id and section.analyzer_id != "analyzer_all":
                try:
                    PluginRegistry.get_analyzer_class(section.analyzer_id)
                except KeyError:
                    aid = section.analyzer_id
                    tid = template.id
                    errors.append(
                        f"Analyzer '{aid}' referenced in report '{tid}' is not registered"
                    )
    return errors


def run_doctor() -> tuple[bool, list[str]]:
    all_errors = []
    all_errors.extend(validate_parser_references())
    all_errors.extend(validate_analyzer_references())

    if all_errors:
        return False, all_errors
    return True, ["All references valid"]
