# -*- coding: utf-8 -*-
"""EP023 mix = audio22 with a new score plan"""
import audio8, audio12, audio22
audio8.SCORE.update({"P0": (96, "dorian", 0.9, 0.7, 0.9, 65.4), "P1": (92, "dorian", 0.8, 0.8, 0.8, 73.4), "P2": (104, "dorian", 0.9, 0.7, 0.8, 77.8), "P3": (100, "aeolian", 0.9, 0.8, 0.8, 69.3), "P4": (98, "dorian", 0.9, 0.7, 0.8, 61.7),
                     "P5": (84, "dorian", 0.6, 0.9, 0.6, 82.4), "P6": (112, "phrygian", 1.0, 0.6, 1.0, 65.4), "P7": (96, "aeolian", 0.9, 0.8, 0.8, 73.4), "P8": (72, "phrygian", 0.7, 0.9, 1.0, 58.3), "P9": (80, "aeolian", 0.7, 0.9, 0.8, 69.3)})
build = audio12.build
