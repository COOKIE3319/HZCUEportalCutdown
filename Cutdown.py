from __future__ import annotations

from typing import Dict, List

from eportal_client import fetch_user_online_info, format_mac, normalize_user_id, unbind_mac


def _print_user_table(user_id: str, rows: List[Dict[str, str]]) -> None:
    print(f"-------------------- {user_id} ---------------------")
    account = rows[0].get("user_account", "") if rows else ""
    print(f"宽带账号：{account}")
    print(f"{'序号':<4}  {'IP地址':<15}  {'MAC地址':<17}  {'在线时长'}")

    for idx, row in enumerate(rows, start=1):
        print(f"{idx:<4}  {row['ip']:<15}  {row['mac']:<17}  {row['time_long']}")

    print("---------------------------------------------------")


def _parse_selected_indexes(raw_text: str, max_index: int) -> List[int]:
    indexes: List[int] = []
    for token in raw_text.strip().split():
        if not token.isdigit():
            continue
        value = int(token)
        if 1 <= value <= max_index and value not in indexes:
            indexes.append(value)
    return indexes


def main() -> int:
    user_id = input("请输入用户ID:").strip()
    if not user_id:
        print("用户ID不能为空。")
        return 1

    data = fetch_user_online_info(normalize_user_id(user_id))
    rows = data.get("list")

    if data.get("result") != 1 or not isinstance(rows, list) or len(rows) == 0:
        print(data.get("msg", "获取用户在线信息数据为空！"))
        return 0

    table_rows: List[Dict[str, str]] = []
    for item in rows:
        if not isinstance(item, dict):
            continue
        table_rows.append(
            {
                "ip": str(item.get("online_ip", "")),
                "mac": format_mac(str(item.get("online_mac", ""))),
                "raw_mac": str(item.get("online_mac", "")),
                "time_long": f"{item.get('time_long', '')}分钟",
                "user_account": str(item.get("user_account", "")),
            }
        )

    if not table_rows:
        print("获取用户在线信息数据为空！")
        return 0

    _print_user_table(user_id, table_rows)
    selected = input("输入序号(可多选，空格分割):").strip()
    selected_indexes = _parse_selected_indexes(selected, len(table_rows))

    if not selected_indexes:
        print("未选择有效序号。")
        return 1

    print("------------- INFO --------------")
    for idx in selected_indexes:
        row = table_rows[idx - 1]
        response = unbind_mac(row["raw_mac"], row["ip"])
        if response.get("result") == 1:
            print(f"已经解绑IP地址为{row['ip']}的设备Mac。")
        else:
            msg = response.get("msg", "解绑失败")
            print(f"解绑IP地址为{row['ip']}的设备Mac失败：{msg}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
