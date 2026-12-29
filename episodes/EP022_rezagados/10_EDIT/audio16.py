# -*- coding: utf-8 -*-
"""EP016 mix = audio15 with a new score plan"""
import audio8, audio12, audio15
audio8.SCORE.update({"P0": (96, "phrygian", 0.9, 0.5, 0.9, 73.4), "P1": (92, "dorian", 0.7, 0.8, 0.6, 73.4), "P2": (104, "dorian", 0.9, 0.7, 0.6, 69.3), "P3": (100, "phrygian", 0.9, 0.6, 0.8, 73.4), "P4": (72, "aeolian", 0.4, 0.7, 1.0, 65.4),
                     "P5": (84, "phrygian", 0.7, 0.4, 1.0, 69.3), "P6": (96, "dorian", 0.7, 0.9, 0.6, 82.4), "P7": (76, "aeolian", 0.5, 0.7, 0.9, 65.4), "P8": (90, "dorian", 0.7, 0.8, 0.7, 73.4)})
build = audio12.build
