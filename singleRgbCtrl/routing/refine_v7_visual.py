#!/usr/bin/env python3
"""Apply the routing changes selected from the region-by-region visual review."""

import argparse
from pathlib import Path

import pcbnew


def pt(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def add_track(board, net, layer, points, width):
    code = board.GetNetInfo().GetNetItem(net).GetNetCode()
    for start, end in zip(points, points[1:]):
        item = pcbnew.PCB_TRACK(board)
        item.SetStart(pt(*start))
        item.SetEnd(pt(*end))
        item.SetLayer(layer)
        item.SetWidth(pcbnew.FromMM(width))
        item.SetNetCode(code)
        board.Add(item)


def add_via(board, net, xy):
    code = board.GetNetInfo().GetNetItem(net).GetNetCode()
    via = pcbnew.PCB_VIA(board)
    via.SetPosition(pt(*xy))
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetWidth(pcbnew.FromMM(0.6))
    via.SetDrill(pcbnew.FromMM(0.3))
    via.SetNetCode(code)
    board.Add(via)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    board = pcbnew.LoadBoard(str(args.source.resolve()))

    # The autorouter joined the two +5 V islands with a 15.8 mm B.Cu run from
    # J3 to J2.  The F.Cu corridor beside C3 is crossed by GND and PWM_R, so a
    # local sub-4 mm B.Cu bridge is less disruptive than moving those nets.
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "/+5V"
                and item.GetLayer() == pcbnew.B_Cu):
            board.RemoveNative(item)
    add_track(board, "/+5V", pcbnew.F_Cu,
              [(15.275, 21.75), (15.75, 22.225)], 0.2)
    add_via(board, "/+5V", (15.75, 22.225))
    add_track(board, "/+5V", pcbnew.B_Cu,
              [(15.75, 22.225), (18.80, 20.275)], 0.3)
    add_via(board, "/+5V", (18.80, 20.275))

    # NRST needs to cross the +5 V barrier at both ends.  Replace the 14.1 mm
    # B.Cu slot with two short B.Cu bridges and a middle F.Cu corridor.
    for item in list(board.GetTracks()):
        if (not isinstance(item, pcbnew.PCB_VIA)
                and item.GetNetname() == "/NRST"
                and item.GetLayer() == pcbnew.B_Cu):
            board.RemoveNative(item)
    left_return = (19.80, 14.4406)
    right_drop = (25.80, 14.80)
    add_via(board, "/NRST", left_return)
    add_track(board, "/NRST", pcbnew.B_Cu,
              [(18.027, 14.4406), left_return], 0.2)
    add_track(board, "/NRST", pcbnew.F_Cu,
              [left_return, (20.50, 13.80), (25.20, 13.80), right_drop], 0.2)
    add_via(board, "/NRST", right_drop)
    add_track(board, "/NRST", pcbnew.B_Cu,
              [right_drop, (25.80, 16.74), (27.30, 16.74)], 0.2)

    # Place the decoupling returns just outside the capacitor bodies.  These
    # are local stitches into the continuous B.Cu GND plane.
    for pad_xy, via_xy in [
        ((13.725, 19.75), (12.90, 19.75)),
        ((1.725, 19.20), (0.90, 19.20)),
    ]:
        add_track(board, "/GND", pcbnew.F_Cu, [pad_xy, via_xy], 0.2)
        add_via(board, "/GND", via_xy)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pcbnew.SaveBoard(str(args.output.resolve()), board)


if __name__ == "__main__":
    main()
