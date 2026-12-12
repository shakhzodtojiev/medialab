"""The one bridge from Python to Remotion: every picture of Medialab is rendered here.

    bridge     stage assets into studio/public, render stills and videos, encode JPEG covers
    covers     cover of a dubbed video in its own orientation (Still "DubCover")
    subtitles  subtitle plates as transparent PNGs (Still "SubtitleCard")

DocFilm (src/films/docfilm.py) and MedKit (src/films/remotion_medkit.py) drive their own
compositions; Python never draws a frame.
"""
