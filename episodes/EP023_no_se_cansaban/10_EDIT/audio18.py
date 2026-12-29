# -*- coding: utf-8 -*-
"""EP018 mix = audio17 with a new score plan"""
import audio8, audio12, audio17
audio8.SCORE.update({"P0": (88, "phrygian", 0.9, 0.4, 1.0, 69.3), "P1": (80, "dorian", 0.6, 0.8, 0.6, 73.4), "P2": (72, "aeolian", 0.6, 0.6, 0.8, 65.4), "P3": (104, "phrygian", 0.9, 0.6, 0.9, 73.4), "P4": (96, "dorian", 0.8, 0.7, 0.7, 69.3),
                     "P5": (84, "dorian", 0.7, 0.9, 0.6, 82.4), "P6": (76, "phrygian", 0.7, 0.4, 1.0, 65.4), "P7": (66, "aeolian", 0.6, 0.8, 0.9, 69.3), "P8": (90, "dorian", 0.6, 0.9, 0.5, 82.4), "P9": (92, "aeolian", 0.8, 0.8, 0.7, 73.4)})
build = audio12.build
