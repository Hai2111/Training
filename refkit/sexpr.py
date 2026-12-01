"""Đọc S-expression của KiCad (.kicad_pcb, .kicad_mod) bằng Python thuần.

Không dùng regex trên cả file: mỗi nút là list Python, phần tử đầu là tên nút.
Chuỗi trong ngoặc kép trả về kiểu Str (lớp con của str) để phân biệt với từ khoá.
"""
import re

_TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|([()])|([^\s()"]+)')


class Str(str):
    """Chuỗi có ngoặc kép trong file nguồn."""


def parse(text):
    stack = [[]]
    for match in _TOKEN.finditer(text):
        quoted, paren, atom = match.groups()
        if paren == "(":
            node = []
            stack[-1].append(node)
            stack.append(node)
        elif paren == ")":
            stack.pop()
            if not stack:
                raise ValueError("thừa dấu ) trong S-expression")
        elif quoted is not None:
            stack[-1].append(Str(quoted.replace('\\"', '"').replace("\\\\", "\\")))
        else:
            stack[-1].append(atom)
    if len(stack) != 1:
        raise ValueError("thiếu dấu ) trong S-expression")
    if len(stack[0]) != 1:
        raise ValueError("file phải có đúng một nút gốc")
    return stack[0][0]


def load(path):
    with open(path, encoding="utf-8") as handle:
        return parse(handle.read())


def children(node, name):
    return [item for item in node if isinstance(item, list) and item and item[0] == name]


def child(node, name):
    for item in node:
        if isinstance(item, list) and item and item[0] == name:
            return item
    return None


def value(node, name, index=1, default=None):
    found = child(node, name)
    if found is None or len(found) <= index:
        return default
    return found[index]


def numbers(node, name):
    found = child(node, name)
    if found is None:
        return []
    out = []
    for item in found[1:]:
        try:
            out.append(float(item))
        except (TypeError, ValueError):
            break
    return out


def dump(node, indent=0):
    """Ghi lại cây thành văn bản S-expression mà KiCad đọc được (chuỗi Str được đặt trong ngoặc kép)."""
    def atom(item):
        if isinstance(item, Str):
            return '"' + item.replace("\\", "\\\\").replace('"', '\\"') + '"'
        return str(item)

    if not isinstance(node, list):
        return atom(node)
    if all(not isinstance(item, list) for item in node):
        return "(" + " ".join(atom(item) for item in node) + ")"
    pad = "\t" * (indent + 1)
    out = []
    first_list = next(index for index, item in enumerate(node) if isinstance(item, list))
    out.append("(" + " ".join(atom(item) for item in node[:first_list]))
    for item in node[first_list:]:
        out.append(pad + dump(item, indent + 1))
    out.append("\t" * indent + ")")
    return "\n".join(out)


def save(tree, path):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(dump(tree) + "\n")
