"""Shared helpers for build.py and the tools: finding ffmpeg and reading media properties."""
import glob
import os
import shutil
import subprocess
import sys

FONT = "C\\:/Windows/Fonts/arial.ttf"
FONT_BOLD = "C\\:/Windows/Fonts/arialbd.ttf"


def find_tool(name):
    found = shutil.which(name)
    if found:
        return found
    pattern = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "*", "bin", name + ".exe")
    matches = glob.glob(pattern)
    if not matches:
        sys.exit(name + " not found")
    return matches[0]


FFMPEG = find_tool("ffmpeg")
FFPROBE = find_tool("ffprobe")


def video_size(path):
    output = subprocess.run(
        [FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout
    width, height = output.strip().split(",")
    return int(width), int(height)


def media_duration(path):
    output = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path],
        capture_output=True, text=True, check=True).stdout
    return float(output)
