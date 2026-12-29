# -*- coding: utf-8 -*-
"""EP021 mix = audio20 with a new score plan"""
import audio8, audio12, audio20
audio8.SCORE.update({"P0": (96, "phrygian", 1.0, 0.6, 1.0, 65.4), "P1": (84, "dorian", 0.9, 0.7, 0.8, 73.4), "P2": (76, "aeolian", 0.5, 0.9, 0.6, 82.4), "P3": (88, "phrygian", 0.7, 0.7, 0.8, 69.3), "P4": (112, "phrygian", 1.0, 0.5, 1.0, 61.7),
                     "P5": (100, "phrygian", 0.9, 0.7, 0.9, 73.4), "P6": (80, "dorian", 0.7, 0.8, 0.8, 69.3), "P7": (104, "aeolian", 1.0, 0.7, 0.9, 65.4), "P8": (74, "dorian", 0.5, 0.9, 0.6, 77.8), "P9": (90, "aeolian", 0.9, 0.8, 0.9, 65.4)})
build = audio12.build
