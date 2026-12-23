"""Finds where and when the mouse pointer rests in a screen recording.

Usage:  python tools/cursor_track.py <video> <start> <duration> [--fps 4] [--crop x,y,w,h]

The pointer is found as the only thing that differs from the median picture of the shown range, so the
range should be a part where the screen content is static (for example the scroll position of one view).
Pixels that differ in more than a third of the frames (a blinking text cursor) are ignored.
It prints one line per rest or move, with times in seconds of the video:

    102.25-103.50  move
    103.50-106.75  rest at x=117 y=132

Use the rest positions to align narration and highlights with the mouse: cut the recording so that a segment
starts shortly before the pointer arrives. Positions are relative to --crop if given.
Needs numpy.
"""
import argparse
import os
import subprocess

import numpy

from media import FFMPEG, video_size

DIFFERENCE_THRESHOLD = 60
MIN_POINTER_PIXELS = 5
SAME_POSITION_DISTANCE = 6
BLINKING_SHARE = 0.35


def read_frames(video, start, duration, fps, crop):
    width, height = (crop[2], crop[3]) if crop else video_size(video)
    filters = "fps=%g" % fps
    if crop:
        filters += ",crop=%d:%d:%d:%d" % (crop[2], crop[3], crop[0], crop[1])
    filters += ",format=gray"
    raw = subprocess.run([FFMPEG, "-v", "error", "-ss", str(start), "-t", str(duration), "-i", video,
                          "-vf", filters, "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    count = len(raw) // (width * height)
    return numpy.frombuffer(raw, numpy.uint8)[:count * width * height].reshape(count, height, width).astype(numpy.int16)


def pointer_positions(frames):
    background = numpy.median(frames, axis=0)
    differences = numpy.abs(frames - background) > DIFFERENCE_THRESHOLD
    differences &= differences.mean(axis=0) <= BLINKING_SHARE
    positions = []
    for difference in differences:
        ys, xs = numpy.nonzero(difference)
        positions.append(None if len(xs) < MIN_POINTER_PIXELS else (int(xs.mean()), int(ys.mean())))
    return positions


def same_place(first, second):
    return first is not None and second is not None and \
        abs(first[0] - second[0]) <= SAME_POSITION_DISTANCE and abs(first[1] - second[1]) <= SAME_POSITION_DISTANCE


def describe(positions, start, fps):
    index = 0
    while index < len(positions):
        end = index
        while end + 1 < len(positions) and same_place(positions[index], positions[end + 1]):
            end += 1
        begin_time = start + index / fps
        end_time = start + (end + 1) / fps
        if positions[index] is None:
            print("%.2f-%.2f  pointer not found" % (begin_time, end_time))
        elif end > index:
            print("%.2f-%.2f  rest at x=%d y=%d" % (begin_time, end_time, positions[index][0], positions[index][1]))
        else:
            print("%.2f-%.2f  move" % (begin_time, end_time))
        index = end + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("video")
    parser.add_argument("start", type=float)
    parser.add_argument("duration", type=float)
    parser.add_argument("--fps", type=float, default=4.0)
    parser.add_argument("--crop", help="x,y,w,h of the area to look at, for example the window on the left")
    args = parser.parse_args()
    crop = tuple(int(part) for part in args.crop.split(",")) if args.crop else None
    frames = read_frames(args.video, args.start, args.duration, args.fps, crop)
    describe(pointer_positions(frames), args.start, args.fps)


if __name__ == "__main__":
    main()
