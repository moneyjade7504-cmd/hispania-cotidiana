# -*- coding: utf-8 -*-
"""EP017 mix = audio15 with a new score plan"""
import audio8, audio12, audio15
audio8.SCORE.update({"P0": (100, "phrygian", 0.9, 0.5, 0.9, 73.4), "P1": (88, "dorian", 0.6, 0.8, 0.6, 73.4), "P2": (80, "dorian", 0.5, 0.8, 0.6, 69.3), "P3": (92, "aeolian", 0.7, 0.6, 0.7, 65.4), "P4": (104, "phrygian", 0.9, 0.5, 0.9, 73.4),
                     "P5": (72, "phrygian", 0.6, 0.4, 1.0, 65.4), "P6": (108, "phrygian", 0.9, 0.6, 0.8, 69.3), "P7": (90, "dorian", 0.7, 0.9, 0.6, 82.4), "P8": (84, "dorian", 0.6, 0.8, 0.7, 73.4)})
build = audio12.build
