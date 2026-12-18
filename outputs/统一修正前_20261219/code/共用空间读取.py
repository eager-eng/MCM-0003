"""读取表 12 和表 13。连接与区域各自按 ID 索引，允许两表使用相同编号。"""
import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "outputs/五问共用准备"


def _index(path):
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row["ID"]
            if not key or key in records:
                raise ValueError(f"{path.name} 的 ID 为空或重复：{key!r}")
            records[key] = row
    return records


def load_space(directory=DATA):
    """依次返回区域字典、连接字典。平行门洞按各自的连接 ID 保留。"""
    directory = Path(directory)
    zones = _index(directory / "13_区域字典.csv")
    links = _index(directory / "12_空间连接.csv")
    for key, link in links.items():
        for field in ("起区", "终区"):
            if link[field] not in zones:
                raise ValueError(f"连接 {key} 的{field}未登记：{link[field]}")
    return zones, links
