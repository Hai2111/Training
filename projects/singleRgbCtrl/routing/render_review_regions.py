#!/usr/bin/env python3
"""Render PCB review crops with copper, footprint bodies, refs and net labels."""

import argparse
from pathlib import Path

import pcbnew
from PIL import Image, ImageDraw, ImageFont


COLORS = {
    "background": (248, 248, 244, 255),
    "board": (255, 255, 255, 255),
    "edge": (15, 15, 15, 255),
    "front": (210, 35, 35, 230),
    "back": (30, 90, 205, 160),
    "pad": (230, 174, 35, 245),
    "via": (120, 60, 160, 245),
    "body_fill": (60, 170, 95, 35),
    "body_edge": (30, 125, 65, 220),
    "ref": (10, 10, 10, 255),
    "value": (80, 80, 80, 255),
}


def mm(value):
    return pcbnew.ToMM(value)


def box_mm(box):
    return (mm(box.GetX()), mm(box.GetY()), mm(box.GetRight()), mm(box.GetBottom()))


def union_box(boxes):
    if not boxes:
        return None
    return (
        min(b[0] for b in boxes), min(b[1] for b in boxes),
        max(b[2] for b in boxes), max(b[3] for b in boxes),
    )


class Renderer:
    def __init__(self, board, crop, scale=115):
        self.board = board
        self.crop = crop
        self.scale = scale
        x0, y0, x1, y1 = crop
        self.header = 34
        self.footer = 26
        self.image = Image.new("RGBA", (round((x1-x0)*scale), round((y1-y0)*scale)+self.header+self.footer), COLORS["background"])
        self.draw = ImageDraw.Draw(self.image, "RGBA")
        font_path = Path("C:/Windows/Fonts/arial.ttf")
        bold_path = Path("C:/Windows/Fonts/arialbd.ttf")
        self.font = ImageFont.truetype(str(font_path), 14)
        self.font_small = ImageFont.truetype(str(font_path), 11)
        self.font_bold = ImageFont.truetype(str(bold_path), 17)

    def point(self, vector):
        x0, y0, _, _ = self.crop
        return ((mm(vector.x)-x0)*self.scale, (mm(vector.y)-y0)*self.scale+self.header)

    def xy(self, x, y):
        x0, y0, _, _ = self.crop
        return ((x-x0)*self.scale, (y-y0)*self.scale+self.header)

    def rect(self, box):
        return (*self.xy(box[0], box[1]), *self.xy(box[2], box[3]))

    def label(self, xy, text, font, color, anchor="mm"):
        self.draw.text(xy, text, font=font, fill=color, anchor=anchor,
                       stroke_width=3, stroke_fill=(255, 255, 255, 235))

    def render(self, title, output):
        x0, y0, x1, y1 = self.crop
        self.draw.rectangle(self.rect((x0, y0, x1, y1)), fill=COLORS["board"])

        # Bottom copper is deliberately visible below front copper.
        for track in self.board.GetTracks():
            if isinstance(track, pcbnew.PCB_VIA) or track.GetLayer() != pcbnew.B_Cu:
                continue
            self.draw.line((self.point(track.GetStart()), self.point(track.GetEnd())),
                           fill=COLORS["back"], width=max(2, round(mm(track.GetWidth())*self.scale)))

        # Footprint physical envelope from F.Fab graphics; pads are the fallback.
        bodies = []
        for fp in self.board.GetFootprints():
            fab_boxes = [box_mm(item.GetBoundingBox()) for item in fp.GraphicalItems()
                         if item.GetLayer() == pcbnew.F_Fab and not isinstance(item, pcbnew.PCB_TEXT)]
            pad_boxes = [box_mm(pad.GetBoundingBox()) for pad in fp.Pads()]
            body = union_box(fab_boxes) or union_box(pad_boxes)
            if body:
                bodies.append((fp, body))
                self.draw.rectangle(self.rect(body), fill=COLORS["body_fill"],
                                    outline=COLORS["body_edge"], width=2)

        for fp in self.board.GetFootprints():
            for pad in fp.Pads():
                b = box_mm(pad.GetBoundingBox())
                self.draw.rounded_rectangle(self.rect(b), radius=3, fill=COLORS["pad"],
                                            outline=(80, 55, 0, 255), width=1)
                self.label(self.point(pad.GetPosition()), str(pad.GetNumber()), self.font_small,
                           (20, 20, 20, 255))

        for track in self.board.GetTracks():
            if isinstance(track, pcbnew.PCB_VIA):
                x, y = self.point(track.GetPosition())
                radius = mm(track.GetWidth(pcbnew.F_Cu))*self.scale/2
                self.draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=COLORS["via"],
                                  outline=(45, 20, 65, 255), width=2)
            elif track.GetLayer() == pcbnew.F_Cu:
                self.draw.line((self.point(track.GetStart()), self.point(track.GetEnd())),
                               fill=COLORS["front"], width=max(2, round(mm(track.GetWidth())*self.scale)))

        # Put one net name on the longest visible segment of each layer/net.
        best = {}
        for track in self.board.GetTracks():
            if isinstance(track, pcbnew.PCB_VIA) or track.GetLayer() not in (pcbnew.F_Cu, pcbnew.B_Cu):
                continue
            sx, sy = self.point(track.GetStart()); ex, ey = self.point(track.GetEnd())
            midpoint = ((sx+ex)/2, (sy+ey)/2)
            if not (0 <= midpoint[0] <= self.image.width and self.header <= midpoint[1] <= self.image.height-self.footer):
                continue
            length = mm(track.GetLength())
            key = (track.GetLayer(), track.GetNetname())
            if key not in best or length > best[key][0]:
                best[key] = (length, midpoint)
        for (layer, net), (_, midpoint) in best.items():
            color = (145, 10, 10, 255) if layer == pcbnew.F_Cu else (10, 45, 145, 255)
            self.label(midpoint, net, self.font_small, color)

        for fp, body in bodies:
            center = self.xy((body[0]+body[2])/2, body[1]-0.15)
            self.label(center, fp.GetReference(), self.font_bold, COLORS["ref"], anchor="ms")
            value_center = self.xy((body[0]+body[2])/2, body[3]+0.1)
            self.label(value_center, fp.GetValue(), self.font_small, COLORS["value"], anchor="mt")

        # Crop title and visual legend.
        self.label((12, 10), title, self.font_bold, (0, 0, 0, 255), anchor="la")
        legend = "F.Cu đỏ | B.Cu xanh | pad vàng | via tím | khung xanh = thân F.Fab"
        self.label((12, self.image.height-7), legend, self.font_small, (25, 25, 25, 255), anchor="ld")
        output.parent.mkdir(parents=True, exist_ok=True)
        self.image.convert("RGB").save(output, quality=95)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    board = pcbnew.LoadBoard(str(args.board))
    regions = [
        ("01_usb_power.png", "Vùng 1 — USB-C, bảo vệ và nguồn vào", (13.5, 2.0, 28.5, 13.0)),
        ("02_uart_mcu.png", "Vùng 2 — UART, MCU và decoupling", (1.5, 11.5, 28.5, 22.5)),
        ("03_led_mosfet.png", "Vùng 3 — LED, MOSFET và gate", (2.0, 20.0, 29.0, 30.0)),
        ("00_full_board.png", "Toàn bo — bản đồ định hướng", (1.5, 2.0, 29.0, 30.0)),
        ("04_focus_R2.png", "Cận cảnh R2 — /+5V xuyên thân", (14.5, 8.5, 18.5, 13.0)),
        ("05_focus_C2.png", "Cận cảnh C2 — /UART_TX xuyên thân", (13.5, 13.0, 17.5, 17.5)),
        ("06_focus_C4.png", "Cận cảnh C4 — /UART_RX xuyên thân", (13.5, 17.5, 17.5, 22.0)),
        ("07_focus_R4.png", "Cận cảnh R4 — /PWM_G xuyên thân", (21.0, 20.5, 25.5, 25.0)),
        ("08_focus_R6.png", "Cận cảnh R6 — /UART_RX xuyên thân", (9.0, 19.25, 13.5, 23.75)),
        ("09_focus_R8.png", "Cận cảnh R8 — /PWM_G xuyên thân", (2.75, 24.75, 7.25, 29.25)),
    ]
    for filename, title, crop in regions:
        Renderer(board, crop).render(title, args.output / filename)


if __name__ == "__main__":
    main()
