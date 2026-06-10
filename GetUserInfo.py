from __future__ import annotations

import sys
from typing import Any, Dict, List, Union

from eportal_client import fetch_user_online_info, format_mac


def query_user_online(user_id: str) -> Union[List[Dict[str, str]], Dict[str, Any]]:
    data = fetch_user_online_info(user_id)
    records = data.get("list")

    if data.get("result") != 1 or not isinstance(records, list) or len(records) == 0:
        return {
            "result": 0,
            "msg": data.get("msg", "获取用户在线信息数据为空！"),
        }

    output: List[Dict[str, str]] = []
    for item in records:
        if not isinstance(item, dict):
            continue
        output.append(
            {
                "ip": str(item.get("online_ip", "")),
                "mac": format_mac(str(item.get("online_mac", ""))),
                "time_long": f"{item.get('time_long', '')}分钟",
                "user_account": str(item.get("user_account", "")),
            }
        )

    if not output:
        return {"result": 0, "msg": "获取用户在线信息数据为空！"}

    return output


def print_user_result(user_id: str) -> None:
    result = query_user_online(user_id)
    print(f"------------------ {user_id} ------------------")

    if isinstance(result, dict):
        print(result.get("msg", "获取用户在线信息数据为空！"))
        return

    account = result[0].get("user_account", "") if result else ""
    print(f"宽带账号：{account}")
    print(f"{'IP地址':<15}  {'MAC地址':<17}  {'在线时长'}")

    for item in result:
        print(f"{item['ip']:<15}  {item['mac']:<17}  {item['time_long']}")


def main() -> int:
    if len(sys.argv) >= 2:
        user_ids = [arg.strip() for arg in sys.argv[1:] if arg.strip()]
    else:
        raw = input("请输入用户ID(可多个，空格分割):").strip()
        user_ids = [token.strip() for token in raw.split() if token.strip()]

    if not user_ids:
        print("未输入有效用户ID。")
        return 1

    for uid in user_ids:
        print_user_result(uid)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
