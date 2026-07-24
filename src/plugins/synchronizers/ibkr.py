import time
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

import requests

from src.core.db import get_session
from src.core.models import Account, Position, PositionHistory, SynchronizerConfig
from src.plugins.synchronizers.base import SynchronizerBase, SyncResult

REFERENCE_CODE_TTL_SECONDS = 86400  # 1 day


class IbkrSynchronizer(SynchronizerBase):
    provider_id = "ibkr"
    provider_name = "Interactive Brokers"

    def sync(self, config: SynchronizerConfig) -> SyncResult:
        result = SyncResult()

        try:
            ref_code = self._get_reference_code(config)
            xml_content = self._get_statement(ref_code, config)
            parsed = self._parse_xml(xml_content)
            self._update_database(config, parsed, result)
        except Exception as e:
            error_msg = str(e)
            if "Invalid reference code" in error_msg or "Reference code not found" in error_msg:
                try:
                    with get_session() as session:
                        config.cached_reference_code = None
                        config.cached_reference_code_expires_at = None
                    ref_code = self._send_request_with_retry(config)
                    xml_content = self._get_statement(ref_code, config)
                    parsed = self._parse_xml(xml_content)
                    self._update_database(config, parsed, result)
                except Exception as retry_e:
                    result.errors.append(str(retry_e))
            else:
                result.errors.append(error_msg)
                with get_session() as session:
                    config.cached_reference_code = None
                    config.cached_reference_code_expires_at = None

        return result

    def test_connection(self, config: SynchronizerConfig) -> dict:
        try:
            ref_code = self._send_request(config)
            return {"status": "ok", "reference_code": ref_code}
        except Exception as e:
            return {"status": "error", "error": str(e)}

    def _get_reference_code(self, config: SynchronizerConfig) -> str:
        if config.cached_reference_code and config.cached_reference_code_expires_at:
            try:
                expires_at = datetime.fromisoformat(config.cached_reference_code_expires_at)
                if datetime.now() < expires_at:
                    return config.cached_reference_code
            except (ValueError, TypeError):
                pass

        ref_code = self._send_request_with_retry(config)

        with get_session() as session:
            config.cached_reference_code = ref_code
            config.cached_reference_code_expires_at = (
                datetime.now() + timedelta(seconds=REFERENCE_CODE_TTL_SECONDS)
            ).isoformat()

        return ref_code

    def _send_request_with_retry(self, config: SynchronizerConfig) -> str:
        try:
            return self._send_request(config)
        except Exception:
            time.sleep(5)
            return self._send_request(config)

    def _send_request(self, config: SynchronizerConfig) -> str:
        url = f"{config.url}/FlexStatementService.SendRequest"
        params = {"t": config.token, "q": config.query_id, "v": "3"}

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        root = ET.fromstring(response.content)

        status = root.findtext(".//Status")
        if status != "Success":
            error_msg = root.findtext(".//ErrorMessage", "Unknown error")
            raise Exception(f"IBKR SendRequest failed: {error_msg}")

        ref_code = root.findtext(".//ReferenceCode")
        if not ref_code:
            raise Exception("No ReferenceCode in response")

        return ref_code

    def _get_statement(self, ref_code: str, config: SynchronizerConfig) -> str:
        time.sleep(3)

        url = f"{config.url}/FlexStatementService.GetStatement"
        params = {"q": ref_code, "t": config.token, "v": "3"}

        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        status = root.findtext(".//Status")
        if status and status != "Success":
            error_msg = root.findtext(".//ErrorMessage", "Unknown error")
            raise Exception(f"IBKR GetStatement failed: {error_msg}")

        return response.text

    def _parse_xml(self, xml_content: str) -> dict:
        root = ET.fromstring(xml_content)

        statement = root.find(".//FlexStatement")
        if statement is None:
            raise Exception("No FlexStatement found in XML")

        account_id = statement.get("accountId")
        to_date = statement.get("toDate")

        date_str = f"{to_date[:4]}-{to_date[4:6]}-{to_date[6:8]}" if to_date else None

        account_info = root.find(".//AccountInformation")
        acct_alias = ""
        currency = "GBP"
        if account_info is not None:
            acct_alias = account_info.get("acctAlias", "")
            currency = account_info.get("currency", "GBP")

        positions = []
        for pos in root.findall(".//OpenPosition"):
            positions.append({
                "symbol": pos.get("symbol"),
                "name": pos.get("description"),
                "value": float(pos.get("positionValue", 0)),
                "currency": pos.get("currency", currency),
                "asset_category": pos.get("assetCategory", ""),
            })

        cash = []
        for cash_entry in root.findall(".//CashReportCurrency"):
            amount = float(cash_entry.get("endingCash", 0))
            curr = cash_entry.get("currency")
            if curr == "BASE_SUMMARY" or amount == 0:
                continue
            cash.append({
                "name": f"{curr} Cash",
                "value": amount,
                "currency": curr,
            })

        return {
            "account_id": account_id,
            "account_name": acct_alias or account_id,
            "currency": currency,
            "date": date_str,
            "positions": positions,
            "cash": cash,
        }

    def _update_database(self, config: SynchronizerConfig, parsed: dict, result: SyncResult):
        with get_session() as session:
            account = session.query(Account).filter(
                Account.account_number == parsed["account_id"]
            ).first()

            if not account:
                account = Account(
                    id=f"acc_{uuid.uuid4().hex[:12]}",
                    name=f"IBKR {parsed['account_name']}",
                    institution="IBKR",
                    account_type="investment",
                    currency=parsed["currency"],
                    account_number=parsed["account_id"],
                    is_active=True,
                    owner="wei",
                    created_at=datetime.now().isoformat(),
                )
                session.add(account)
                session.flush()
                result.created += 1

            config.account_id = account.id
            config.account_name = parsed.get("account_name", account.name)

            all_items = parsed["positions"] + parsed["cash"]
            matched_names = set()

            for item in all_items:
                matched_names.add(item["name"])

                existing = session.query(Position).filter(
                    Position.account_id == account.id,
                    Position.name == item["name"],
                ).first()

                asset_type = "equity" if item.get("asset_category") == "STK" else "cash"

                if existing:
                    existing.currency = item["currency"]
                    existing.updated_at = datetime.now().isoformat()
                    self._upsert_history(session, existing.id, item["value"], parsed["date"])
                    result.updated += 1
                else:
                    position = Position(
                        id=f"pos_{uuid.uuid4().hex[:12]}",
                        account_id=account.id,
                        name=item["name"],
                        type="asset",
                        asset_type=asset_type,
                        currency=item["currency"],
                        created_at=datetime.now().isoformat(),
                    )
                    session.add(position)
                    session.flush()
                    self._upsert_history(session, position.id, item["value"], parsed["date"])
                    result.created += 1

            existing_positions = session.query(Position).filter(
                Position.account_id == account.id
            ).all()

            for pos in existing_positions:
                if pos.name not in matched_names:
                    session.delete(pos)
                    result.deleted += 1

            config.last_sync_at = datetime.now().isoformat()
            config.last_sync_status = "success" if not result.errors else "error"
            config.last_sync_error = "\n".join(result.errors) if result.errors else None

    def _upsert_history(self, session, position_id: str, value: float, date_str: str):
        existing = session.query(PositionHistory).filter(
            PositionHistory.position_id == position_id,
            PositionHistory.date == date_str,
        ).first()

        if existing:
            existing.value = value
        else:
            history = PositionHistory(
                id=f"posh_{uuid.uuid4().hex[:12]}",
                position_id=position_id,
                value=value,
                date=date_str,
            )
            session.add(history)
