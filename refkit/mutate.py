#!/usr/bin/env python3
"""Tạo board HỎNG CÓ CHỦ Ý từ một board đúng: đề bài L4 (tự sửa) và phép thử cho chính bộ chấm.

    python -m refkit.mutate --pcb refdesigns/T10_ldo_ap2112k/board.kicad_pcb --kind far_satellite --ref C1 --out broken.kicad_pcb
    python -m refkit.mutate --list

Chỉ sửa văn bản S-expression (Python thuần). Board hỏng mở được bằng KiCad; zone fill và DRC
cũ không còn đúng với nó, và đó cũng là một phần của bài: phải fill và chạy DRC lại.
"""
import argparse
import os
import sys

if __package__ in (None, ""):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from refkit import sexpr


def _footprint(tree, ref):
    for node in sexpr.children(tree, "footprint"):
        for prop in sexpr.children(node, "property"):
            if prop[1] == "Reference" and prop[2] == ref:
                return node
    raise SystemExit(f"không có footprint {ref}")


def _net_name(node):
    net = sexpr.child(node, "net")
    return None if net is None else str(net[-1])


def far_satellite(tree, ref, distance=6.0, **_):
    """Dời linh kiện ra xa `distance` mm theo trục X: vệ tinh rời pad đích, track cũ hở đầu."""
    at = sexpr.child(_footprint(tree, ref), "at")
    at[1] = f"{float(at[1]) + distance:g}"


def flipped_satellite(tree, ref, **_):
    """Xoay linh kiện 180° tại chỗ: pad cùng net quay ra xa pad đích."""
    node = _footprint(tree, ref)
    for at in [sexpr.child(node, "at")] + [sexpr.child(pad, "at") for pad in sexpr.children(node, "pad")]:
        angle = (float(at[3]) if len(at) > 3 else 0.0) + 180.0       # toạ độ pad nằm trong hệ footprint nên giữ nguyên; góc pad trong file là góc tuyệt đối
        del at[3:]
        at.append(f"{angle % 360:g}")


def overlap(tree, ref, onto=None, **_):
    """Đặt linh kiện `ref` chồng lên linh kiện `onto`."""
    target = sexpr.child(_footprint(tree, onto), "at")
    at = sexpr.child(_footprint(tree, ref), "at")
    at[1], at[2] = target[1], target[2]


def drop_net_tracks(tree, net, **_):
    """Xoá mọi track và via của một net: net đó thành chưa đi dây."""
    tree[:] = [node for node in tree if not (isinstance(node, list) and node and node[0] in ("segment", "via", "arc") and _net_name(node) == net)]


def thin_track(tree, net, width=0.12, **_):
    """Thu mọi track của một net xuống dưới bề rộng tối thiểu."""
    for node in sexpr.children(tree, "segment"):
        if _net_name(node) == net:
            sexpr.child(node, "width")[1] = f"{width:g}"


def swap_pad_nets(tree, ref, **_):
    """Đổi net giữa hai pad đầu tiên của một linh kiện: netlist không còn khớp topology."""
    pads = [pad for pad in sexpr.children(_footprint(tree, ref), "pad") if sexpr.child(pad, "net") is not None][:2]
    if len(pads) < 2:
        raise SystemExit(f"{ref} không đủ hai pad có net")
    first, second = sexpr.child(pads[0], "net"), sexpr.child(pads[1], "net")
    first[1:], second[1:] = second[1:], first[1:]


def remove_part(tree, ref, **_):
    """Xoá hẳn một linh kiện."""
    tree.remove(_footprint(tree, ref))


def remove_zones(tree, **_):
    """Xoá mọi zone: mất mặt GND."""
    tree[:] = [node for node in tree if not (isinstance(node, list) and node and node[0] == "zone")]


def skew_vertex(tree, net, dx=0.15, dy=0.1, **_):
    """Dời một điểm gập của net đi (dx, dy) mm: hai đoạn gặp nhau ở đó vẫn nối liền nhưng lệch khỏi bội số 45°."""
    ends = {}
    for node in sexpr.children(tree, "segment"):
        if _net_name(node) != net:
            continue
        for name in ("start", "end"):
            point = sexpr.child(node, name)
            ends.setdefault((point[1], point[2]), []).append(point)
    shared = next((points for points in ends.values() if len(points) == 2), None)
    if shared is None:
        raise SystemExit(f"net {net} không có điểm gập nào chung cho đúng hai đoạn")
    for point in shared:
        point[1], point[2] = f"{float(point[1]) + dx:g}", f"{float(point[2]) + dy:g}"


KINDS = {function.__name__: function for function in
         (far_satellite, flipped_satellite, overlap, drop_net_tracks, thin_track, swap_pad_nets, remove_part, remove_zones, skew_vertex)}


def mutate(source, destination, kind, **arguments):
    tree = sexpr.load(source)
    KINDS[kind](tree, **arguments)
    sexpr.save(tree, destination)
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--pcb")
    parser.add_argument("--out")
    parser.add_argument("--kind", choices=sorted(KINDS))
    parser.add_argument("--ref")
    parser.add_argument("--onto")
    parser.add_argument("--net")
    args = parser.parse_args()
    if args.list or not args.kind:
        for name, function in KINDS.items():
            print(f"{name:18} {function.__doc__}")
        return
    if os.path.abspath(args.pcb) == os.path.abspath(args.out):
        raise SystemExit("không ghi đè board gốc: chọn --out khác")
    options = {key: value for key, value in (("ref", args.ref), ("onto", args.onto), ("net", args.net)) if value}
    print(mutate(args.pcb, args.out, args.kind, **options))


if __name__ == "__main__":
    main()
