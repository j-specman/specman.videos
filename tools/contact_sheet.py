"""Makes a contact sheet (one PNG with many frames and their timestamps) of a part of a video.

Usage:  python tools/contact_sheet.py <video> <start> <duration> [--every 2] [--columns 6]
                                      [--width 300] [--crop-left 0.5] [--out file.png]

The timestamps in the picture are seconds of the given video (hh:mm:ss.mmm), so they can be copied into an EDL
when the video is a recording, or into a remark when it is a finished clip.
--crop-left 0.5 keeps only the left half of every frame (useful when two windows are side by side).
The default output is work/sheets/<video>-<start>.png. Look at it with an image viewer or the Read tool.
"""
import argparse
import os
import subprocess

from media import FFMPEG, FONT


def sheet_filter(start, every, columns, rows, width, crop_left):
    filters = ["fps=1/%g" % every]
    if crop_left:
        filters.append("crop=iw*%g:ih:0:0" % crop_left)
    filters.append("scale=%d:-1" % width)
    filters.append("drawtext=fontfile='%s':text='%%{pts\\:hms\\:%g}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black"
                   % (FONT, start))
    filters.append("tile=%dx%d" % (columns, rows))
    return ",".join(filters)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video")
    parser.add_argument("start", type=float)
    parser.add_argument("duration", type=float)
    parser.add_argument("--every", type=float, default=2.0, help="seconds between two frames")
    parser.add_argument("--columns", type=int, default=6)
    parser.add_argument("--width", type=int, default=300, help="width of one frame in pixels")
    parser.add_argument("--crop-left", type=float, help="fraction of the width to keep from the left")
    parser.add_argument("--out")
    args = parser.parse_args()

    frames = int(args.duration / args.every) + 1
    rows = -(-frames // args.columns)
    out = args.out
    if not out:
        base = os.path.splitext(os.path.basename(args.video))[0]
        out = os.path.join("work", "sheets", "%s-%g.png" % (base, args.start))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", str(args.start), "-t", str(args.duration), "-i", args.video,
                    "-vf", sheet_filter(args.start, args.every, args.columns, rows, args.width, args.crop_left),
                    "-frames:v", "1", out], check=True)
    print(out)


if __name__ == "__main__":
    main()
