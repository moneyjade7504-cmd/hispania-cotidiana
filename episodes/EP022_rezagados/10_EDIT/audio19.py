# -*- coding: utf-8 -*-
"""EP019 mix = audio18 with a new score plan"""
import audio8, audio12, audio18
audio8.SCORE.update({"P0": (80, "phrygian", 0.8, 0.6, 1.0, 65.4), "P1": (88, "dorian", 0.7, 0.6, 0.7, 73.4), "P2": (100, "phrygian", 0.9, 0.6, 0.8, 69.3), "P3": (84, "aeolian", 0.7, 0.8, 0.8, 73.4), "P4": (68, "phrygian", 0.5, 0.8, 1.0, 61.7),
                     "P5": (76, "aeolian", 0.8, 0.8, 0.9, 65.4), "P6": (84, "dorian", 0.6, 0.9, 0.6, 82.4), "P7": (96, "phrygian", 0.9, 0.6, 0.9, 69.3), "P8": (72, "aeolian", 0.7, 0.8, 0.8, 73.4), "P9": (92, "dorian", 0.7, 0.9, 0.6, 82.4)})
build = audio12.build
