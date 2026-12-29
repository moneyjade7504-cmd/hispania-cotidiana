# -*- coding: utf-8 -*-
"""EP022 mix = audio21 with a new score plan"""
import audio8, audio12, audio21
audio8.SCORE.update({"P0": (92, "phrygian", 0.9, 0.7, 0.9, 65.4), "P1": (100, "dorian", 0.9, 0.7, 0.8, 73.4), "P2": (96, "dorian", 0.8, 0.8, 0.8, 82.4), "P3": (84, "phrygian", 0.8, 0.7, 0.9, 61.7), "P4": (88, "dorian", 0.6, 0.9, 0.6, 77.8),
                     "P5": (96, "aeolian", 0.8, 0.8, 0.8, 69.3), "P6": (72, "phrygian", 0.7, 0.9, 1.0, 61.7), "P7": (110, "phrygian", 1.0, 0.6, 1.0, 65.4), "P8": (80, "phrygian", 0.9, 0.9, 1.0, 58.3), "P9": (76, "aeolian", 0.7, 0.9, 0.9, 69.3)})
build = audio12.build
