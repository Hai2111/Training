"""Trợ giúp VIẾT plan.json bằng Python: gõ ít hơn, vẫn là layout viết tay.

    from refkit.author import Design
    d = Design("T10", 12.5, 7.2, "vì sao chọn kích thước này")
    d.at("U1", 8.0, 3.5, 0, "vì sao đặt ở đây")
    d.r("+5V", "J1.1", "C1.1", "U1.1", w=0.5, why="vì sao đi như vậy")
    d.gv("C1.2", "s 1.05")                      # via GND cách tâm pad 1.05 mm về phía nam, KHÔNG có track: pad nối với via qua zone
    d.zone()                                    # GND hai lớp
    d.save()                                    # ghi refdesigns/T10_<tên>/plan.json

Lớp này không tính toán hình học nào: nó chỉ gom những gì người viết đã quyết định thành
đúng cấu trúc mà refkit/plan.py biên dịch. Các "khối" (hàm nhận Design và một gốc toạ độ)
là hình học đã viết tay một lần, đã qua DRC ở một thiết kế tham chiếu, rồi dùng lại.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZONE_WHY = ("GND đổ cả hai lớp (5/9 board 2 lớp tham chiếu làm vậy, 2/9 chỉ đổ B.Cu); B.Cu dành cho mặt hồi. "
            "Nối đặc để pad nhỏ không bị thermal thiếu nan. Pad GND không đi dây: mỗi pad nối qua vùng đổ đồng F.Cu tới một via đặt ngay cạnh nó.")
VIA_WHY = "Via GND ngay cạnh pad, không track: pad nối với via qua vùng đổ đồng F.Cu, via xuống mặt hồi B.Cu."


def r3(value):
    return round(float(value), 4)


class Design:
    def __init__(self, topology_id, width, height, why=""):
        with open(os.path.join(ROOT, "dataset", "topologies.json"), encoding="utf-8") as handle:
            self.topology = next(item for item in json.load(handle)["topologies"] if item["id"] == topology_id)
        self.id, self.name = topology_id, self.topology["name"]
        self.board = {"w": width, "h": height, "why": why}
        self.placement, self.routes, self.zones = {}, [], []
        self.accepted, self.unverified, self.rules = [], [], {}

    def at(self, ref, x, y, rot=0, why=""):
        self.placement[ref] = {"at": [r3(x), r3(y)], "rot": rot, "why": why}
        return self

    def r(self, net, *path, w=0.25, why="", layer="F.Cu"):
        tokens = [[r3(token[0]), r3(token[1])] if isinstance(token, (list, tuple)) else token for token in path]
        self.routes.append({"net": net, "layer": layer, "width": w, "path": tokens, "why": why})
        return self

    def pair(self, net_p, net_n, start_p, start_n, *path, tail_p=(), tail_n=(), w=0.25, gap=0.25, why="", layer="F.Cu"):
        """Cặp vi sai: một đường tâm đi từ trung điểm của hai điểm đầu; hai track song song khe `gap`, rồi mỗi net tự đi nốt đoạn `tail` tới pad của nó."""
        clean = lambda tokens: [[r3(token[0]), r3(token[1])] if isinstance(token, (list, tuple)) else token for token in tokens]
        self.routes.append({"pair": [net_p, net_n], "layer": layer, "width": w, "gap": gap, "from": clean([start_p, start_n]), "path": clean(path),
                            "tails": [clean(tail_p), clean(tail_n)], "why": why})
        return self

    def gv(self, *path, why=VIA_WHY, net="GND"):
        """Via nối đất đặt cạnh pad, không có track. `path` chỉ là lời chỉ chỗ (pad, rồi các bước đi như một tuyến): via nằm ở điểm cuối."""
        tokens = [[r3(token[0]), r3(token[1])] if isinstance(token, (list, tuple)) else token for token in path]
        self.routes.append({"net": net, "via_at": tokens, "why": why})
        return self

    def zone(self, layers=("F.Cu", "B.Cu"), solid=True, rect=None, why=ZONE_WHY, net="GND"):
        entry = {"net": net, "layers": list(layers), "solid": solid, "why": why}
        if rect:
            entry["rect"] = [r3(value) for value in rect]
        self.zones.append(entry)
        return self

    def accept(self, text):
        self.accepted.append(text)
        return self

    def unverify(self, text):
        self.unverified.append(text)
        return self

    def folder(self):
        return os.path.join(ROOT, "refdesigns", f"{self.id}_{self.name}")

    def plan(self):
        missing = [part["ref"] for part in self.topology["parts"] if part["ref"] not in self.placement]
        if missing:
            raise ValueError(f"{self.id}: chưa đặt {missing}")
        out = {"topology": self.id, "board": self.board, "placement": self.placement, "zones": self.zones, "routes": self.routes}
        if self.rules:
            out["rules"] = self.rules
        if self.accepted:
            out["accepted"] = self.accepted
        if self.unverified:
            out["unverified"] = self.unverified
        return out

    def save(self):
        os.makedirs(self.folder(), exist_ok=True)
        path = os.path.join(self.folder(), "plan.json")
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(self.plan(), indent=1, ensure_ascii=False) + "\n")
        return path
