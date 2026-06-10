from __future__ import annotations

import json
from typing import Any, Dict, List, Union
from urllib.parse import urlencode
from urllib.request import urlopen

BASE_URL = "http://10.62.164.38:801/eportal/portal/mac"


def normalize_user_id(user_id: str) -> str:
    return str(user_id).strip().upper()


def format_mac(raw_mac: str) -> str:
    mac = (raw_mac or "").strip().replace(":", "").replace("-", "").lower()
    if len(mac) != 12:
        return (raw_mac or "").upper()
    return ":".join(mac[i : i + 2] for i in range(0, 12, 2)).upper()


def _request_json(url: str, params: Dict[str, Any], timeout: int = 10) -> Dict[str, Any]:
    query = urlencode(params)
    full_url = f"{url}?{query}"

    try:
        with urlopen(full_url, timeout=timeout) as response:
            raw = response.read().decode("utf-8", errors="replace")
    except Exception as exc:  # pragma: no cover - network path
        return {"result": 0, "msg": f"请求失败: {exc}"}

    payload = _parse_json_or_jsonp(raw)
    if payload is None:
        return {"result": 0, "msg": f"返回非JSON: {raw[:120]}"}

    if not isinstance(payload, dict):
        return {"result": 0, "msg": "接口返回格式异常"}

    return payload


def _parse_json_or_jsonp(raw: str) -> Dict[str, Any] | None:
    text = (raw or "").strip()
    if not text:
        return None

    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        pass

    left = text.find("(")
    right = text.rfind(")")
    if left == -1 or right == -1 or right <= left:
        return None

    inner = text[left + 1 : right].strip()
    if not inner:
        return None

    try:
        parsed = json.loads(inner)
    except json.JSONDecodeError:
        return None

    return parsed if isinstance(parsed, dict) else None


def fetch_user_online_info(user_id: str) -> Dict[str, Any]:
    normalized_id = normalize_user_id(user_id)
    return _request_json(
        url=f"{BASE_URL}/find",
        params={"user_account": normalized_id},
    )


def query_user_simple(user_id: str) -> Union[List[Dict[str, str]], Dict[str, Any]]:
    data = fetch_user_online_info(user_id)
    records = data.get("list")

    if data.get("result") != 1 or not isinstance(records, list) or len(records) == 0:
        return {
            "result": 0,
            "msg": data.get("msg", "获取用户在线信息数据为空！"),
        }

    simple_records: List[Dict[str, str]] = []
    for item in records:
        if not isinstance(item, dict):
            continue

        simple_records.append(
            {
                "ip": str(item.get("online_ip", "")),
                "mac": format_mac(str(item.get("online_mac", ""))),
                "time_long": f"{item.get('time_long', '')}分钟",
            }
        )

    if not simple_records:
        return {"result": 0, "msg": "获取用户在线信息数据为空！"}

    return simple_records


def unbind_mac(user_mac: str, user_ip: str) -> Dict[str, Any]:
    return _request_json(
        url=f"{BASE_URL}/unbind",
        params={
            "wlan_user_mac": (user_mac or "").replace(":", "").replace("-", "").lower(),
            "wlan_user_ip": user_ip,
        },
    )
