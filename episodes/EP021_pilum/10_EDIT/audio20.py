# -*- coding: utf-8 -*-
"""EP020 mix = audio19 with a new score plan"""
import audio8, audio12, audio19
audio8.SCORE.update({"P0": (76, "phrygian", 0.8, 0.6, 1.0, 65.4), "P1": (88, "dorian", 0.7, 0.7, 0.7, 73.4), "P2": (80, "aeolian", 0.7, 0.8, 0.8, 69.3), "P3": (104, "phrygian", 1.0, 0.6, 0.9, 65.4), "P4": (92, "dorian", 0.8, 0.8, 0.7, 73.4),
                     "P5": (88, "dorian", 0.6, 0.9, 0.6, 82.4), "P6": (66, "aeolian", 0.5, 0.8, 0.9, 61.7), "P7": (100, "phrygian", 0.9, 0.6, 0.8, 69.3), "P8": (72, "phrygian", 0.8, 0.8, 1.0, 61.7), "P9": (84, "aeolian", 0.7, 0.9, 0.7, 73.4)})
build = audio12.build
