import ctypes
import json
import os
import random
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webview

APP_DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "OW2_Utility")
os.makedirs(APP_DATA_DIR, exist_ok=True)
CONFIG_FILE = os.path.join(APP_DATA_DIR, "ow_companion_config.json")
ERROR_LOG_FILE = os.path.join(APP_DATA_DIR, "error.log")

HEROES = {
    "Tank": [
        "D.Mon", "D.Va", "Domina", "Doomfist", "Hazard", "Junker Queen",
        "Mauga", "Orisa", "Ramattra", "Reinhardt", "Roadhog", "Sigma",
        "Winston", "Wrecking Ball", "Zarya"
    ],
    "DPS": [
        "Anran", "Ashe", "Bastion", "Cassidy", "Echo", "Emre", "Freja",
        "Genji", "Hanzo", "Hudson", "Junkrat", "Mei", "Pharah", "Reaper",
        "Shion", "Sierra", "Sojourn", "Soldier: 76", "Sombra", "Symmetra",
        "Torbjörn", "Tracer", "Vendetta", "Venture", "Widowmaker"
    ],
    "Support": [
        "Ana", "Baptiste", "Brigitte", "Doctrine", "Illari", "Jetpack Cat",
        "Juno", "Kiriko", "Lifeweaver", "Lúcio", "Mercy", "Mizuki",
        "Moira", "Wuyang", "Zenyatta"
    ],
}

HERO_TAGS = {
    "D.Mon": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "D.Va": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Domina": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Doomfist": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 3},
    "Hazard": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 3},
    "Junker Queen": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Mauga": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": True, "cc": True, "mobility": 2},
    "Orisa": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Ramattra": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Reinhardt": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Roadhog": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Sigma": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Winston": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Wrecking Ball": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": True, "cc": True, "mobility": 3},
    "Zarya": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Anran": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Ashe": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": True, "mobility": 2},
    "Bastion": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 1},
    "Cassidy": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": True, "cc": True, "mobility": 1},
    "Echo": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Emre": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 2},
    "Freja": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 2},
    "Genji": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Hanzo": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 2},
    "Hudson": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 1},
    "Junkrat": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Mei": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 1},
    "Pharah": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 3},
    "Reaper": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 2},
    "Shion": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Sierra": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 2},
    "Sojourn": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": True, "mobility": 3},
    "Soldier: 76": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 2},
    "Sombra": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": True, "cc": True, "mobility": 3},
    "Symmetra": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Torbjörn": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": False, "cc": False, "mobility": 1},
    "Tracer": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 3},
    "Vendetta": {"style": "Brawl", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Venture": {"style": "Dive", "heal": 0, "main_heal": False, "hitscan": False, "cc": True, "mobility": 3},
    "Widowmaker": {"style": "Poke", "heal": 0, "main_heal": False, "hitscan": True, "cc": False, "mobility": 2},
    "Ana": {"style": "Dive", "heal": 3, "main_heal": True, "hitscan": True, "cc": True, "mobility": 1},
    "Baptiste": {"style": "Poke", "heal": 3, "main_heal": True, "hitscan": True, "cc": False, "mobility": 2},
    "Brigitte": {"style": "Dive", "heal": 2, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Doctrine": {"style": "Poke", "heal": 3, "main_heal": True, "hitscan": False, "cc": False, "mobility": 1},
    "Illari": {"style": "Poke", "heal": 2, "main_heal": False, "hitscan": True, "cc": True, "mobility": 2},
    "Jetpack Cat": {"style": "Dive", "heal": 2, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Juno": {"style": "Brawl", "heal": 3, "main_heal": True, "hitscan": True, "cc": False, "mobility": 3},
    "Kiriko": {"style": "Dive", "heal": 3, "main_heal": True, "hitscan": False, "cc": False, "mobility": 3},
    "Lifeweaver": {"style": "Poke", "heal": 3, "main_heal": True, "hitscan": False, "cc": False, "mobility": 2},
    "Lúcio": {"style": "Brawl", "heal": 1, "main_heal": False, "hitscan": False, "cc": True, "mobility": 3},
    "Mercy": {"style": "Poke", "heal": 2, "main_heal": False, "hitscan": False, "cc": False, "mobility": 3},
    "Mizuki": {"style": "Dive", "heal": 2, "main_heal": False, "hitscan": False, "cc": True, "mobility": 2},
    "Moira": {"style": "Brawl", "heal": 3, "main_heal": True, "hitscan": False, "cc": False, "mobility": 3},
    "Wuyang": {"style": "Brawl", "heal": 3, "main_heal": True, "hitscan": False, "cc": True, "mobility": 2},
    "Zenyatta": {"style": "Poke", "heal": 1, "main_heal": False, "hitscan": False, "cc": False, "mobility": 1},
}

COUNTERS = {
    "D.Mon": {"Tank": "Zarya, Ramattra", "DPS": "Symmetra, Mei, Reaper", "Support": "Ana, Brigitte"},
    "D.Va": {"Tank": "Zarya, Winston, Sigma", "DPS": "Symmetra, Mei, Echo", "Support": "Brigitte, Moira"},
    "Domina": {"Tank": "Winston, D.Va", "DPS": "Tracer, Sombra, Pharah", "Support": "Ana, Kiriko"},
    "Doomfist": {"Tank": "Orisa, Roadhog, Mauga", "DPS": "Sombra, Cassidy, Pharah", "Support": "Ana, Brigitte"},
    "Hazard": {"Tank": "Orisa, Sigma, Zarya", "DPS": "Reaper, Bastion, Mei", "Support": "Ana, Zenyatta"},
    "Junker Queen": {"Tank": "Orisa, Zarya, Sigma", "DPS": "Pharah, Ashe, Mei", "Support": "Ana, Kiriko, Zenyatta"},
    "Mauga": {"Tank": "Sigma, D.Va, Orisa", "DPS": "Bastion, Reaper, Sojourn", "Support": "Ana, Zenyatta"},
    "Orisa": {"Tank": "Zarya, Winston, Sigma", "DPS": "Symmetra, Echo, Sojourn", "Support": "Ana, Zenyatta"},
    "Ramattra": {"Tank": "Orisa, Roadhog, Mauga", "DPS": "Bastion, Tracer, Pharah", "Support": "Ana, Zenyatta"},
    "Reinhardt": {"Tank": "Orisa, Ramattra, Mauga", "DPS": "Bastion, Pharah, Junkrat, Reaper", "Support": "Ana, Zenyatta, Lúcio"},
    "Roadhog": {"Tank": "Orisa, Mauga, D.Va", "DPS": "Reaper, Sojourn, Bastion", "Support": "Ana, Zenyatta"},
    "Sigma": {"Tank": "Zarya, Winston, Ramattra", "DPS": "Symmetra, Mei, Genji", "Support": "Lúcio, Moira"},
    "Winston": {"Tank": "D.Va, Junker Queen, Roadhog", "DPS": "Reaper, Bastion, Torbjörn", "Support": "Brigitte, Baptiste"},
    "Wrecking Ball": {"Tank": "Roadhog, Orisa, Junker Queen", "DPS": "Sombra, Cassidy, Mei", "Support": "Ana, Brigitte"},
    "Zarya": {"Tank": "Reinhardt, Winston, Ramattra", "DPS": "Bastion, Pharah, Widowmaker", "Support": "Lifeweaver, Zenyatta"},
    "Anran": {"Tank": "D.Va, Winston", "DPS": "Cassidy, Torbjörn, Mei", "Support": "Brigitte, Moira"},
    "Ashe": {"Tank": "Winston, D.Va, Doomfist", "DPS": "Widowmaker, Genji, Sombra", "Support": "Kiriko, Lúcio"},
    "Bastion": {"Tank": "Sigma, D.Va, Roadhog", "DPS": "Genji, Hanzo, Pharah, Widowmaker", "Support": "Ana, Zenyatta"},
    "Cassidy": {"Tank": "Sigma, D.Va, Winston", "DPS": "Widowmaker, Ashe, Hanzo", "Support": "Ana, Baptiste"},
    "Echo": {"Tank": "D.Va, Winston", "DPS": "Cassidy, Soldier: 76, Ashe, Widowmaker", "Support": "Baptiste, Illari, Ana"},
    "Emre": {"Tank": "D.Va, Sigma", "DPS": "Genji, Tracer, Widowmaker", "Support": "Kiriko, Baptiste"},
    "Freja": {"Tank": "D.Va, Winston", "DPS": "Cassidy, Soldier: 76, Sombra", "Support": "Baptiste, Ana"},
    "Genji": {"Tank": "Winston, Zarya, D.Va", "DPS": "Mei, Symmetra, Pharah", "Support": "Brigitte, Moira"},
    "Hanzo": {"Tank": "Winston, D.Va, Wrecking Ball", "DPS": "Genji, Tracer, Widowmaker", "Support": "Lúcio, Moira"},
    "Hudson": {"Tank": "Sigma, D.Va", "DPS": "Tracer, Genji, Sombra", "Support": "Kiriko, Lúcio"},
    "Junkrat": {"Tank": "D.Va, Zarya, Sigma", "DPS": "Pharah, Echo, Ashe, Widowmaker", "Support": "Baptiste, Kiriko"},
    "Mei": {"Tank": "Zarya, Orisa", "DPS": "Pharah, Echo, Widowmaker, Reaper", "Support": "Kiriko, Baptiste"},
    "Pharah": {"Tank": "D.Va", "DPS": "Ashe, Widowmaker, Soldier: 76, Cassidy", "Support": "Ana, Illari, Baptiste"},
    "Reaper": {"Tank": "D.Va, Sigma, Orisa", "DPS": "Pharah, Echo, Cassidy, Ashe", "Support": "Ana, Brigitte, Lúcio"},
    "Shion": {"Tank": "Winston, Zarya", "DPS": "Cassidy, Mei, Pharah", "Support": "Brigitte, Ana"},
    "Sierra": {"Tank": "Sigma, D.Va", "DPS": "Sombra, Tracer, Genji", "Support": "Kiriko, Baptiste"},
    "Sojourn": {"Tank": "D.Va, Winston, Sigma", "DPS": "Widowmaker, Genji, Sombra", "Support": "Kiriko, Lúcio"},
    "Soldier: 76": {"Tank": "D.Va, Sigma, Winston", "DPS": "Widowmaker, Genji, Cassidy", "Support": "Ana, Baptiste"},
    "Sombra": {"Tank": "Winston, Zarya, D.Va", "DPS": "Cassidy, Mei, Torbjörn, Hanzo", "Support": "Brigitte, Kiriko, Moira"},
    "Symmetra": {"Tank": "Winston, Zarya", "DPS": "Pharah, Echo, Junkrat, Widowmaker", "Support": "Kiriko, Lúcio"},
    "Torbjörn": {"Tank": "Sigma, Zarya, Orisa", "DPS": "Pharah, Junkrat, Hanzo, Widowmaker", "Support": "Ana, Baptiste, Zenyatta"},
    "Tracer": {"Tank": "Roadhog, Winston", "DPS": "Cassidy, Torbjörn, Sombra", "Support": "Brigitte, Kiriko, Moira"},
    "Vendetta": {"Tank": "Orisa, Roadhog, Zarya", "DPS": "Cassidy, Pharah, Mei", "Support": "Ana, Brigitte"},
    "Venture": {"Tank": "Roadhog, Orisa, D.Va", "DPS": "Cassidy, Pharah, Echo, Sombra", "Support": "Brigitte, Ana"},
    "Widowmaker": {"Tank": "Winston, D.Va, Doomfist, Wrecking Ball", "DPS": "Sombra, Genji, Tracer", "Support": "Lúcio, Kiriko"},
    "Ana": {"Tank": "Winston, D.Va, Zarya", "DPS": "Sombra, Tracer, Genji", "Support": "Kiriko"},
    "Baptiste": {"Tank": "Winston, D.Va, Doomfist", "DPS": "Genji, Tracer, Hanzo, Sombra", "Support": "Ana, Zenyatta"},
    "Brigitte": {"Tank": "Ramattra, Reinhardt, Orisa", "DPS": "Pharah, Echo, Junkrat, Bastion", "Support": "Ana, Baptiste"},
    "Doctrine": {"Tank": "Winston, D.Va", "DPS": "Sombra, Tracer, Widowmaker", "Support": "Ana, Kiriko"},
    "Illari": {"Tank": "D.Va, Winston, Sigma", "DPS": "Sombra, Genji, Widowmaker", "Support": "Ana, Kiriko"},
    "Jetpack Cat": {"Tank": "D.Va, Roadhog", "DPS": "Cassidy, Soldier: 76, Sombra", "Support": "Ana, Baptiste"},
    "Juno": {"Tank": "Winston, D.Va, Roadhog", "DPS": "Cassidy, Soldier: 76, Sombra, Widowmaker", "Support": "Ana, Moira"},
    "Kiriko": {"Tank": "Winston, Doomfist", "DPS": "Tracer, Sombra, Pharah", "Support": "Moira, Brigitte"},
    "Lifeweaver": {"Tank": "Winston, D.Va, Wrecking Ball", "DPS": "Sombra, Tracer, Widowmaker", "Support": "Ana, Zenyatta"},
    "Lúcio": {"Tank": "Roadhog, Winston", "DPS": "Cassidy, Sombra, Symmetra, Torbjörn", "Support": "Moira, Brigitte"},
    "Mercy": {"Tank": "Winston, D.Va", "DPS": "Soldier: 76, Ashe, Sombra, Widowmaker", "Support": "Ana, Baptiste"},
    "Mizuki": {"Tank": "Winston, D.Va", "DPS": "Tracer, Genji, Sombra", "Support": "Ana, Brigitte"},
    "Moira": {"Tank": "D.Va, Roadhog, Sigma", "DPS": "Pharah, Echo, Cassidy, Widowmaker", "Support": "Ana, Baptiste"},
    "Wuyang": {"Tank": "Winston, Zarya", "DPS": "Sombra, Tracer, Pharah", "Support": "Ana, Kiriko"},
    "Zenyatta": {"Tank": "Winston, D.Va, Doomfist, Wrecking Ball", "DPS": "Sombra, Tracer, Genji", "Support": "Kiriko, Ana"},
}

MAPS = {
    "King's Row": {"mode": "Hybrid", "comp_key": "Brawl", "style": "Brawl / Rush (ممرات ضيقة والتحام قريب)", "Tank": "Reinhardt, Zarya, Ramattra", "DPS": "Mei, Reaper, Cassidy, Bastion", "Support": "Lúcio, Baptiste, Moira"},
    "Midtown": {"mode": "Hybrid", "comp_key": "Brawl", "style": "Brawl / Dive (ممرات ضيقة بالنقطة الأولى وأسطح بالثانية)", "Tank": "Reinhardt, Winston, Zarya", "DPS": "Sojourn, Mei, Reaper, Tracer", "Support": "Lúcio, Baptiste, Kiriko"},
    "Numbani": {"mode": "Hybrid", "comp_key": "Dive", "style": "Dive / High Ground (السيطرة على الطابق العلوي)", "Tank": "Winston, D.Va, Doomfist", "DPS": "Tracer, Genji, Sojourn, Ashe", "Support": "Ana, Kiriko, Mercy"},
    "Eichenwalde": {"mode": "Hybrid", "comp_key": "Brawl", "style": "Dive / Brawl (جسور وأبراج عالية)", "Tank": "D.Va, Reinhardt, Winston", "DPS": "Pharah, Echo, Mei, Cassidy", "Support": "Ana, Lúcio, Baptiste"},
    "Hollywood": {"mode": "Hybrid", "comp_key": "Dive", "style": "Dive / High Ground (أسطح الاستوديو)", "Tank": "Winston, D.Va, Sigma", "DPS": "Ashe, Genji, Tracer, Cassidy", "Support": "Ana, Kiriko, Baptiste"},
    "Blizzard World": {"mode": "Hybrid", "comp_key": "Poke", "style": "Poke / Dive (نقطة أولى مفتوحة وأسطح عالية)", "Tank": "Sigma, Winston, D.Va", "DPS": "Ashe, Widowmaker, Sojourn, Tracer", "Support": "Ana, Baptiste, Kiriko"},
    "Paraíso": {"mode": "Hybrid", "comp_key": "Dive", "style": "Dive / Verticality (أسطح متعددة وممرات ضيقة)", "Tank": "Winston, D.Va, Doomfist", "DPS": "Genji, Pharah, Tracer, Sojourn", "Support": "Kiriko, Lúcio, Ana"},
    "Ilios": {"mode": "Control", "comp_key": "Boop", "style": "Boop & Dive (حواف للسحب والرمي)", "Tank": "Roadhog, Winston, Orisa, Wrecking Ball", "DPS": "Pharah, Tracer, Widowmaker, Venture", "Support": "Lúcio, Illari, Kiriko"},
    "Lijiang Tower": {"mode": "Control", "comp_key": "Brawl", "style": "Brawl & Boop (نقاط مغلقة وحواف)", "Tank": "Reinhardt, D.Va, Ramattra, Roadhog", "DPS": "Symmetra, Reaper, Pharah, Mei", "Support": "Lúcio, Moira, Baptiste"},
    "Nepal": {"mode": "Control", "comp_key": "Brawl", "style": "Brawl / Control (السيطرة على المرتفعات والزوايا)", "Tank": "Ramattra, Orisa, D.Va", "DPS": "Reaper, Cassidy, Pharah, Sojourn", "Support": "Lúcio, Moira, Kiriko"},
    "Oasis": {"mode": "Control", "comp_key": "Dive", "style": "Dive / High Mobility (مساحات مفتوحة ومنصات قفز)", "Tank": "Winston, D.Va, Doomfist", "DPS": "Tracer, Genji, Pharah, Sojourn", "Support": "Kiriko, Ana, Lúcio"},
    "Busan": {"mode": "Control", "comp_key": "Dive", "style": "Dive / Poke (مساحات مفتوحة وزوايا قنص)", "Tank": "D.Va, Winston, Sigma", "DPS": "Tracer, Ashe, Widowmaker, Sojourn", "Support": "Kiriko, Ana, Lúcio"},
    "Antarctic Peninsula": {"mode": "Control", "comp_key": "Brawl", "style": "Brawl / Close Quarters (نقاط مغلقة وزوايا قصيرة)", "Tank": "Ramattra, Junker Queen, D.Va", "DPS": "Reaper, Mei, Cassidy, Tracer", "Support": "Lúcio, Moira, Kiriko"},
    "Samoa": {"mode": "Control", "comp_key": "Brawl", "style": "Brawl & Boop (حمم بركانية ونقاط مفتوحة)", "Tank": "Junker Queen, D.Va, Mauga", "DPS": "Reaper, Pharah, Tracer, Cassidy", "Support": "Lúcio, Kiriko, Juno"},
    "Circuit Royal": {"mode": "Escort", "comp_key": "Poke", "style": "Poke & Sniper (خطوط رؤية طويلة جداً)", "Tank": "Sigma, Ramattra", "DPS": "Widowmaker, Ashe, Hanzo, Sojourn", "Support": "Baptiste, Zenyatta, Illari"},
    "Junkertown": {"mode": "Escort", "comp_key": "Poke", "style": "Poke / Hitscan (ساحات مفتوحة وأسطح عالية)", "Tank": "Sigma, D.Va, Roadhog", "DPS": "Widowmaker, Ashe, Soldier: 76, Bastion", "Support": "Baptiste, Mercy, Ana"},
    "Rialto": {"mode": "Escort", "comp_key": "Poke", "style": "Poke & Boop (جسور طويلة وأنهار جانبية)", "Tank": "Sigma, Orisa, D.Va", "DPS": "Widowmaker, Ashe, Hanzo, Cassidy", "Support": "Baptiste, Zenyatta, Lúcio"},
    "Dorado": {"mode": "Escort", "comp_key": "Dive", "style": "Dive / High Ground (أسطح ومرتفعات متعددة)", "Tank": "Winston, D.Va, Doomfist", "DPS": "Genji, Tracer, Echo, Ashe", "Support": "Ana, Kiriko, Baptiste"},
    "Route 66": {"mode": "Escort", "comp_key": "Dive", "style": "Dive & Poke (تحكم في الأسطح والمنعطفات)", "Tank": "D.Va, Winston, Sigma", "DPS": "Ashe, Tracer, Cassidy, Echo", "Support": "Ana, Kiriko, Baptiste"},
    "Havana": {"mode": "Escort", "comp_key": "Poke", "style": "Poke & Sniper (مسافات طويلة جداً بالنقطة الأولى والثالثة)", "Tank": "Sigma, Orisa, Winston", "DPS": "Widowmaker, Ashe, Hanzo, Sojourn", "Support": "Baptiste, Zenyatta, Mercy"},
    "Watchpoint: Gibraltar": {"mode": "Escort", "comp_key": "Dive", "style": "Pure Dive (السيطرة الكاملة على المرتفعات والمركبة)", "Tank": "Winston, D.Va, Doomfist", "DPS": "Tracer, Genji, Echo, Ashe", "Support": "Ana, Kiriko, Juno"},
    "Shambali Monastery": {"mode": "Escort", "comp_key": "Poke", "style": "Poke / Brawl (منحدرات صاعدة وزوايا دفاعية)", "Tank": "Sigma, Ramattra, Zarya", "DPS": "Ashe, Hanzo, Cassidy, Mei", "Support": "Baptiste, Zenyatta, Ana"},
    "Colosseo": {"mode": "Push", "comp_key": "Brawl", "style": "Brawl / Dive (ممرات طويلة ونقطة وسطى ضيقة)", "Tank": "Ramattra, Winston, Junker Queen", "DPS": "Sojourn, Tracer, Reaper, Cassidy", "Support": "Lúcio, Kiriko, Ana"},
    "New Queen Street": {"mode": "Push", "comp_key": "Dive", "style": "Dive & Mobility (التفافات سريعة)", "Tank": "Winston, D.Va, Doomfist", "DPS": "Tracer, Genji, Sojourn, Sombra", "Support": "Kiriko, Lúcio, Ana"},
    "Esperança": {"mode": "Push", "comp_key": "Dive", "style": "Dive / Brawl (مرتفعات تطل على مسار الروبوت)", "Tank": "Winston, D.Va, Ramattra", "DPS": "Tracer, Sojourn, Genji, Cassidy", "Support": "Kiriko, Lúcio, Ana"},
    "Runasapi": {"mode": "Push", "comp_key": "Brawl", "style": "Brawl / Dive (أزقة متعرجة ومرتفعات متوسطة)", "Tank": "Junker Queen, Winston, Ramattra", "DPS": "Tracer, Cassidy, Venture, Sojourn", "Support": "Lúcio, Kiriko, Juno"},
    "Suravasa": {"mode": "Flashpoint", "comp_key": "Brawl", "style": "Fast Brawl / Dive (تنقل سريع بين النقاط)", "Tank": "Junker Queen, Winston, Doomfist", "DPS": "Tracer, Reaper, Sojourn, Genji", "Support": "Lúcio, Kiriko, Moira"},
    "New Junk City": {"mode": "Flashpoint", "comp_key": "Brawl", "style": "Rush / Brawl (نقاط مغلقة واشتباك مباشر)", "Tank": "Junker Queen, Ramattra, Orisa", "DPS": "Reaper, Cassidy, Tracer, Venture", "Support": "Lúcio, Kiriko, Juno"},
    "Aatlis": {"mode": "Flashpoint", "comp_key": "Dive", "style": "Dive / Fast Rotation (تنقل سريع ومسارات جانبية)", "Tank": "Winston, D.Va, Hazard", "DPS": "Tracer, Genji, Sojourn, Echo", "Support": "Kiriko, Juno, Lúcio"},
    "Hanaoka": {"mode": "Clash / Stadium", "comp_key": "Brawl", "style": "Rush / Brawl (اشتباكات مستمرة وسريعة)", "Tank": "Reinhardt, Junker Queen, Ramattra", "DPS": "Reaper, Mei, Cassidy, Tracer", "Support": "Lúcio, Moira, Juno"},
    "Throne of Anubis": {"mode": "Clash / Stadium", "comp_key": "Brawl", "style": "Brawl / Close Quarters (نقاط متقاربة وزوايا ضيقة)", "Tank": "Reinhardt, Ramattra, Zarya", "DPS": "Reaper, Mei, Symmetra, Cassidy", "Support": "Lúcio, Moira, Baptiste"},
    "Grímsvötn": {"mode": "Clash / Stadium", "comp_key": "Brawl", "style": "Brawl / Control (مناطق اشتباك متقاربة)", "Tank": "Ramattra, Orisa, Junker Queen", "DPS": "Reaper, Mei, Sojourn, Cassidy", "Support": "Lúcio, Moira, Baptiste"},
    "Neon Junction": {"mode": "Clash / Stadium", "comp_key": "Dive", "style": "Dive / Brawl (ممرات سريعة وزوايا التفاف)", "Tank": "Winston, D.Va, Hazard", "DPS": "Tracer, Genji, Cassidy, Reaper", "Support": "Kiriko, Lúcio, Juno"},
}

STRATEGIES = {
    "Dive": {
        "title": "خطة الغوص السريع (Dive Comp)",
        "badge": "هجوم خاطف وعزل الأهداف",
        "summary": "تعتمد على هيروات عندهم حركة عالية (قفز أو طيران) يطبون مع بعض في نفس اللحظة على هدف واحد معزول في الخلف (مثل Ana أو Widowmaker) ويقتلونه بسرعة قبل ما يلحق فريقه يساعده.",
        "how_to_play": "لا توقف في خط المواجهة وتتبادل الضرب؛ استغل المرتفعات والزوايا، حددوا هدف واحد، وادخلوا عليه بوقت واحد ثم انسحبوا إذا خلصت قدراتكم.",
        "strength": "قوية جداً ضد: خطة Poke (السنايبرات والأهداف البعيدة).",
        "weakness": "تتعب ضد: خطة Brawl المتماسكة (مثل Brigitte و Cassidy).",
        "Tank_5v5": "Winston, D.Va, Doomfist, Wrecking Ball, Hazard",
        "Tank_6v6": "Winston + D.Va أو Wrecking Ball + Doomfist (Main Tank + Off-Tank)",
        "DPS": "Tracer, Genji, Sombra, Echo, Venture",
        "Support": "Ana, Kiriko, Lúcio, Juno, Brigitte"
    },
    "Brawl": {
        "title": "خطة الالتحام والاكتساح (Brawl / Rush Comp)",
        "badge": "ضغط جماعي متقارب",
        "summary": "تعتمد على تحرك الفريق ككتلة واحدة متلاصقة بقيادة تانك قوي في المسافات القريبة مع سبيد بوست (Speed Boost) لاكتساح الخصم والدخول عليه مباشرة.",
        "how_to_play": "خلك قريب من التانك واستغل الجدران والزوايا لتقليل المسافة مع الخصم، وبمجرد تفعيل السرعة ادخلوا على النقطة واشتبكوا من قريب.",
        "strength": "قوية جداً ضد: خطة Dive (تمنعهم من عزل أي فرد لأن الفريق متلاصق).",
        "weakness": "تتعب ضد: خطة Poke في الخرائط المفتوحة والطويلة قبل ما توصل لهم.",
        "Tank_5v5": "Reinhardt, Ramattra, Junker Queen, Zarya, Orisa",
        "Tank_6v6": "Reinhardt + Zarya أو Junker Queen + D.Va (حماية متبادلة وضغط مستمر)",
        "DPS": "Reaper, Mei, Cassidy, Symmetra, Bastion, Sojourn",
        "Support": "Lúcio, Baptiste, Moira, Juno, Brigitte"
    },
    "Poke": {
        "title": "خطة الاستنزاف والمسافات البعيدة (Poke / Spam Comp)",
        "badge": "سيطرة من بعيد وكسر الدروع",
        "summary": "تعتمد على إبقاء الخصم بعيد عنك وإمطارهم بالدمج المستمر من مسافات طويلة ومن زوايا مختلفة قبل ما يقدرون يقربون من النقطة.",
        "how_to_play": "لا تسمح للخصم يقرب منك؛ وزّع فريقك على زوايا مرتفعة ومفتوحة، ارجع للخلف كل ما حاول التانك الخصم يتقدم، واستنزف مواردهم.",
        "strength": "قوية جداً ضد: خطة Brawl (تقتلهم قبل ما يوصلون للمسافة القريبة).",
        "weakness": "تتعب ضد: خطة Dive اللي تقدر تقفز فوق السنايبرات وتتجاوز المسافة.",
        "Tank_5v5": "Sigma, Ramattra, Orisa",
        "Tank_6v6": "Sigma + Orisa أو Sigma + Roadhog (Double Shield / Spam)",
        "DPS": "Widowmaker, Ashe, Hanzo, Sojourn, Soldier: 76, Pharah",
        "Support": "Baptiste, Zenyatta, Illari, Mercy, Ana"
    },
    "Boop": {
        "title": "خطة الحواف والسحب (Boop / Environmental Comp)",
        "badge": "استغلال السقوط خارج الخريطة",
        "summary": "أسلوب مخصص للخرائط اللي فيها حفر أو حواف قريبة من النقطة (مثل بئر Ilios أو جسور Lijiang)، حيث تركز التشكيلة على دفع أو سحب الخصوم خارج الخريطة لإقصائهم فوراً مهما كان دمهم.",
        "how_to_play": "العب حول الحواف والزوايا القريبة من السقوط، واجبر الخصم يدخل من الممرات الضيقة اللي تقدر ترميه منها.",
        "strength": "تقلب الفايت في ثانية بإقصاء التانك بضربة واحدة.",
        "weakness": "تحتاج حذر من الهيروات اللي تطير أو تتسلق وترجع من الحافة.",
        "Tank_5v5": "Roadhog, Orisa, Wrecking Ball, D.Va",
        "Tank_6v6": "Roadhog + Orisa (كومبو السحب والرمي) أو Wrecking Ball + D.Va",
        "DPS": "Pharah, Venture, Ashe, Junkrat",
        "Support": "Lúcio, Illari, Brigitte, Lifeweaver"
    }
}

CHALLENGES = [
    "ممنوع استخدام الـ Ultimate إلا في الأوفرتايم أو آخر 30 ثانية",
    "ركز على إقصاء السبورت قبل أي هدف آخر في كل فايت",
    "العب الجولة الأولى كاملة بدون أي موتة",
    "ممنوع طلب الهيل (I need healing) طوال المباراة",
    "التزم بمحيط البايلود أو النقطة طوال الوقت",
    "بدون قيود — العب بأعلى مستوى تنافسي",
    "ممنوع استخدام الضربة القريبة (Quick Melee)",
    "تغيير البطل مباشرة بعد كل موتتين متتاليتين (Open Queue)",
    "حافظ على دقة تصويب أعلى من 45% بنهاية المباراة",
    "لا تستخدم الـ Ultimate بمفردك — اربطه مع قدرة زميلك",
    "أولوية قصوى لحماية السبورت من الفلانكرز طوال الجيم",
    "استحوذ على المناطق المرتفعة (High Ground) قبل كل اشتباك",
    "ممنوع أخذ أي Health Pack طوال المباراة — اعتمد على السبورت فقط",
    "ممنوع التراجع (S key) أثناء الاشتباكات المباشرة",
    "اكتب في الشات العام (GLHF) في البداية و (GG) في النهاية مهما كانت النتيجة",
    "ركز على إسقاط التانك الخصم أولاً في كل فايت",
    "ممنوع استخدام الـ Ultimate إلا بعد ما يموت واحد من فريقك",
    "العب بدون استخدام السماعة أو اعتمد على الرؤية فقط لجولة واحدة",
    "افتح الـ Ultimate في أول 60 ثانية من بداية الجولة",
    "أنهِ المباراة بأقل عدد وفيات في فريقك",
    "ممنوع تبديل البطل طوال المباراة مهما كان كاونتر الخصم",
    "اكسر دروع الخصم (Shields) فور ظهورها قبل ما تضرب أي لاعب",
    "اضغط على نفس الهدف اللي يضربه التانك حقك طوال الجيم",
    "أنهِ المباراة بأعلى دمج أو أعلى هيل في الجيم كامل",
    "ممنوع استخدام القدرة الرئيسية (Shift) إلا للانسحاب فقط",
    "العب من زوايا جانبية (Flank) ولا تمشي مع الفريق من النص",
    "حقق 3 إقصاءات متتالية (Triple Kill) بدون ما تموت",
    "احمِ زميلك اللي معاه Ultimate لحد ما يفعله بنجاح",
    "ممنوع إطلاق النار عشوائياً — اضرب فقط لما تتأكد من الإصابة",
    "العب بأقصى سرعة وعدوانية (Full Aggro) بدون انتظار",
    "اقتل السنايبر أو الفلانكر الخصم مرتين على الأقل في الجولة",
    "أنهِ الجولة بدون ما تخسرون النقطة الأولى (Full Hold)",
    "استخدم الـ Ultimate فور ما يوصل 100% خلال 5 ثواني",
    "لا تموت من أي Ultimate للخصم طوال المباراة",
    "اختر بطل عشوائي ثاني إذا خسرت أول فايتين في الجيم",
]

SERVERS = {
    "me": {
        "name": "Middle East — Bahrain",
        "region": "MES-1",
        "hosts": [
            ("sts.me-south-1.amazonaws.com", 443),
            ("ec2.me-south-1.amazonaws.com", 443),
            ("dynamodb.me-south-1.amazonaws.com", 443),
            ("s3.me-south-1.amazonaws.com", 443),
        ],
    },
    "eu": {
        "name": "Europe — Frankfurt / Amsterdam",
        "region": "EUC-1",
        "hosts": [
            ("sts.eu-central-1.amazonaws.com", 443),
            ("s3.eu-central-1.amazonaws.com", 443),
        ],
    },
    "na": {
        "name": "North America — Virginia",
        "region": "USE-1",
        "hosts": [
            ("sts.us-east-1.amazonaws.com", 443),
            ("s3.us-east-1.amazonaws.com", 443),
        ],
    },
    "as": {
        "name": "Asia — Tokyo / Seoul",
        "region": "APN-1",
        "hosts": [
            ("sts.ap-northeast-1.amazonaws.com", 443),
            ("s3.ap-northeast-1.amazonaws.com", 443),
        ],
    },
}


class Api:
    def __init__(self):
        self._is_admin = self._check_admin()
        self._config_lock = threading.RLock()
        self._config = self._load_config()
        self._mini_pinned = False
        self._saved_bounds = None
        self._ip_cache = {}
        self._window = None
        self._ensure_counters_complete()

    def _log_error(self, context, err):
        try:
            with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {context}: {err}\n")
        except Exception:
            pass

    def _set_window(self, window):
        self._window = window

    def _ensure_counters_complete(self):
        for role, h_list in HEROES.items():
            for h in h_list:
                if h not in COUNTERS:
                    COUNTERS[h] = {"Tank": "Orisa, D.Va", "DPS": "Cassidy, Pharah", "Support": "Ana, Kiriko"}

    def _check_admin(self):
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception as e:
            self._log_error("check_admin", e)
            return False

    def _load_config(self):
        default_cfg = {
            "blacklist": [],
            "use_challenges": True,
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "ow_path": "",
            "profiles": {},
            "match_history": [],
            "lang": "ar",
            "accent_color": "#ED6C02",
            "show_hotkeys_hint": True,
            "auto_ping_on_start": True,
        }
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    if isinstance(data.get("blacklist"), list):
                        default_cfg["blacklist"] = [str(x) for x in data["blacklist"]]
                    if isinstance(data.get("use_challenges"), bool):
                        default_cfg["use_challenges"] = data["use_challenges"]
                    for k in ("wins", "losses", "draws"):
                        if isinstance(data.get(k), (int, float)) and not isinstance(data.get(k), bool):
                            default_cfg[k] = max(0, int(data[k]))
                    if isinstance(data.get("ow_path"), str):
                        default_cfg["ow_path"] = data["ow_path"]
                    if isinstance(data.get("profiles"), dict):
                        default_cfg["profiles"] = data["profiles"]
                    if isinstance(data.get("match_history"), list):
                        default_cfg["match_history"] = data["match_history"][:20]
                    if data.get("lang") in ("ar", "en", "es"):
                        default_cfg["lang"] = data["lang"]
                    if isinstance(data.get("accent_color"), str) and data["accent_color"].startswith("#"):
                        default_cfg["accent_color"] = data["accent_color"]
                    if isinstance(data.get("show_hotkeys_hint"), bool):
                        default_cfg["show_hotkeys_hint"] = data["show_hotkeys_hint"]
                    if isinstance(data.get("auto_ping_on_start"), bool):
                        default_cfg["auto_ping_on_start"] = data["auto_ping_on_start"]
            except Exception as e:
                self._log_error("load_config", e)
        return default_cfg

    def _save_config(self):
        with self._config_lock:
            tmp_path = CONFIG_FILE + ".tmp"
            try:
                with open(tmp_path, "w", encoding="utf-8") as f:
                    json.dump(self._config, f, ensure_ascii=False, indent=2)
                    f.flush()
                    os.fsync(f.fileno())
                os.replace(tmp_path, CONFIG_FILE)
                return True, ""
            except Exception as e:
                self._log_error("save_config", e)
                try:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)
                except Exception:
                    pass
                return False, f"فشل حفظ الإعدادات: {e}"

    def save_app_prefs(self, lang, accent_color, show_hotkeys_hint, auto_ping_on_start):
        with self._config_lock:
            self._config["lang"] = lang if lang in ("ar", "en", "es") else "ar"
            self._config["accent_color"] = str(accent_color) if str(accent_color).startswith("#") else "#ED6C02"
            self._config["show_hotkeys_hint"] = bool(show_hotkeys_hint)
            self._config["auto_ping_on_start"] = bool(auto_ping_on_start)
            ok, msg = self._save_config()
            return {"ok": ok, "msg": msg}

    def open_config_folder(self):
        try:
            os.startfile(APP_DATA_DIR)
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "msg": str(e)}

    def reset_all_settings(self):
        with self._config_lock:
            self._config = {
                "blacklist": [],
                "use_challenges": True,
                "wins": 0,
                "losses": 0,
                "draws": 0,
                "ow_path": self._config.get("ow_path", ""),
                "profiles": {},
                "match_history": [],
                "lang": "ar",
                "accent_color": "#ED6C02",
                "show_hotkeys_hint": True,
                "auto_ping_on_start": True,
            }
            ok, msg = self._save_config()
            return {"ok": ok, "msg": "تمت استعادة الإعدادات الافتراضية" if ok else msg}

    def _run_cmd(self, cmd, timeout=4):
        try:
            return subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                errors="replace",
                timeout=timeout,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
        except Exception as e:
            self._log_error(f"run_cmd({' '.join(cmd[:3])})", e)
            return None

    def _find_ow_exe(self):
        with self._config_lock:
            saved = self._config.get("ow_path", "")
        if saved and os.path.isfile(saved):
            return saved

        candidates = [
            r"C:\Program Files (x86)\Overwatch\_retail_\Overwatch.exe",
            r"C:\Program Files\Overwatch\_retail_\Overwatch.exe",
            r"D:\Overwatch\_retail_\Overwatch.exe",
            r"C:\Program Files (x86)\Steam\steamapps\common\Overwatch\Overwatch.exe",
            r"D:\SteamLibrary\steamapps\common\Overwatch\Overwatch.exe",
            r"E:\SteamLibrary\steamapps\common\Overwatch\Overwatch.exe",
            r"C:\Program Files (x86)\Steam\steamapps\common\Overwatch\_retail_\Overwatch.exe",
            r"D:\SteamLibrary\steamapps\common\Overwatch\_retail_\Overwatch.exe",
        ]
        for path in candidates:
            if os.path.isfile(path):
                with self._config_lock:
                    old_path = self._config.get("ow_path", "")
                    self._config["ow_path"] = path
                    ok, _ = self._save_config()
                    if not ok:
                        self._config["ow_path"] = old_path
                return path
        return None

    def select_ow_exe(self):
        if not self._window:
            return {"ok": False, "msg": "النافذة غير جاهزة"}
        try:
            result = self._window.create_file_dialog(
                webview.FileDialog.OPEN if hasattr(webview, "FileDialog") else webview.OPEN_DIALOG,
                allow_multiple=False,
                file_types=("Executable Files (*.exe)", "All files (*.*)")
            )
            if result and len(result) > 0:
                chosen = result[0]
                if os.path.isfile(chosen) and chosen.lower().endswith(".exe"):
                    with self._config_lock:
                        old_path = self._config.get("ow_path", "")
                        self._config["ow_path"] = chosen
                        ok, err = self._save_config()
                        if not ok:
                            self._config["ow_path"] = old_path
                            return {"ok": False, "msg": err}
                    return {"ok": True, "path": chosen, "msg": "تم حفظ مسار Overwatch.exe بنجاح"}
                return {"ok": False, "msg": "الملف المختار غير صالح"}
            return {"ok": False, "msg": ""}
        except Exception as e:
            self._log_error("select_ow_exe", e)
            return {"ok": False, "msg": f"خطأ أثناء اختيار الملف: {e}"}

    def _netsh(self, *args):
        r = self._run_cmd(["netsh", "advfirewall", "firewall", *args], timeout=4)
        return r is not None and r.returncode == 0, (r.stdout if r else "")

    def verify_firewall_rule(self, key):
        if key not in SERVERS:
            return {"ok": False, "active": False, "error": "unknown key"}
        name = f"OW2_Block_{key.upper()}"
        ps_cmd = (
            f"$r = Get-NetFirewallRule -DisplayName '{name}' -ErrorAction SilentlyContinue | "
            "Select-Object -First 1; "
            "if (-not $r) { Write-Output 'NONE'; exit 0 }; "
            "$app = ($r | Get-NetFirewallApplicationFilter).Program; "
            "$addr = ($r | Get-NetFirewallAddressFilter).RemoteAddress; "
            "$enabled = [string]$r.Enabled; $action = [string]$r.Action; "
            "$direction = [string]$r.Direction; "
            "$ips = (@($addr) -join ','); "
            "Write-Output ('RULE|' + $enabled + '|' + $action + '|' + $direction + '|' + $app + '|' + $ips)"
        )
        r = self._run_cmd(["powershell", "-NoProfile", "-Command", ps_cmd], timeout=7)
        if r is None or r.returncode not in (0,):
            return {"ok": False, "active": False, "error": "تعذر قراءة قاعدة الجدار الناري"}
        out = (r.stdout or "").strip()
        if not out or out == "NONE":
            return {"ok": True, "active": False}
        parts = out.split("|", 5)
        if len(parts) != 6 or parts[0] != "RULE":
            return {"ok": False, "active": False, "error": "تعذر تحليل بيانات القاعدة"}
        return {
            "ok": True,
            "active": parts[1].lower() == "true" and parts[2].lower() == "block" and parts[3].lower() == "outbound",
            "enabled": parts[1], "action": parts[2], "direction": parts[3],
            "program": parts[4], "ips": parts[5]
        }

    def _rule_exists(self, key):
        result = self.verify_firewall_rule(key)
        return bool(result.get("ok") and result.get("active"))

    def _get_active_blocks(self):
        return {key: self._rule_exists(key) for key in SERVERS}

    def fetch_global_hero_stats(self):
        cache_file = os.path.join(APP_DATA_DIR, "global_stats_cache.json")
        attempts = [
            ("https://overfast-api.tekrop.fr/heroes/stats", "عام / بدون تحديد منطقة"),
            ("https://overfast-api.tekrop.fr/heroes/stats?platform=pc&gamemode=competitive", "PC / Competitive"),
            ("https://overfast-api.tekrop.fr/heroes/stats?platform=pc&gamemode=competitive&region=europe", "PC / Competitive / Europe"),
            ("https://overfast-api.tekrop.fr/heroes/stats?platform=pc&gamemode=competitive&region=americas", "PC / Competitive / Americas"),
        ]
        last_err = ""
        for url, label in attempts:
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "OW2_Utility"})
                with urllib.request.urlopen(req, timeout=8) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict):
                    items = data.get("results") or data.get("heroes") or data.get("data") or []
                else:
                    items = data

                if isinstance(items, list) and len(items) > 0:
                    cleaned = []
                    for hero in items:
                        if not isinstance(hero, dict):
                            continue
                        hero_name = hero.get("hero") or hero.get("id")
                        if not hero_name:
                            continue
                        wr = float(hero.get("winrate", 0))
                        pr = float(hero.get("pickrate", 0))
                        cleaned.append({
                            "hero": str(hero_name),
                            "winrate": round(wr, 2),
                            "pickrate": round(pr, 2),
                            "other_rate": round(max(0.0, 100.0 - wr), 2)
                        })
                    if cleaned:
                        payload = {"stats": cleaned, "region_label": label}
                        with open(cache_file, "w", encoding="utf-8") as f:
                            json.dump(payload, f, ensure_ascii=False, indent=2)
                        return {"ok": True, "stats": cleaned, "region_label": label, "source": "live"}
            except Exception as e:
                last_err = f"{url} -> {e}"
                continue

        if last_err:
            self._log_error("fetch_global_hero_stats", last_err)

        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    cached = json.load(f)
                if isinstance(cached, dict):
                    return {
                        "ok": True,
                        "stats": cached.get("stats", []),
                        "region_label": cached.get("region_label", "نسخة محفوظة"),
                        "source": "cache"
                    }
                return {"ok": True, "stats": cached, "region_label": "نسخة محفوظة", "source": "cache"}
            except Exception as e:
                self._log_error("load_global_stats_cache", e)

        return {"ok": False, "msg": "تعذر جلب الإحصائيات حالياً، تأكد من اتصال الإنترنت"}

    def get_init_data(self):
        ow_exe = self._find_ow_exe()
        with self._config_lock:
            return {
                "admin": self._is_admin,
                "ow_path": ow_exe or "",
                "heroes": HEROES,
                "hero_tags": HERO_TAGS,
                "counters": COUNTERS,
                "maps": MAPS,
                "strategies": STRATEGIES,
                "blacklist": list(self._config.get("blacklist", [])),
                "use_challenges": self._config.get("use_challenges", True),
                "wins": self._config.get("wins", 0),
                "losses": self._config.get("losses", 0),
                "draws": self._config.get("draws", 0),
                "profiles": dict(self._config.get("profiles", {})),
                "match_history": list(self._config.get("match_history", [])),
                "blocked_servers": self._get_active_blocks(),
                "lang": self._config.get("lang", "ar"),
                "accent_color": self._config.get("accent_color", "#ED6C02"),
                "show_hotkeys_hint": self._config.get("show_hotkeys_hint", True),
                "auto_ping_on_start": self._config.get("auto_ping_on_start", True),
            }

    def update_stats(self, wins, losses, draws=0):
        with self._config_lock:
            old_w = self._config.get("wins", 0)
            old_l = self._config.get("losses", 0)
            old_d = self._config.get("draws", 0)
            try:
                new_w = max(0, int(wins))
                new_l = max(0, int(losses))
                new_d = max(0, int(draws))
            except (ValueError, TypeError):
                return {"ok": False, "msg": "قيم غير صالحة للفوز أو الخسارة أو التعادل", "wins": old_w, "losses": old_l, "draws": old_d}
            self._config["wins"] = new_w
            self._config["losses"] = new_l
            self._config["draws"] = new_d
            ok, msg = self._save_config()
            if not ok:
                self._config["wins"] = old_w
                self._config["losses"] = old_l
                self._config["draws"] = old_d
            return {"ok": ok, "msg": msg, "wins": self._config["wins"], "losses": self._config["losses"], "draws": self._config["draws"]}

    def add_match_log(self, result, hero, map_name):
        with self._config_lock:
            old_hist = list(self._config.get("match_history", []))
            history = list(old_hist)
            history.insert(0, {
                "time": time.strftime("%m/%d %H:%M"),
                "result": str(result),
                "hero": str(hero).strip() or "—",
                "map": str(map_name).strip() or "—"
            })
            self._config["match_history"] = history[:20]
            ok, msg = self._save_config()
            if not ok:
                self._config["match_history"] = old_hist
            return {"ok": ok, "msg": msg, "match_history": self._config["match_history"]}

    def clear_match_history(self):
        with self._config_lock:
            old_hist = list(self._config.get("match_history", []))
            self._config["match_history"] = []
            ok, msg = self._save_config()
            if not ok:
                self._config["match_history"] = old_hist
            return {"ok": ok, "msg": msg, "match_history": self._config["match_history"]}

    def save_profile(self, name, blacklist, use_challenges):
        with self._config_lock:
            clean_name = str(name).strip()
            if not clean_name:
                return {"ok": False, "msg": "اكتب اسم البروفايل أولاً"}
            profiles = self._config.setdefault("profiles", {})
            had_prev = clean_name in profiles
            prev_val = profiles.get(clean_name)
            profiles[clean_name] = {
                "blacklist": list(blacklist) if isinstance(blacklist, list) else [],
                "use_challenges": bool(use_challenges)
            }
            ok, msg = self._save_config()
            if not ok:
                if had_prev:
                    profiles[clean_name] = prev_val
                else:
                    profiles.pop(clean_name, None)
            return {"ok": ok, "msg": f"تم حفظ البروفايل ({clean_name})" if ok else msg, "profiles": dict(profiles)}

    def delete_profile(self, name):
        with self._config_lock:
            profiles = self._config.setdefault("profiles", {})
            if name in profiles:
                backup = profiles.pop(name)
                ok, msg = self._save_config()
                if not ok:
                    profiles[name] = backup
                return {"ok": ok, "msg": f"تم حذف البروفايل ({name})" if ok else msg, "profiles": dict(profiles)}
            return {"ok": False, "msg": "البروفايل غير موجود", "profiles": dict(profiles)}

    def toggle_record_pin(self):
        if not self._window:
            return {"ok": False, "pinned": self._mini_pinned, "msg": "النافذة غير جاهزة"}

        target_pinned = not self._mini_pinned
        try:
            if target_pinned:
                self._saved_bounds = (self._window.x, self._window.y, self._window.width, self._window.height)
                self._window.on_top = True
                self._window.resize(310, 200)
                self._window.move(25, 25)
            else:
                x, y, w, h = self._saved_bounds if self._saved_bounds else (150, 100, 1060, 720)
                self._window.on_top = False
                self._window.resize(w, h)
                self._window.move(x, y)

            self._mini_pinned = target_pinned
            return {"ok": True, "pinned": self._mini_pinned}
        except Exception as e:
            self._log_error("toggle_record_pin", e)
            return {"ok": False, "pinned": self._mini_pinned, "msg": f"خطأ: {e}"}

    def elevate_admin(self):
        if self._is_admin:
            return {"ok": True}
        try:
            if getattr(sys, "frozen", False):
                ret = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, "", os.path.dirname(sys.executable), 1)
            else:
                script = os.path.abspath(sys.argv[0])
                ret = ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, f'"{script}"', os.path.dirname(script), 1
                )
            if ret > 32:
                os._exit(0)
            return {"ok": False, "msg": "تم إلغاء طلب الصلاحية"}
        except Exception as e:
            self._log_error("elevate_admin", e)
            return {"ok": False, "msg": str(e)}

    def save_settings(self, blacklist, use_challenges):
        with self._config_lock:
            old_bl = list(self._config.get("blacklist", []))
            old_ch = self._config.get("use_challenges", True)
            self._config["blacklist"] = list(blacklist) if isinstance(blacklist, list) else []
            self._config["use_challenges"] = bool(use_challenges)
            ok, msg = self._save_config()
            if not ok:
                self._config["blacklist"] = old_bl
                self._config["use_challenges"] = old_ch
            return {"ok": ok, "msg": msg}

    def _resolve_ipv4(self, host, timeout=2.0):
        cached = self._ip_cache.get(host)
        if cached:
            return cached
        result = {}
        done = threading.Event()

        def worker():
            try:
                infos = socket.getaddrinfo(host, None, socket.AF_INET, socket.SOCK_STREAM)
                if infos:
                    result["ip"] = infos[0][4][0]
            except Exception as exc:
                result["error"] = exc
            finally:
                done.set()

        threading.Thread(target=worker, daemon=True).start()
        if not done.wait(timeout):
            raise TimeoutError(f"DNS lookup timed out for {host}")
        if "ip" not in result:
            raise result.get("error", OSError(f"Could not resolve {host}"))
        self._ip_cache[host] = result["ip"]
        return result["ip"]

    def _measure_tcp_rtt(self, host, port=443):
        ip = self._resolve_ipv4(host)
        start = time.perf_counter()
        with socket.create_connection((ip, port), timeout=1.5):
            elapsed = (time.perf_counter() - start) * 1000
        return max(1, int(round(elapsed)))

    def _probe_server_hosts(self, key):
        for host, port in SERVERS[key]["hosts"]:
            try:
                return self._measure_tcp_rtt(host, port)
            except Exception:
                self._ip_cache.pop(host, None)
                continue
        return None

    def ping_server(self, key):
        if key not in SERVERS:
            return {"status": "timeout"}
        samples = []
        for _ in range(2):
            ms = self._probe_server_hosts(key)
            if ms is not None:
                samples.append(ms)
        if not samples:
            return {"status": "timeout"}
        avg_ms = int(round(sum(samples) / len(samples)))
        return {"status": "ok", "ms": avg_ms}

    def toggle_block(self, key, block):
        if key not in SERVERS:
            return {"ok": False, "msg": "سيرفر غير معروف"}
        if not self._is_admin:
            return {"ok": False, "msg": "يتطلب صلاحيات المسؤول"}

        name = f"OW2_Block_{key.upper()}"
        if not block:
            ps_name = name.replace("'", "''")
            ps_cmd = f"Get-NetFirewallRule -DisplayName '{ps_name}' -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction Stop"
            self._run_cmd(["powershell", "-NoProfile", "-Command", ps_cmd], timeout=7)
            verify = self.verify_firewall_rule(key)
            if verify.get("active"):
                return {"ok": False, "msg": f"تعذر التحقق من إزالة قاعدة الحظر لـ {key.upper()}"}
            if not verify.get("ok"):
                return {"ok": False, "msg": verify.get("error", "تعذر التحقق من الجدار الناري")}
            return {"ok": True, "msg": f"تمت إزالة قاعدة الأداة لـ {key.upper()}"}

        return {
            "ok": False,
            "msg": "تم إيقاف الحظر مؤقتاً: عناوين AWS الموجودة ليست عناوين Overwatch مؤكدة."
        }

    def apply_me_only_preset(self):
        return {
            "ok": False,
            "blocked_servers": self._get_active_blocks(),
            "msg": "ميزة الحظر معطلة مؤقتاً لحين توفر عناوين سيرفرات Overwatch مؤكدة."
        }

    def reset_all_blocks(self):
        if not self._is_admin:
            return {"ok": False, "msg": "يتطلب صلاحيات المسؤول لإزالة قواعد الجدار الناري", "blocked_servers": self._get_active_blocks()}
        failed = []
        for key in SERVERS:
            name = f"OW2_Block_{key.upper()}"
            self._netsh("delete", "rule", f"name={name}")
            if self._rule_exists(key):
                failed.append(key.upper())
        actual_blocks = self._get_active_blocks()
        if failed:
            return {
                "ok": False,
                "msg": f"تعذر إزالة الحظر عن: {', '.join(failed)}",
                "blocked_servers": actual_blocks
            }
        return {
            "ok": True,
            "msg": "تم رفع الحظر عن كافة السيرفرات والتحقق من ذلك",
            "blocked_servers": actual_blocks
        }

    def roll_hero(self, role, blacklist, use_challenges):
        bl = set(blacklist) if isinstance(blacklist, list) else set()
        if role == "Flex":
            available_roles = [r for r, h_list in HEROES.items() if any(h not in bl for h in h_list)]
            if not available_roles:
                return {"role": "NONE", "hero": "لا يوجد أبطال متاحون", "challenge": ""}
            chosen_role = random.choice(available_roles)
            avail = [h for h in HEROES[chosen_role] if h not in bl]
            chosen_hero = random.choice(avail)
        elif role in HEROES:
            avail = [h for h in HEROES[role] if h not in bl]
            if not avail:
                return {"role": role.upper(), "hero": "لا يوجد أبطال متاحون", "challenge": ""}
            chosen_role = role
            chosen_hero = random.choice(avail)
        else:
            return {"role": "ERROR", "hero": "دور غير معروف", "challenge": ""}

        chal = random.choice(CHALLENGES) if use_challenges else ""
        return {"role": chosen_role.upper(), "hero": chosen_hero, "challenge": chal}


HTML_UI = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<style>
  @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Inter:wght@500;600;700&display=swap');

  :root {
    --bg-app: #0F1115;
    --bg-sidebar: #14171D;
    --bg-surface: #1A1E26;
    --bg-hover: #222731;
    --border: #272C37;
    --border-light: #353C4B;
    --primary: #ED6C02;
    --primary-hover: #F57C00;
    --text-primary: #F3F4F6;
    --text-secondary: #9CA3AF;
    --text-muted: #6B7280;
    --green: #10B981;
    --red: #EF4444;
    --amber: #F59E0B;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    user-select: none;
    font-family: 'IBM Plex Sans Arabic', 'Inter', sans-serif;
  }

  body {
    background: var(--bg-app);
    color: var(--text-primary);
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
    font-size: 13px;
  }

  body.mini-mode .header,
  body.mini-mode .nav-container,
  body.mini-mode .main-view { display: none !important; }
  body.mini-mode .workspace { display: block; height: 100vh; }
  body.mini-mode .sidebar { width: 100%; height: 100%; border: none; padding: 8px; background: var(--bg-app); }
  body.mini-mode .session-panel { height: 100%; display: flex; flex-direction: column; justify-content: center; background: var(--bg-sidebar); }

  .header {
    height: 52px; background: var(--bg-sidebar); border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; padding: 0 20px;
  }
  .app-identity { display: flex; align-items: center; gap: 10px; }
  .app-badge {
    width: 26px; height: 26px; background: var(--primary); border-radius: 6px;
    display: flex; align-items: center; justify-content: center;
    font-family: 'Inter', sans-serif; font-weight: 700; font-size: 12px; color: #fff;
  }
  .app-title { font-family: 'Inter', sans-serif; font-weight: 600; font-size: 14px; }

  .workspace { display: flex; flex: 1; overflow: hidden; }
  .sidebar {
    width: 242px; background: var(--bg-sidebar); border-inline-end: 1px solid var(--border);
    padding: 12px 10px; display: flex; flex-direction: column; justify-content: space-between;
  }
  .nav-section-label { font-size: 11px; font-weight: 600; color: var(--text-muted); padding: 0 10px 5px; }
  .nav-list { display: flex; flex-direction: column; gap: 2px; }
  .nav-btn {
    background: transparent; border: 1px solid transparent; color: var(--text-secondary);
    padding: 7px 10px; border-radius: 6px; text-align: start; font-size: 12px; font-weight: 500;
    cursor: pointer; display: flex; align-items: center; gap: 8px; transition: all 0.15s ease;
  }
  .nav-btn:hover { background: var(--bg-surface); color: var(--text-primary); }
  .nav-btn.active { background: var(--bg-surface); border-color: var(--border); color: var(--text-primary); font-weight: 600; }
  .nav-btn.active svg { color: var(--primary); }

  .session-panel { background: var(--bg-app); border: 1px solid var(--border); border-radius: 8px; padding: 9px; }
  .session-head { display: flex; justify-content: space-between; align-items: center; font-size: 11px; color: var(--text-secondary); margin-bottom: 6px; }
  .pin-mini-btn {
    background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
    padding: 2px 7px; border-radius: 4px; font-size: 10px; font-weight: 600; cursor: pointer;
    display: flex; align-items: center; gap: 4px; transition: 0.15s;
  }
  .pin-mini-btn.active { background: rgba(237, 108, 2, 0.15); border-color: var(--primary); color: var(--primary); }
  .session-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; margin-bottom: 5px; }
  .score-btn {
    background: var(--bg-surface); border: 1px solid var(--border); border-radius: 6px;
    padding: 5px 2px; text-align: center; cursor: pointer; transition: transform 0.12s ease;
  }
  .score-btn:active { transform: scale(0.96); }
  .score-val { font-family: 'Inter', sans-serif; font-size: 15px; font-weight: 700; line-height: 1.1; }
  .score-lbl { font-size: 10px; color: var(--text-muted); margin-top: 2px; }
  .sub-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 5px; margin-bottom: 6px; }
  .sub-btn {
    background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary);
    border-radius: 4px; height: 20px; font-size: 10px; cursor: pointer;
  }
  .sub-btn:hover { background: var(--bg-hover); color: var(--text-primary); }

  .main-view { flex: 1; padding: 20px 24px; overflow-y: auto; }
  .page { display: none; animation: pageFade 0.2s ease-out forwards; }
  .page.active { display: block; }
  @keyframes pageFade { from { opacity: 0; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
  @keyframes popIn { 0% { opacity: 0; transform: scale(0.88); } 100% { opacity: 1; transform: scale(1); } }
  .pop-in { animation: popIn 0.22s ease-out; }

  .page-header {
    display: flex; justify-content: space-between; align-items: flex-start;
    margin-bottom: 16px; padding-bottom: 10px; border-bottom: 1px solid var(--border);
  }
  .page-title { font-size: 16.5px; font-weight: 700; }
  .page-desc { font-size: 11.5px; color: var(--text-secondary); margin-top: 3px; }
  .btn-group { display: flex; gap: 8px; flex-wrap: wrap; }
  .btn-solid {
    background: var(--primary); color: #fff; border: none; height: 32px; padding: 0 14px;
    border-radius: 6px; font-weight: 600; font-size: 12px; cursor: pointer;
    display: flex; align-items: center; gap: 6px; transition: background 0.15s ease;
  }
  .btn-solid:hover { opacity: 0.9; }
  .btn-outline {
    background: var(--bg-surface); color: var(--text-primary); border: 1px solid var(--border);
    height: 32px; padding: 0 11px; border-radius: 6px; font-weight: 500; font-size: 12px; cursor: pointer;
  }
  .btn-outline:hover { background: var(--bg-hover); border-color: var(--border-light); }

  .notice-banner {
    background: rgba(245, 158, 11, 0.08); border: 1px solid rgba(245, 158, 11, 0.35);
    color: var(--amber); border-radius: 8px; padding: 9px 14px; margin-bottom: 12px; font-size: 11.5px;
  }

  .path-banner {
    background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px;
    padding: 9px 14px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;
  }
  .path-text { font-family: 'Inter', sans-serif; font-size: 11.5px; color: var(--text-secondary); direction: ltr; text-align: left; }

  .server-list { display: flex; flex-direction: column; gap: 8px; }
  .server-item {
    background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px;
    padding: 11px 15px; display: flex; justify-content: space-between; align-items: center;
  }
  .server-item.blocked { border-color: rgba(239, 68, 68, 0.5); background: rgba(239, 68, 68, 0.04); }
  .srv-meta { display: flex; align-items: center; gap: 12px; }
  .srv-tag {
    font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 600; color: var(--text-secondary);
    background: var(--bg-app); border: 1px solid var(--border); padding: 4px 8px; border-radius: 5px;
  }
  .srv-name { font-family: 'Inter', sans-serif; font-weight: 600; font-size: 13px; }
  .srv-note { font-size: 11px; color: var(--text-muted); margin-top: 2px; }
  .srv-actions { display: flex; align-items: center; gap: 10px; }
  .latency-readout {
    font-family: 'Inter', sans-serif; font-size: 12px; font-weight: 600; min-width: 72px;
    text-align: center; padding: 4px 8px; border-radius: 5px; background: var(--bg-app);
    border: 1px solid var(--border); color: var(--text-secondary);
  }

  .metric-box { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
  .metric-label { font-size: 11px; color: var(--text-secondary); margin-bottom: 3px; }
  .metric-value { font-family: 'Inter', sans-serif; font-size: 19px; font-weight: 700; color: var(--green); }

  .data-table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .data-table th, .data-table td { padding: 7px 10px; border-bottom: 1px solid var(--border); text-align: start; }
  .data-table th { color: var(--text-muted); font-weight: 600; background: var(--bg-app); }

  .pick-display { background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 16px; text-align: center; margin-bottom: 12px; }
  .pick-role { font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 700; letter-spacing: 1.5px; color: var(--primary); }
  .pick-hero { font-family: 'Inter', sans-serif; font-size: 30px; font-weight: 700; margin: 4px 0; }
  .pick-objective { font-size: 12px; color: var(--green); min-height: 18px; margin-top: 3px; font-weight: 500; }
  .role-selector { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 12px; }
  .role-opt { background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-primary); height: 34px; border-radius: 6px; font-weight: 600; font-size: 12px; cursor: pointer; }
  .role-opt.all-roles { border-color: var(--primary); color: var(--primary); }

  .profile-bar {
    background: var(--bg-app); border: 1px solid var(--border); border-radius: 7px;
    padding: 8px 10px; margin-bottom: 10px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
  }
  .roster-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
  .tabs { display: flex; gap: 4px; flex-wrap: wrap; }
  .tab { background: transparent; border: 1px solid transparent; color: var(--text-secondary); padding: 4px 9px; border-radius: 5px; font-size: 11.5px; cursor: pointer; }
  .tab.active { background: var(--bg-surface); border-color: var(--border); color: var(--text-primary); font-weight: 600; }

  .roster-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(126px, 1fr)); gap: 5px; max-height: 180px; overflow-y: auto; padding-inline-end: 4px; }
  .hero-cell {
    background: var(--bg-surface); border: 1px solid var(--border); padding: 6px 9px;
    border-radius: 6px; font-family: 'Inter', sans-serif; font-size: 11.5px;
    display: flex; justify-content: space-between; align-items: center; cursor: pointer;
  }
  .hero-cell.excluded { opacity: 0.45; text-decoration: line-through; border-color: rgba(239, 68, 68, 0.4); }
  .role-pip { width: 6px; height: 6px; border-radius: 50%; }
  .pip-Tank { background: #3B82F6; }
  .pip-DPS { background: #EF4444; }
  .pip-Support { background: #10B981; }

  .counter-controls { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; }
  .search-input, .select-input {
    background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-primary);
    height: 30px; padding: 0 11px; border-radius: 6px; font-size: 12px; outline: none;
  }
  .search-input { width: 185px; user-select: text; }
  .search-input:focus, .select-input:focus { border-color: var(--primary); }

  .counter-chips { display: grid; grid-template-columns: repeat(auto-fill, minmax(132px, 1fr)); gap: 6px; max-height: 165px; overflow-y: auto; margin-bottom: 10px; padding-inline-end: 4px; }
  .c-chip {
    background: var(--bg-surface); border: 1px solid var(--border); padding: 6px 9px;
    border-radius: 6px; font-family: 'Inter', sans-serif; font-size: 11.5px; cursor: pointer;
    display: flex; justify-content: space-between; align-items: center;
  }
  .c-chip:hover, .c-chip.selected { border-color: var(--primary); color: var(--primary); background: var(--bg-hover); }

  .enemy-bar {
    background: var(--bg-app); border: 1px solid var(--border); border-radius: 7px;
    padding: 7px 11px; margin-bottom: 9px; display: flex; justify-content: space-between; align-items: center;
  }
  .enemy-tags { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; }
  .enemy-tag {
    background: rgba(239, 68, 68, 0.15); border: 1px solid rgba(239, 68, 68, 0.4);
    color: #FCA5A5; padding: 3px 8px; border-radius: 5px; font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 600; cursor: pointer;
  }

  .counter-result {
    background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 13px 15px;
    display: flex; flex-direction: column; gap: 8px;
  }
  .c-row { display: flex; justify-content: space-between; padding-bottom: 6px; border-bottom: 1px solid var(--border); }
  .c-row:last-child { border: none; padding: 0; }

  .global-detail-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 6px; }

  .slots-grid { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-bottom: 12px; }
  .slot-card {
    background: var(--bg-surface); border: 1px dashed var(--border-light); border-radius: 8px;
    padding: 9px 7px; text-align: center; cursor: pointer; transition: 0.15s;
  }
  .slot-card.active-slot { border-style: solid; border-color: var(--primary); background: rgba(237, 108, 2, 0.08); }
  .slot-card.filled { border-style: solid; }
  .slot-role { font-family: 'Inter', sans-serif; font-size: 10px; font-weight: 700; color: var(--text-muted); }
  .slot-hero { font-family: 'Inter', sans-serif; font-size: 12px; font-weight: 700; margin-top: 3px; }

  .comp-tabs { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-bottom: 12px; }
  .comp-tab-btn { background: var(--bg-surface); border: 1px solid var(--border); color: var(--text-secondary); padding: 9px; border-radius: 8px; cursor: pointer; text-align: center; }
  .comp-tab-btn.active { border-color: var(--primary); background: rgba(237, 108, 2, 0.1); color: var(--text-primary); }
  .comp-tab-title { font-family: 'Inter', sans-serif; font-weight: 700; font-size: 13.5px; color: var(--primary); }
  .comp-info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 4px; }
  .comp-info-box { background: var(--bg-app); border: 1px solid var(--border); border-radius: 6px; padding: 9px 11px; font-size: 12px; }

  .snackbar {
    position: fixed; bottom: 16px; inset-inline-end: 16px; background: var(--bg-surface);
    border: 1px solid var(--border-light); padding: 9px 14px; border-radius: 6px;
    font-size: 12px; box-shadow: 0 8px 20px rgba(0,0,0,0.45);
    transform: translateY(70px); opacity: 0; transition: all 0.25s ease; z-index: 999;
  }
  .snackbar.visible { transform: translateY(0); opacity: 1; }
  ::-webkit-scrollbar { width: 5px; }
  ::-webkit-scrollbar-thumb { background: #2E3440; border-radius: 4px; }
</style>
</head>
<body>

  <header class="header">
    <div class="app-identity">
      <div class="app-badge">OW</div>
      <span class="app-title">Route & Roster Utility</span>
      <span id="hotkeysHint" style="font-size:10.5px; color:var(--text-muted); margin-inline-start:8px;">[F9 فوز | F10 خسارة | F11 مصغّر]</span>
    </div>
  </header>

  <div class="workspace">
    <aside class="sidebar">
      <div class="nav-container">
        <div class="nav-section-label" data-i18n="nav_label">الأدوات</div>
        <nav class="nav-list">
          <button class="nav-btn active" id="nav-servers" onclick="switchView('servers', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/></svg>
            <span data-i18n="nav_servers">تأخر منطقة AWS (تقريبي)</span>
          </button>
          <button class="nav-btn" id="nav-matches" onclick="switchView('matches', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
            <span data-i18n="nav_matches">سجل المباريات اليومي</span>
          </button>
          <button class="nav-btn" id="nav-heroes" onclick="switchView('heroes', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="8.5" cy="8.5" r="1.5"/><circle cx="15.5" cy="15.5" r="1.5"/></svg>
            <span id="navHeroCount">اختيار الأبطال</span>
          </button>
          <button class="nav-btn" id="nav-herostats" onclick="switchView('herostats', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
            <span data-i18n="nav_herostats">إحصائيات الأبطال</span>
          </button>
          <button class="nav-btn" id="nav-counters" onclick="switchView('counters', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <span data-i18n="nav_counters">مساعد الكاونتر الذكي</span>
          </button>
          <button class="nav-btn" id="nav-builder" onclick="switchView('builder', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>
            <span data-i18n="nav_builder">باني التشكيلة والتناسق</span>
          </button>
          <button class="nav-btn" id="nav-maps" onclick="switchView('maps', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/></svg>
            <span id="navMapCount">خرائط وأفضل الأبطال</span>
          </button>
          <button class="nav-btn" id="nav-comps" onclick="switchView('comps', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>
            <span data-i18n="nav_comps">دليل الخطط (5v5 / 6v6)</span>
          </button>
          <button class="nav-btn" id="nav-settings" onclick="switchView('settings', this)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 1 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 1 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 1 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.604.852.997 1.51 1H21a2 2 0 1 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
            <span data-i18n="nav_settings">الإعدادات</span>
          </button>
        </nav>
      </div>

      <div class="session-panel">
        <div class="session-head">
          <span><span data-i18n="record_lbl">السجل العام</span> (<b id="winRate" style="font-family:'Inter',sans-serif; color:var(--text-primary);">0%</b>)</span>
          <button id="pinRecordBtn" class="pin-mini-btn" onclick="toggleRecordPin()">
            📌 <span id="pinRecordLabel" data-i18n="pin_btn">تثبيت</span>
          </button>
        </div>
        <div class="session-grid">
          <div class="score-btn" onclick="addStat('w')">
            <div class="score-val" id="winCount" style="color: var(--green);">0</div>
            <div class="score-lbl" data-i18n="lbl_win">فوز</div>
          </div>
          <div class="score-btn" onclick="addStat('l')">
            <div class="score-val" id="lossCount" style="color: var(--red);">0</div>
            <div class="score-lbl" data-i18n="lbl_loss">خسارة</div>
          </div>
          <div class="score-btn" onclick="addStat('d')">
            <div class="score-val" id="drawCount" style="color: var(--amber);">0</div>
            <div class="score-lbl" data-i18n="lbl_draw">تعادل</div>
          </div>
        </div>
        <div class="sub-grid">
          <button class="sub-btn" onclick="subStat('w')">-1</button>
          <button class="sub-btn" onclick="subStat('l')">-1</button>
          <button class="sub-btn" onclick="subStat('d')">-1</button>
        </div>
        <button class="btn-outline" style="width:100%; height:24px; font-size:11px;" onclick="resetStats()" data-i18n="btn_reset_stats">إعادة ضبط</button>
      </div>
    </aside>

    <main class="main-view">
      <section id="view-servers" class="page active">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="srv_title">تأخر منطقة AWS (تقريبي)</h1>
            <p class="page-desc" data-i18n="srv_desc">يقيس هذا القسم زمن الاتصال بخدمات AWS الإقليمية فقط، وليس Game Ping الفعلي لخوادم Overwatch</p>
          </div>
          <div class="btn-group">
            <button class="btn-outline" onclick="resetBlocks()" data-i18n="btn_remove_rules">إزالة أي قواعد سابقة</button>
            <button class="btn-solid" onclick="pingAll()" data-i18n="btn_ping_all">فحص التأخر</button>
          </div>
        </div>

        <div class="notice-banner" data-i18n="srv_notice">
          تنويه: ميزة حظر السيرفرات معطّلة مؤقتاً لحين توفر نطاقات IP مؤكدة لخوادم Overwatch.
        </div>

        <div class="path-banner">
          <div>
            <div style="font-size:11px; color:var(--text-muted); margin-bottom:2px;" data-i18n="ow_path_lbl">مسار اللعبة (Overwatch.exe):</div>
            <div class="path-text" id="owPathLabel">جاري البحث عن اللعبة...</div>
          </div>
          <button class="btn-outline" style="height:28px; font-size:11px;" onclick="browseOwExe()" data-i18n="btn_browse">تحديد مسار اللعبة</button>
        </div>

        <div class="server-list">
          <div class="server-item" id="row-me">
            <div class="srv-meta">
              <span class="srv-tag">MES-1</span>
              <div>
                <div class="srv-name">Middle East — Bahrain</div>
                <div class="srv-note">AWS TCP Latency (me-south-1)</div>
              </div>
            </div>
            <div class="srv-actions">
              <span class="latency-readout" id="ping-me">-- ms</span>
            </div>
          </div>

          <div class="server-item" id="row-eu">
            <div class="srv-meta">
              <span class="srv-tag">EUC-1</span>
              <div>
                <div class="srv-name">Europe — Frankfurt / Amsterdam</div>
                <div class="srv-note">AWS TCP Latency (eu-central-1)</div>
              </div>
            </div>
            <div class="srv-actions">
              <span class="latency-readout" id="ping-eu">-- ms</span>
            </div>
          </div>

          <div class="server-item" id="row-na">
            <div class="srv-meta">
              <span class="srv-tag">USE-1</span>
              <div>
                <div class="srv-name">North America — Virginia</div>
                <div class="srv-note">AWS TCP Latency (us-east-1)</div>
              </div>
            </div>
            <div class="srv-actions">
              <span class="latency-readout" id="ping-na">-- ms</span>
            </div>
          </div>

          <div class="server-item" id="row-as">
            <div class="srv-meta">
              <span class="srv-tag">APN-1</span>
              <div>
                <div class="srv-name">Asia — Tokyo / Seoul</div>
                <div class="srv-note">AWS TCP Latency (ap-northeast-1)</div>
              </div>
            </div>
            <div class="srv-actions">
              <span class="latency-readout" id="ping-as">-- ms</span>
            </div>
          </div>
        </div>
      </section>

      <section id="view-matches" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="matches_title">سجل المباريات اليومي (Match History)</h1>
            <p class="page-desc" data-i18n="matches_desc">تتبع آخر 20 مباراة مع البطل والخريطة والنتيجة لمعرفة أدائك</p>
          </div>
          <button class="btn-outline" onclick="clearMatchHistory()" data-i18n="btn_clear_log">مسح السجل</button>
        </div>

        <div class="profile-bar">
          <select id="logResult" class="select-input">
            <option value="فوز">فوز (Win)</option>
            <option value="خسارة">خسارة (Loss)</option>
            <option value="تعادل">تعادل (Draw)</option>
          </select>
          <select id="logHero" class="select-input"></select>
          <select id="logMap" class="select-input"></select>
          <button class="btn-solid" style="height:30px;" onclick="submitMatchLog()" data-i18n="btn_save_match">حفظ المباراة</button>
        </div>

        <div class="counter-result" style="max-height:420px; overflow-y:auto;">
          <table class="data-table">
            <thead><tr><th>Time</th><th>Result</th><th>Hero</th><th>Map</th></tr></thead>
            <tbody id="matchHistoryBody"></tbody>
          </table>
        </div>
      </section>

      <section id="view-heroes" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="heroes_title">الاختيار العشوائي للأبطال والبروفايلات</h1>
            <p class="page-desc" data-i18n="heroes_desc">اضغط على أي بطل لاستبعاده، أو احفظ قوائم الاستبعاد في بروفايل خاص بك</p>
          </div>
          <label style="display:flex; align-items:center; gap:6px; font-size:12px; color:var(--text-secondary); cursor:pointer;">
            <input type="checkbox" id="chalCheck" checked onchange="syncConfig()">
            <span data-i18n="lbl_chal">إرفاق تحدي</span>
          </label>
        </div>

        <div class="pick-display">
          <div class="pick-role" id="resRole">READY</div>
          <div class="pick-hero" id="resHero">—</div>
          <div class="pick-objective" id="resChallenge"></div>
        </div>

        <div class="role-selector">
          <button class="role-opt" id="btnRoleTank" onclick="roll('Tank')">Tank</button>
          <button class="role-opt" id="btnRoleDPS" onclick="roll('DPS')">DPS</button>
          <button class="role-opt" id="btnRoleSupport" onclick="roll('Support')">Support</button>
          <button class="role-opt all-roles" onclick="roll('Flex')" data-i18n="btn_flex">عشوائي متوازن</button>
        </div>

        <div class="profile-bar">
          <input type="text" id="profileNameInput" class="search-input" style="width:155px; height:28px;" placeholder="اسم بروفايل جديد...">
          <button class="btn-outline" style="height:28px; font-size:11px;" onclick="saveCurrentProfile()" data-i18n="btn_save_prof">حفظ البروفايل</button>
          <div id="profilesList" style="display:flex; gap:5px; flex-wrap:wrap;"></div>
        </div>

        <div class="roster-toolbar">
          <div class="tabs">
            <button class="tab active" id="tabHeroAll" onclick="filterHeroes('All', this)">الكل</button>
            <button class="tab" onclick="filterHeroes('Tank', this)">Tank</button>
            <button class="tab" onclick="filterHeroes('DPS', this)">DPS</button>
            <button class="tab" onclick="filterHeroes('Support', this)">Support</button>
          </div>
          <button class="btn-outline" style="height:26px; font-size:11px;" onclick="clearBlacklist()" data-i18n="btn_clear_bl">إلغاء الاستبعاد</button>
        </div>

        <div class="roster-grid" id="heroesGrid"></div>
      </section>

      <section id="view-herostats" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="stats_title">إحصائيات أبطال Overwatch</h1>
            <p class="page-desc" id="globalStatsStatus">اضغط على أي بطل لعرض نسبة الفوز والاختيار من OverFast API</p>
          </div>
          <button class="btn-solid" onclick="loadGlobalStats(true)" data-i18n="btn_refresh_stats">تحديث الإحصائيات</button>
        </div>

        <div class="counter-result" id="globalHeroDetail" style="margin-bottom:12px;">
          <div style="color:var(--text-muted); text-align:center;">اختر بطلاً من القائمة بالأسفل لعرض أرقامه</div>
        </div>

        <div class="counter-controls">
          <div class="tabs">
            <button class="tab active" onclick="sortGlobalStats('pickrate', this)">Pick Rate</button>
            <button class="tab" onclick="sortGlobalStats('winrate', this)">Win Rate</button>
            <button class="tab" onclick="sortGlobalStats('other_rate', this)">Loss Rate</button>
          </div>
          <input type="text" id="globalHeroSearch" class="search-input" placeholder="Search hero..." oninput="renderGlobalStats()">
        </div>

        <div class="counter-result" style="max-height:300px; overflow-y:auto;">
          <table class="data-table">
            <thead>
              <tr><th>Hero</th><th>Win Rate</th><th>Loss Rate</th><th>Pick Rate</th></tr>
            </thead>
            <tbody id="globalStatsBody">
              <tr><td colspan="4" style="text-align:center; color:var(--text-muted);">Loading...</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section id="view-counters" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="counters_title">مساعد الكاونتر الذكي (Smart Counter)</h1>
            <p class="page-desc" data-i18n="counters_desc">اختر بطلاً أو أكثر من الخصم لعرض ترشيحات مضادة مبنية على أسلوب اللعب (ليست مطلقة)</p>
          </div>
        </div>

        <div class="counter-controls">
          <div class="tabs">
            <button class="tab active" id="tabCounterAll" onclick="filterCounters('All', this)">الكل</button>
            <button class="tab" onclick="filterCounters('Tank', this)">Tank</button>
            <button class="tab" onclick="filterCounters('DPS', this)">DPS</button>
            <button class="tab" onclick="filterCounters('Support', this)">Support</button>
          </div>
          <input type="text" id="counterSearch" class="search-input" placeholder="Search enemy hero..." oninput="renderCounters()">
        </div>

        <div class="enemy-bar">
          <div class="enemy-tags" id="selectedEnemiesWrap"><span style="font-size:11.5px; color:var(--text-muted);">اختر أبطال الخصم من الأسفل...</span></div>
          <button class="btn-outline" style="height:26px; font-size:11px;" onclick="clearSelectedEnemies()" data-i18n="btn_clear_sel">مسح الاختيار</button>
        </div>

        <div class="counter-chips" id="counterChips"></div>
        <div class="counter-result" id="counterResult">
          <div style="color:var(--text-muted); text-align:center;">اختر بطلاً من القائمة أعلاه لعرض الترشيحات المضادة</div>
        </div>
      </section>

      <section id="view-builder" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="builder_title">باني التشكيلة وفاحص التناسق (Team Synergy)</h1>
            <p class="page-desc" data-i18n="builder_desc">تقييم تقديري مبني على توافق الأسلوب، وجود Main Healer، الحركة، التغطية الجوية، والـ CC</p>
          </div>
          <div class="btn-group">
            <button class="btn-outline" onclick="clearTeamBuilder()" data-i18n="btn_clear_team">تفريغ</button>
            <button class="btn-solid" onclick="randomSynergyTeam()" data-i18n="btn_rand_team">تشكيلة متناسقة 🎲</button>
          </div>
        </div>

        <div class="slots-grid" id="teamSlotsGrid"></div>
        <div class="counter-chips" id="builderChips" style="max-height:145px;"></div>
        <div class="counter-result" id="synergyResult"></div>
      </section>

      <section id="view-maps" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="maps_title">مساعد اختيار الخريطة (33 خريطة)</h1>
            <p class="page-desc" data-i18n="maps_desc">اختر الخريطة الحالية لعرض أسلوب اللعب المناسب وأقوى الترشيحات فيها</p>
          </div>
        </div>

        <div class="counter-controls">
          <div class="tabs">
            <button class="tab active" onclick="filterMaps('All', this)">All</button>
            <button class="tab" onclick="filterMaps('Control', this)">Control</button>
            <button class="tab" onclick="filterMaps('Hybrid', this)">Hybrid</button>
            <button class="tab" onclick="filterMaps('Escort', this)">Escort</button>
            <button class="tab" onclick="filterMaps('Push', this)">Push</button>
            <button class="tab" onclick="filterMaps('Flashpoint', this)">Flashpoint</button>
            <button class="tab" onclick="filterMaps('Clash / Stadium', this)">Clash / Stadium</button>
          </div>
          <input type="text" id="mapSearch" class="search-input" placeholder="Search map..." oninput="renderMaps()">
        </div>

        <div class="counter-chips" id="mapChips"></div>
        <div class="counter-result" id="mapResult">
          <div style="color:var(--text-muted); text-align:center;">اختر خريطة من القائمة أعلاه لعرض أفضل الأبطال</div>
        </div>
      </section>

      <section id="view-comps" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="comps_title">دليل الخطط والتشكيلات (Team Comps)</h1>
            <p class="page-desc" data-i18n="comps_desc">شرح أساليب اللعب والهيروات المناسبين لكل تشكيلة في 5v5 و 6v6</p>
          </div>
          <div class="tabs" style="background:var(--bg-surface); padding:3px; border-radius:6px; border:1px solid var(--border);">
            <button class="tab active" id="mode5v5Btn" onclick="setCompMode('5v5')">5v5</button>
            <button class="tab" id="mode6v6Btn" onclick="setCompMode('6v6')">6v6</button>
          </div>
        </div>

        <div class="comp-tabs">
          <div class="comp-tab-btn active" id="compBtn-Dive" onclick="selectComp('Dive')"><div class="comp-tab-title">Dive</div><div class="comp-tab-sub">Fast Rush</div></div>
          <div class="comp-tab-btn" id="compBtn-Brawl" onclick="selectComp('Brawl')"><div class="comp-tab-title">Brawl / Rush</div><div class="comp-tab-sub">Close Quarters</div></div>
          <div class="comp-tab-btn" id="compBtn-Poke" onclick="selectComp('Poke')"><div class="comp-tab-title">Poke / Spam</div><div class="comp-tab-sub">Long Range</div></div>
          <div class="comp-tab-btn" id="compBtn-Boop" onclick="selectComp('Boop')"><div class="comp-tab-title">Boop / Env</div><div class="comp-tab-sub">Environmental</div></div>
        </div>

        <div class="counter-result" id="compDetailBox"></div>
      </section>

      <section id="view-settings" class="page">
        <div class="page-header">
          <div>
            <h1 class="page-title" data-i18n="settings_title">إعدادات الأداة</h1>
            <p class="page-desc" data-i18n="settings_desc">تخصيص اللغة، اللون، السلوك، والبيانات المحفوظة</p>
          </div>
        </div>

        <div class="server-list">
          <div class="server-item">
            <div>
              <div class="srv-name" data-i18n="set_lang_title">لغة الواجهة</div>
              <div class="srv-note" data-i18n="set_lang_desc">اختر اللغة والاتجاه (RTL للعربية / LTR للإنجليزية والإسبانية)</div>
            </div>
            <select id="langSelect" class="select-input" onchange="applyAndSavePrefs()">
              <option value="ar">العربية (Arabic)</option>
              <option value="en">English</option>
              <option value="es">Español</option>
            </select>
          </div>

          <div class="server-item">
            <div>
              <div class="srv-name" data-i18n="set_color_title">لون الثيم (Accent Color)</div>
              <div class="srv-note" data-i18n="set_color_desc">تغيير اللون الأساسي للأزرار والتبويبات النشطة</div>
            </div>
            <div style="display:flex; gap:8px; align-items:center;">
              <button class="btn-outline" style="width:26px; height:26px; padding:0; background:#ED6C02;" onclick="setAccent('#ED6C02')"></button>
              <button class="btn-outline" style="width:26px; height:26px; padding:0; background:#3B82F6;" onclick="setAccent('#3B82F6')"></button>
              <button class="btn-outline" style="width:26px; height:26px; padding:0; background:#10B981;" onclick="setAccent('#10B981')"></button>
              <button class="btn-outline" style="width:26px; height:26px; padding:0; background:#8B5CF6;" onclick="setAccent('#8B5CF6')"></button>
              <button class="btn-outline" style="width:26px; height:26px; padding:0; background:#EF4444;" onclick="setAccent('#EF4444')"></button>
              <input type="color" id="accentPicker" value="#ED6C02" onchange="setAccent(this.value)" style="width:28px; height:28px; border:none; background:transparent; cursor:pointer;">
            </div>
          </div>

          <div class="server-item">
            <div>
              <div class="srv-name" data-i18n="set_hints_title">إظهار تلميح الاختصارات</div>
              <div class="srv-note">[F9 / F10 / F11]</div>
            </div>
            <input type="checkbox" id="showHintsCheck" checked onchange="applyAndSavePrefs()" style="width:18px; height:18px; cursor:pointer;">
          </div>

          <div class="server-item">
            <div>
              <div class="srv-name" data-i18n="set_autoping_title">فحص تأخر AWS تلقائياً عند التشغيل</div>
              <div class="srv-note" data-i18n="set_autoping_desc">يعطل الفحص التلقائي إذا كنت تفضل فحصاً يدوياً</div>
            </div>
            <input type="checkbox" id="autoPingCheck" checked onchange="applyAndSavePrefs()" style="width:18px; height:18px; cursor:pointer;">
          </div>

          <div class="server-item">
            <div>
              <div class="srv-name" data-i18n="set_data_title">إدارة البيانات</div>
              <div class="srv-note" data-i18n="set_data_desc">افتح مجلد ملفات الإعدادات أو أعد ضبط الأداة</div>
            </div>
            <div class="btn-group">
              <button class="btn-outline" onclick="safeCall('open_config_folder')" data-i18n="btn_open_folder">فتح المجلد</button>
              <button class="btn-outline" style="color:var(--red); border-color:rgba(239,68,68,0.4);" onclick="resetAppSettings()" data-i18n="btn_reset_all">استعادة الافتراضي</button>
            </div>
          </div>
        </div>
      </section>
    </main>
  </div>

  <div class="snackbar" id="toast"></div>

<script>
  const I18N = {
    ar: {
      dir: "rtl",
      nav_label: "الأدوات",
      nav_servers: "تأخر منطقة AWS (تقريبي)",
      nav_matches: "سجل المباريات اليومي",
      nav_herostats: "إحصائيات الأبطال",
      nav_counters: "مساعد الكاونتر الذكي",
      nav_builder: "باني التشكيلة والتناسق",
      nav_comps: "دليل الخطط (5v5 / 6v6)",
      nav_settings: "الإعدادات",
      record_lbl: "السجل العام",
      pin_btn: "تثبيت",
      unpin_btn: "رجوع",
      lbl_win: "فوز",
      lbl_loss: "خسارة",
      lbl_draw: "تعادل",
      btn_reset_stats: "إعادة ضبط",
      srv_title: "تأخر منطقة AWS (تقريبي)",
      srv_desc: "يقيس هذا القسم زمن الاتصال بخدمات AWS الإقليمية فقط، وليس Game Ping الفعلي لخوادم Overwatch",
      btn_remove_rules: "إزالة أي قواعد سابقة",
      btn_ping_all: "فحص التأخر",
      srv_notice: "تنويه: ميزة حظر السيرفرات معطّلة مؤقتاً لحين توفر نطاقات IP مؤكدة لخوادم Overwatch.",
      ow_path_lbl: "مسار اللعبة (Overwatch.exe):",
      btn_browse: "تحديد مسار اللعبة",
      matches_title: "سجل المباريات اليومي (Match History)",
      matches_desc: "تتبع آخر 20 مباراة مع البطل والخريطة والنتيجة لمعرفة أدائك",
      btn_clear_log: "مسح السجل",
      btn_save_match: "حفظ المباراة",
      heroes_title: "الاختيار العشوائي للأبطال والبروفايلات",
      heroes_desc: "اضغط على أي بطل لاستبعاده، أو احفظ قوائم الاستبعاد في بروفايل خاص بك",
      lbl_chal: "إرفاق تحدي",
      btn_flex: "عشوائي متوازن",
      btn_save_prof: "حفظ البروفايل",
      btn_clear_bl: "إلغاء الاستبعاد",
      stats_title: "إحصائيات أبطال Overwatch",
      btn_refresh_stats: "تحديث الإحصائيات",
      counters_title: "مساعد الكاونتر الذكي (Smart Counter)",
      counters_desc: "اختر بطلاً أو أكثر من الخصم لعرض ترشيحات مضادة مبنية على أسلوب اللعب (ليست مطلقة)",
      btn_clear_sel: "مسح الاختيار",
      builder_title: "باني التشكيلة وفاحص التناسق (Team Synergy)",
      builder_desc: "تقييم تقديري مبني على توافق الأسلوب، وجود Main Healer، الحركة، التغطية الجوية، والـ CC",
      btn_clear_team: "تفريغ",
      btn_rand_team: "تشكيلة متناسقة 🎲",
      maps_title: "مساعد اختيار الخريطة (33 خريطة)",
      maps_desc: "اختر الخريطة الحالية لعرض أسلوب اللعب المناسب وأقوى الترشيحات فيها",
      comps_title: "دليل الخطط والتشكيلات (Team Comps)",
      comps_desc: "شرح أساليب اللعب والهيروات المناسبين لكل تشكيلة في 5v5 و 6v6",
      settings_title: "إعدادات الأداة",
      settings_desc: "تخصيص اللغة، اللون، السلوك، والبيانات المحفوظة",
      set_lang_title: "لغة الواجهة",
      set_lang_desc: "اختر اللغة والاتجاه (RTL للعربية / LTR للإنجليزية والإسبانية)",
      set_color_title: "لون الثيم (Accent Color)",
      set_color_desc: "تغيير اللون الأساسي للأزرار والتبويبات النشطة",
      set_hints_title: "إظهار تلميح الاختصارات",
      set_autoping_title: "فحص تأخر AWS تلقائياً عند التشغيل",
      set_autoping_desc: "يعطل الفحص التلقائي إذا كنت تفضل فحصاً يدوياً",
      set_data_title: "إدارة البيانات",
      set_data_desc: "افتح مجلد ملفات الإعدادات أو أعد ضبط الأداة",
      btn_open_folder: "فتح المجلد",
      btn_reset_all: "استعادة الافتراضي",
      saved_msg: "تم حفظ الإعدادات",
      hotkeys_hint: "[F9 فوز | F10 خسارة | F11 مصغّر]"
    },
    en: {
      dir: "ltr",
      nav_label: "Tools",
      nav_servers: "AWS Region Latency",
      nav_matches: "Daily Match History",
      nav_herostats: "Global Hero Stats",
      nav_counters: "Smart Counter Helper",
      nav_builder: "Team Synergy Builder",
      nav_comps: "Comp Guides (5v5 / 6v6)",
      nav_settings: "Settings",
      record_lbl: "Record",
      pin_btn: "Pin",
      unpin_btn: "Back",
      lbl_win: "Win",
      lbl_loss: "Loss",
      lbl_draw: "Draw",
      btn_reset_stats: "Reset",
      srv_title: "AWS Region Latency (Approx.)",
      srv_desc: "Measures TCP latency to AWS regional endpoints only, not actual Overwatch game ping",
      btn_remove_rules: "Remove Old Rules",
      btn_ping_all: "Check Latency",
      srv_notice: "Note: Server blocking is temporarily disabled until verified Overwatch IPs are available.",
      ow_path_lbl: "Game Path (Overwatch.exe):",
      btn_browse: "Select Game Path",
      matches_title: "Daily Match History",
      matches_desc: "Track your last 20 matches with hero, map, and result",
      btn_clear_log: "Clear Log",
      btn_save_match: "Save Match",
      heroes_title: "Hero Randomizer & Profiles",
      heroes_desc: "Click any hero to exclude, or save exclusion lists as profiles",
      lbl_chal: "Include Challenge",
      btn_flex: "Flex Random",
      btn_save_prof: "Save Profile",
      btn_clear_bl: "Clear Exclusions",
      stats_title: "Overwatch Hero Statistics",
      btn_refresh_stats: "Refresh Stats",
      counters_title: "Smart Counter Helper",
      counters_desc: "Select enemy heroes to see playstyle-based counter suggestions",
      btn_clear_sel: "Clear Selection",
      builder_title: "Team Synergy Builder",
      builder_desc: "Estimated score based on style, Main Healer, mobility, hitscan, and CC",
      btn_clear_team: "Clear",
      btn_rand_team: "Random Synergy 🎲",
      maps_title: "Map Guide (33 Maps)",
      maps_desc: "Pick a map to see the best playstyle and recommended heroes",
      comps_title: "Team Comp Guides",
      comps_desc: "Overview of strategies and hero pools for 5v5 and 6v6",
      settings_title: "App Settings",
      settings_desc: "Customize language, accent color, behavior, and saved data",
      set_lang_title: "Interface Language",
      set_lang_desc: "Choose language and layout direction (RTL/LTR)",
      set_color_title: "Accent Color",
      set_color_desc: "Change the primary color for buttons and active tabs",
      set_hints_title: "Show Hotkeys Hint",
      set_autoping_title: "Auto-check AWS latency on startup",
      set_autoping_desc: "Disable if you prefer checking manually",
      set_data_title: "Data Management",
      set_data_desc: "Open config folder or reset all settings",
      btn_open_folder: "Open Folder",
      btn_reset_all: "Reset Defaults",
      saved_msg: "Settings saved",
      hotkeys_hint: "[F9 Win | F10 Loss | F11 Mini]"
    },
    es: {
      dir: "ltr",
      nav_label: "Herramientas",
      nav_servers: "Latencia AWS (Aprox.)",
      nav_matches: "Historial de Partidas",
      nav_herostats: "Estadísticas Globales",
      nav_counters: "Asistente de Counters",
      nav_builder: "Constructor de Equipo",
      nav_comps: "Guías de Comps (5v5/6v6)",
      nav_settings: "Ajustes",
      record_lbl: "Registro",
      pin_btn: "Fijar",
      unpin_btn: "Volver",
      lbl_win: "Victoria",
      lbl_loss: "Derrota",
      lbl_draw: "Empate",
      btn_reset_stats: "Reiniciar",
      srv_title: "Latencia de Región AWS (Aprox.)",
      srv_desc: "Mide la latencia TCP a AWS, no el ping real de los servidores de Overwatch",
      btn_remove_rules: "Eliminar Reglas",
      btn_ping_all: "Medir Latencia",
      srv_notice: "Nota: El bloqueo de servidores está desactivado temporalmente.",
      ow_path_lbl: "Ruta del juego (Overwatch.exe):",
      btn_browse: "Seleccionar Ruta",
      matches_title: "Historial de Partidas",
      matches_desc: "Registra tus últimas 20 partidas con héroe, mapa y resultado",
      btn_clear_log: "Borrar Historial",
      btn_save_match: "Guardar Partida",
      heroes_title: "Héroe Aleatorio y Perfiles",
      heroes_desc: "Haz clic en un héroe para excluirlo o guarda tus perfiles",
      lbl_chal: "Incluir Desafío",
      btn_flex: "Flex Aleatorio",
      btn_save_prof: "Guardar Perfil",
      btn_clear_bl: "Limpiar Exclusiones",
      stats_title: "Estadísticas de Héroes",
      btn_refresh_stats: "Actualizar",
      counters_title: "Asistente de Counters",
      counters_desc: "Selecciona héroes enemigos para ver sugerencias de counter",
      btn_clear_sel: "Limpiar Selección",
      builder_title: "Constructor de Sinergia",
      builder_desc: "Evaluación estimada basada en estilo, curación, movilidad y CC",
      btn_clear_team: "Limpiar",
      btn_rand_team: "Equipo Aleatorio 🎲",
      maps_title: "Guía de Mapas (33 Mapas)",
      maps_desc: "Elige un mapa para ver el mejor estilo y héroes recomendados",
      comps_title: "Guías de Composiciones",
      comps_desc: "Explicación de estrategias y héroes para 5v5 y 6v6",
      settings_title: "Configuración",
      settings_desc: "Personaliza el idioma, color, comportamiento y datos",
      set_lang_title: "Idioma de la interfaz",
      set_lang_desc: "Elige el idioma y la dirección (RTL/LTR)",
      set_color_title: "Color de acento",
      set_color_desc: "Cambia el color principal de botones y pestañas",
      set_hints_title: "Mostrar atajos en la barra",
      set_autoping_title: "Medir latencia AWS al iniciar",
      set_autoping_desc: "Desactívalo si prefieres hacerlo manualmente",
      set_data_title: "Gestión de datos",
      set_data_desc: "Abrir carpeta de configuración o restablecer",
      btn_open_folder: "Abrir carpeta",
      btn_reset_all: "Restablecer",
      saved_msg: "Ajustes guardados",
      hotkeys_hint: "[F9 Victoria | F10 Derrota | F11 Mini]"
    }
  };

  let heroesData = {};
  let heroTagsData = {};
  let countersData = {};
  let mapsData = {};
  let strategiesData = {};
  let profilesData = {};
  let matchHistoryData = [];
  let globalStatsData = [];
  let globalSortKey = 'pickrate';
  let blacklist = new Set();
  let selectedEnemies = [];
  let teamSlots = [
    { role: 'Tank', hero: '' },
    { role: 'DPS', hero: '' },
    { role: 'DPS', hero: '' },
    { role: 'Support', hero: '' },
    { role: 'Support', hero: '' }
  ];
  let activeSlotIdx = 0;

  let currentFilter = 'All';
  let currentCounterFilter = 'All';
  let currentMapFilter = 'All';
  let currentCompKey = 'Dive';
  let currentCompMode = '5v5';
  let wins = 0;
  let losses = 0;
  let draws = 0;

  function applyLanguage(lang) {
    const dict = I18N[lang] || I18N.ar;
    document.documentElement.lang = lang;
    document.documentElement.dir = dict.dir;
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });
    const hintEl = document.getElementById('hotkeysHint');
    if (hintEl) hintEl.textContent = dict.hotkeys_hint;
  }

  function setAccent(color) {
    document.documentElement.style.setProperty('--primary', color);
    document.documentElement.style.setProperty('--primary-hover', color);
    document.getElementById('accentPicker').value = color;
    applyAndSavePrefs();
  }

  async function applyAndSavePrefs() {
    const lang = document.getElementById('langSelect').value;
    const color = document.getElementById('accentPicker').value;
    const showHints = document.getElementById('showHintsCheck').checked;
    const autoPing = document.getElementById('autoPingCheck').checked;

    applyLanguage(lang);
    document.documentElement.style.setProperty('--primary', color);
    document.getElementById('hotkeysHint').style.display = showHints ? 'inline' : 'none';

    const res = await safeCall('save_app_prefs', lang, color, showHints, autoPing);
    if (res && res.ok) showToast((I18N[lang] || I18N.ar).saved_msg);
  }

  async function resetAppSettings() {
    if (!confirm('هل أنت متأكد من استعادة كافة الإعدادات الافتراضية؟ / Reset all settings?')) return;
    const res = await safeCall('reset_all_settings');
    if (res && res.ok) location.reload();
  }

  async function safeCall(method, ...args) {
    try {
      return await pywebview.api[method](...args);
    } catch (err) {
      showToast(`خطأ في الاتصال بالنظام (${method})`);
      return null;
    }
  }

  function applyBlockedServersUI(blockedMap) {
    if (!blockedMap) return;
    Object.entries(blockedMap).forEach(([k, isBlocked]) => {
      const row = document.getElementById('row-' + k);
      if (row) row.classList.toggle('blocked', !!isBlocked);
    });
  }

  function fisherYatesShuffle(arr) {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }

  window.addEventListener('pywebviewready', async () => {
    const data = await safeCall('get_init_data');
    if (!data) return;

    heroesData = data.heroes || {};
    heroTagsData = data.hero_tags || {};
    countersData = data.counters || {};
    mapsData = data.maps || {};
    strategiesData = data.strategies || {};
    profilesData = data.profiles || {};
    matchHistoryData = data.match_history || [];
    blacklist = new Set(data.blacklist || []);
    wins = data.wins || 0;
    losses = data.losses || 0;
    draws = data.draws || 0;
    document.getElementById('chalCheck').checked = data.use_challenges;

    const savedLang = data.lang || 'ar';
    const savedColor = data.accent_color || '#ED6C02';
    const showHints = data.show_hotkeys_hint !== false;
    document.getElementById('langSelect').value = savedLang;
    document.getElementById('accentPicker').value = savedColor;
    document.getElementById('showHintsCheck').checked = showHints;
    document.getElementById('autoPingCheck').checked = data.auto_ping_on_start !== false;
    document.documentElement.style.setProperty('--primary', savedColor);
    document.getElementById('hotkeysHint').style.display = showHints ? 'inline' : 'none';
    applyLanguage(savedLang);

    updateOwPathDisplay(data.ow_path);

    const tCount = (heroesData.Tank || []).length;
    const dCount = (heroesData.DPS || []).length;
    const sCount = (heroesData.Support || []).length;
    const totalCount = tCount + dCount + sCount;
    const mapCount = Object.keys(mapsData).length;

    document.getElementById('navHeroCount').innerText = `Heroes (${totalCount})`;
    document.getElementById('navMapCount').innerText = `Maps (${mapCount})`;
    document.getElementById('btnRoleTank').innerText = `Tank (${tCount})`;
    document.getElementById('btnRoleDPS').innerText = `DPS (${dCount})`;
    document.getElementById('btnRoleSupport').innerText = `Support (${sCount})`;
    document.getElementById('tabHeroAll').innerText = `All (${totalCount})`;
    document.getElementById('tabCounterAll').innerText = `All (${totalCount})`;

    populateMatchSelects();
    applyBlockedServersUI(data.blocked_servers);

    renderStats();
    renderMatchHistory();
    renderProfiles();
    renderHeroes();
    renderCounters();
    renderTeamBuilder();
    renderMaps();
    selectComp('Dive');
    if (data.auto_ping_on_start !== false) pingAll();
    loadGlobalStats(false);
  });

  function populateMatchSelects() {
    const hSel = document.getElementById('logHero');
    hSel.innerHTML = '';
    Object.values(heroesData).flat().sort().forEach(h => {
      const opt = document.createElement('option');
      opt.value = h;
      opt.textContent = h;
      hSel.appendChild(opt);
    });

    const mSel = document.getElementById('logMap');
    mSel.innerHTML = '';
    Object.keys(mapsData).sort().forEach(m => {
      const opt = document.createElement('option');
      opt.value = m;
      opt.textContent = m;
      mSel.appendChild(opt);
    });
  }

  function renderMatchHistory() {
    const body = document.getElementById('matchHistoryBody');
    body.innerHTML = '';
    if (!matchHistoryData.length) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 4;
      td.style.textAlign = 'center';
      td.style.color = 'var(--text-muted)';
      td.textContent = 'No matches recorded yet';
      tr.appendChild(td);
      body.appendChild(tr);
      return;
    }
    matchHistoryData.forEach(m => {
      const tr = document.createElement('tr');
      const tdTime = document.createElement('td');
      tdTime.style.fontFamily = "'Inter',sans-serif";
      tdTime.textContent = m.time || '';

      const tdRes = document.createElement('td');
      tdRes.style.fontWeight = '700';
      tdRes.textContent = m.result || '';
      tdRes.style.color = m.result === 'فوز' ? 'var(--green)' : (m.result === 'خسارة' ? 'var(--red)' : 'var(--amber)');

      const tdHero = document.createElement('td');
      tdHero.style.fontFamily = "'Inter',sans-serif";
      tdHero.textContent = m.hero || '—';

      const tdMap = document.createElement('td');
      tdMap.style.fontFamily = "'Inter',sans-serif";
      tdMap.textContent = m.map || '—';

      tr.append(tdTime, tdRes, tdHero, tdMap);
      body.appendChild(tr);
    });
  }

  async function submitMatchLog() {
    const result = document.getElementById('logResult').value;
    const hero = document.getElementById('logHero').value;
    const mapName = document.getElementById('logMap').value;
    const res = await safeCall('add_match_log', result, hero, mapName);
    if (!res || !res.ok) {
      showToast((res && res.msg) ? res.msg : 'Error saving match');
      return;
    }
    matchHistoryData = res.match_history || [];
    renderMatchHistory();
    if (result === 'فوز') await addStat('w');
    else if (result === 'خسارة') await addStat('l');
    else await addStat('d');
    showToast(`Saved (${result} - ${hero})`);
  }

  async function clearMatchHistory() {
    if (!confirm('Clear match history?')) return;
    const res = await safeCall('clear_match_history');
    if (!res || !res.ok) return;
    matchHistoryData = [];
    renderMatchHistory();
    showToast('History cleared');
  }

  function updateOwPathDisplay(path) {
    const el = document.getElementById('owPathLabel');
    if (path) {
      el.innerText = path;
      el.style.color = 'var(--green)';
    } else {
      el.innerText = 'Not set — click Select Game Path';
      el.style.color = 'var(--amber)';
    }
  }

  async function browseOwExe() {
    const res = await safeCall('select_ow_exe');
    if (!res) return;
    if (res.ok && res.path) updateOwPathDisplay(res.path);
    if (res.msg) showToast(res.msg);
  }

  async function loadGlobalStats(notify) {
    const statusEl = document.getElementById('globalStatsStatus');
    const res = await safeCall('fetch_global_hero_stats');
    if (!res || !res.ok) {
      statusEl.innerText = (res && res.msg) ? res.msg : 'Failed to fetch data';
      if (notify && res && res.msg) showToast(res.msg);
      return;
    }
    globalStatsData = res.stats || [];
    const regionLabel = res.region_label || 'General';
    statusEl.innerText = res.source === 'live'
      ? `Live from OverFast API (${regionLabel})`
      : `Cached copy (${regionLabel})`;
    renderGlobalStats();
    if (notify) showToast(res.source === 'live' ? 'Stats updated' : 'Showing cached stats');
  }

  function sortGlobalStats(key, btn) {
    globalSortKey = key;
    btn.parentElement.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    renderGlobalStats();
  }

  function showGlobalHeroDetail(heroId) {
    const h = globalStatsData.find(x => (x.hero || x.id) === heroId);
    if (!h) return;
    const container = document.getElementById('globalHeroDetail');
    container.innerHTML = '';

    const title = document.createElement('div');
    title.style.cssText = "font-family:'Inter',sans-serif; font-weight:700; font-size:16px; color:var(--primary); text-transform:capitalize;";
    title.textContent = String(h.hero || h.id || '');

    const grid = document.createElement('div');
    grid.className = 'global-detail-grid';

    const makeBox = (label, value, color) => {
      const box = document.createElement('div');
      box.className = 'metric-box';
      const lbl = document.createElement('div');
      lbl.className = 'metric-label';
      lbl.textContent = label;
      const val = document.createElement('div');
      val.className = 'metric-value';
      val.style.color = color;
      val.textContent = value;
      box.append(lbl, val);
      return box;
    };

    const wr = Number(h.winrate || 0).toFixed(2);
    const orate = Number(h.other_rate !== undefined ? h.other_rate : Math.max(0, 100 - wr)).toFixed(2);
    const pr = Number(h.pickrate || 0).toFixed(2);

    grid.append(
      makeBox('Win Rate', `${wr}%`, 'var(--green)'),
      makeBox('Loss Rate', `${orate}%`, 'var(--red)'),
      makeBox('Pick Rate', `${pr}%`, 'var(--amber)')
    );
    container.append(title, grid);
  }

  function renderGlobalStats() {
    const body = document.getElementById('globalStatsBody');
    const query = document.getElementById('globalHeroSearch').value.toLowerCase().trim();
    const list = [...globalStatsData]
      .filter(h => !query || String(h.hero || h.id || '').toLowerCase().includes(query))
      .sort((a, b) => Number(b[globalSortKey] || 0) - Number(a[globalSortKey] || 0));

    body.innerHTML = '';
    if (!list.length) {
      const tr = document.createElement('tr');
      const td = document.createElement('td');
      td.colSpan = 4;
      td.style.textAlign = 'center';
      td.style.color = 'var(--text-muted)';
      td.textContent = 'No data available';
      tr.appendChild(td);
      body.appendChild(tr);
      return;
    }

    list.forEach(h => {
      const id = String(h.hero || h.id || '');
      const wr = Number(h.winrate || 0).toFixed(2);
      const orate = Number(h.other_rate !== undefined ? h.other_rate : Math.max(0, 100 - wr)).toFixed(2);
      const pr = Number(h.pickrate || 0).toFixed(2);
      const tr = document.createElement('tr');
      tr.style.cursor = 'pointer';
      tr.addEventListener('click', () => showGlobalHeroDetail(id));

      const tdName = document.createElement('td');
      tdName.style.cssText = "font-family:'Inter',sans-serif; font-weight:600; text-transform:capitalize;";
      tdName.textContent = id;

      const tdWr = document.createElement('td');
      tdWr.style.cssText = "font-family:'Inter',sans-serif; color:var(--green);";
      tdWr.textContent = `${wr}%`;

      const tdOr = document.createElement('td');
      tdOr.style.cssText = "font-family:'Inter',sans-serif; color:var(--red);";
      tdOr.textContent = `${orate}%`;

      const tdPr = document.createElement('td');
      tdPr.style.cssText = "font-family:'Inter',sans-serif; color:var(--amber);";
      tdPr.textContent = `${pr}%`;

      tr.append(tdName, tdWr, tdOr, tdPr);
      body.appendChild(tr);
    });
  }

  function renderProfiles() {
    const wrap = document.getElementById('profilesList');
    wrap.innerHTML = '';
    const names = Object.keys(profilesData);
    if (names.length === 0) {
      const empty = document.createElement('span');
      empty.style.fontSize = '11px';
      empty.style.color = 'var(--text-muted)';
      empty.textContent = 'No saved profiles';
      wrap.appendChild(empty);
      return;
    }
    names.forEach(n => {
      const chip = document.createElement('span');
      chip.className = 'c-chip';
      chip.style.padding = '3px 8px';
      chip.style.gap = '6px';
      chip.style.fontSize = '11px';

      const nameSpan = document.createElement('span');
      nameSpan.textContent = n;
      nameSpan.addEventListener('click', () => loadProfile(n));

      const delSpan = document.createElement('span');
      delSpan.textContent = '✕';
      delSpan.style.color = 'var(--red)';
      delSpan.addEventListener('click', (e) => {
        e.stopPropagation();
        deleteProfile(n);
      });

      chip.appendChild(nameSpan);
      chip.appendChild(delSpan);
      wrap.appendChild(chip);
    });
  }

  async function saveCurrentProfile() {
    const input = document.getElementById('profileNameInput');
    const name = input.value.trim();
    const useChal = document.getElementById('chalCheck').checked;
    const res = await safeCall('save_profile', name, Array.from(blacklist), useChal);
    if (!res) return;
    if (res.ok) {
      profilesData = res.profiles;
      input.value = '';
      renderProfiles();
    }
    if (res.msg) showToast(res.msg);
  }

  function loadProfile(name) {
    const p = profilesData[name];
    if (!p) return;
    blacklist = new Set(p.blacklist || []);
    document.getElementById('chalCheck').checked = !!p.use_challenges;
    syncConfig();
    renderHeroes();
    showToast(`Profile loaded (${name})`);
  }

  async function deleteProfile(name) {
    const res = await safeCall('delete_profile', name);
    if (!res) return;
    profilesData = res.profiles || {};
    renderProfiles();
    if (res.msg) showToast(res.msg);
  }

  function renderTeamBuilder() {
    const slotsWrap = document.getElementById('teamSlotsGrid');
    slotsWrap.innerHTML = teamSlots.map((s, idx) => {
      const isAct = idx === activeSlotIdx;
      const isFilled = s.hero !== '';
      return `
        <div class="slot-card ${isAct ? 'active-slot' : ''} ${isFilled ? 'filled' : ''}" onclick="selectBuilderSlot(${idx})">
          <div class="slot-role">${s.role}</div>
          <div class="slot-hero" style="color:${isFilled ? 'var(--text-primary)' : 'var(--text-muted)'}">${s.hero || 'Select Hero'}</div>
        </div>
      `;
    }).join('');

    const currentRole = teamSlots[activeSlotIdx].role;
    const chipsWrap = document.getElementById('builderChips');
    const usedHeroes = new Set(teamSlots.map(s => s.hero));
    chipsWrap.innerHTML = '';

    (heroesData[currentRole] || []).forEach(hero => {
      const chip = document.createElement('div');
      const isSelected = teamSlots[activeSlotIdx].hero === hero;
      const isUsedElsewhere = !isSelected && usedHeroes.has(hero);
      chip.className = 'c-chip' + (isSelected ? ' selected' : '');
      if (isUsedElsewhere) chip.style.opacity = '0.4';
      chip.innerHTML = `<span>${hero}</span><span class="role-pip pip-${currentRole}"></span>`;
      chip.onclick = () => {
        if (isUsedElsewhere) return;
        teamSlots[activeSlotIdx].hero = isSelected ? '' : hero;
        if (!isSelected && activeSlotIdx < 4) activeSlotIdx++;
        renderTeamBuilder();
      };
      chipsWrap.appendChild(chip);
    });

    analyzeTeamSynergy();
  }

  function selectBuilderSlot(idx) { activeSlotIdx = idx; renderTeamBuilder(); }
  function clearTeamBuilder() { teamSlots.forEach(s => s.hero = ''); activeSlotIdx = 0; renderTeamBuilder(); }

  function sendMapToBuilder(mapName) {
    const info = mapsData[mapName];
    if (!info) return;
    const tanks = info.Tank.split(',').map(s => s.trim());
    const dps = info.DPS.split(',').map(s => s.trim());
    const sups = info.Support.split(',').map(s => s.trim());
    teamSlots[0].hero = tanks[0] || '';
    teamSlots[1].hero = dps[0] || '';
    teamSlots[2].hero = dps[1] || '';
    teamSlots[3].hero = sups[0] || '';
    teamSlots[4].hero = sups[1] || '';
    switchView('builder', document.getElementById('nav-builder'));
    renderTeamBuilder();
    showToast(`Loaded ${mapName} into builder`);
  }

  function randomSynergyTeam() {
    const styles = ['Dive', 'Brawl', 'Poke'];
    const targetStyle = styles[Math.floor(Math.random() * styles.length)];
    const pickByRoleAndStyle = (role, count) => {
      const pool = (heroesData[role] || []).filter(h => (heroTagsData[h]?.style === targetStyle));
      const source = pool.length >= count ? pool : (heroesData[role] || []);
      return fisherYatesShuffle(source).slice(0, count);
    };

    const t = pickByRoleAndStyle('Tank', 1);
    const d = pickByRoleAndStyle('DPS', 2);
    const s = pickByRoleAndStyle('Support', 2);

    teamSlots[0].hero = t[0] || '';
    teamSlots[1].hero = d[0] || '';
    teamSlots[2].hero = d[1] || '';
    teamSlots[3].hero = s[0] || '';
    teamSlots[4].hero = s[1] || '';
    renderTeamBuilder();
    showToast(`Generated ${targetStyle} team`);
  }

  function analyzeTeamSynergy() {
    const box = document.getElementById('synergyResult');
    const chosen = teamSlots.map(s => s.hero).filter(Boolean);
    if (chosen.length === 0) {
      box.innerHTML = '<div style="color:var(--text-muted); text-align:center;">Select heroes above to analyze synergy</div>';
      return;
    }

    const styleCounts = { Dive: 0, Brawl: 0, Poke: 0 };
    let totalHeal = 0;
    let mainHealCount = 0;
    let totalMobility = 0;
    let hasHitscan = false;
    let hasCC = false;

    chosen.forEach(h => {
      const tag = heroTagsData[h] || { style: 'Brawl', heal: 0, main_heal: false, hitscan: false, cc: false, mobility: 1 };
      styleCounts[tag.style] = (styleCounts[tag.style] || 0) + 1;
      totalHeal += tag.heal;
      if (tag.main_heal) mainHealCount++;
      totalMobility += (tag.mobility || 1);
      if (tag.hitscan) hasHitscan = true;
      if (tag.cc) hasCC = true;
    });

    const sortedStyles = Object.entries(styleCounts).sort((a, b) => b[1] - a[1]);
    const mainStyle = sortedStyles[0][0];
    const mainCount = sortedStyles[0][1];
    const isTie = sortedStyles[0][1] === sortedStyles[1][1];

    const rawStyleScore = Math.round((mainCount / 5) * 45);
    const avgMob = totalMobility / chosen.length;
    const mobScore = Math.min(15, Math.round((avgMob / 2.5) * 15));
    const supportsChosen = teamSlots.slice(3).filter(s => s.hero).length;
    let healScore = 0;
    if (supportsChosen === 1) healScore = mainHealCount >= 1 ? 10 : 5;
    else if (supportsChosen === 2) healScore = (mainHealCount >= 1 && totalHeal >= 4) ? 20 : (totalHeal >= 4 ? 12 : 6);
    const antiAirScore = hasHitscan ? 10 : 0;
    const ccScore = hasCC ? 10 : 0;
    const totalScore = Math.min(100, rawStyleScore + mobScore + healScore + antiAirScore + ccScore);

    const warnings = [];
    if (chosen.length < 5) warnings.push(`ℹ️ Incomplete team (${chosen.length}/5).`);
    if (supportsChosen === 2 && mainHealCount === 0) warnings.push('⚠️ No Main Healer (e.g., Ana / Baptiste / Kiriko / Juno).');
    if (!hasHitscan && chosen.length >= 3) warnings.push('⚠️ No Hitscan for flyers (Pharah / Echo).');
    if (!hasCC && chosen.length >= 3) warnings.push('⚠️ No CC to stop dives.');
    if (mainStyle === 'Dive' && !isTie && avgMob < 2.2) warnings.push('⚠️ Low mobility for Dive.');
    if (warnings.length === 0 && chosen.length === 5) warnings.push('✅ Balanced team synergy!');

    const scoreColor = chosen.length < 5 ? 'var(--text-muted)' : (totalScore >= 80 ? 'var(--green)' : (totalScore >= 55 ? 'var(--amber)' : 'var(--red)'));
    const identityLabel = isTie ? `Mixed (${sortedStyles[0][0]} / ${sortedStyles[1][0]})` : `${mainStyle} (${mainCount}/${chosen.length})`;

    box.innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span style="font-weight:700; color:var(--primary); font-size:14px;">Style: ${identityLabel}</span>
        <span style="font-family:'Inter',sans-serif; font-weight:700; font-size:14px; color:${scoreColor};">Score: ${chosen.length < 5 ? '--' : totalScore + '%'}</span>
      </div>
      <div style="font-size:11px; color:var(--text-muted);">Style (${rawStyleScore}/45) • Heal (${healScore}/20) • Mobility (${mobScore}/15) • Anti-Air (${antiAirScore}/10) • CC (${ccScore}/10)</div>
      <div style="display:flex; flex-direction:column; gap:4px; margin-top:3px; font-size:12px; color:var(--text-secondary);">
        ${warnings.map(w => `<div>${w}</div>`).join('')}
      </div>
    `;
  }

  function setCompMode(mode) {
    currentCompMode = mode;
    document.getElementById('mode5v5Btn').classList.toggle('active', mode === '5v5');
    document.getElementById('mode6v6Btn').classList.toggle('active', mode === '6v6');
    selectComp(currentCompKey);
  }

  function selectComp(key) {
    currentCompKey = key;
    const info = strategiesData[key];
    if (!info) return;
    document.querySelectorAll('.comp-tab-btn').forEach(b => b.classList.remove('active'));
    const activeBtn = document.getElementById('compBtn-' + key);
    if (activeBtn) activeBtn.classList.add('active');
    const tankLine = currentCompMode === '6v6' ? info.Tank_6v6 : info.Tank_5v5;

    document.getElementById('compDetailBox').innerHTML = `
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span style="font-weight:700; color:var(--primary); font-size:15px;">${info.title} — [${currentCompMode}]</span>
        <span style="font-size:11px; color:var(--amber); background:rgba(245,158,11,0.1); padding:2px 8px; border-radius:4px;">${info.badge}</span>
      </div>
      <div style="font-size:12.5px; line-height:1.6;">${info.summary}</div>
      <div style="font-size:12px; color:var(--text-secondary); background:var(--bg-app); padding:8px 10px; border-radius:6px; border:1px solid var(--border);"><b style="color:var(--primary);">Tip:</b> ${info.how_to_play}</div>
      <div class="comp-info-grid">
        <div class="comp-info-box" style="color:var(--green);">${info.strength}</div>
        <div class="comp-info-box" style="color:var(--red);">${info.weakness}</div>
      </div>
      <div class="c-row"><span style="color:var(--text-secondary);">🛡️ Tank</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${tankLine}</span></div>
      <div class="c-row"><span style="color:var(--text-secondary);">⚔️ DPS</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.DPS}</span></div>
      <div class="c-row"><span style="color:var(--text-secondary);">💉 Support</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.Support}</span></div>
    `;
  }

  function openCompFromMap(compKey) {
    switchView('comps', document.getElementById('nav-comps'));
    selectComp(compKey);
  }

  function filterCounters(role, btn) {
    currentCounterFilter = role;
    btn.parentElement.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    renderCounters();
  }

  function clearSelectedEnemies() { selectedEnemies = []; renderCounters(); updateSmartCounterResult(); }

  function toggleEnemyHero(hero) {
    const idx = selectedEnemies.indexOf(hero);
    if (idx > -1) selectedEnemies.splice(idx, 1);
    else {
      if (selectedEnemies.length >= 5) { showToast('Max 5 enemy heroes'); return; }
      selectedEnemies.push(hero);
    }
    renderCounters();
    updateSmartCounterResult();
  }

  function updateSmartCounterResult() {
    const tagsWrap = document.getElementById('selectedEnemiesWrap');
    const resBox = document.getElementById('counterResult');
    if (selectedEnemies.length === 0) {
      tagsWrap.innerHTML = '<span style="font-size:11.5px; color:var(--text-muted);">Select enemy heroes below...</span>';
      resBox.innerHTML = '<div style="color:var(--text-muted); text-align:center;">Select one or more heroes above</div>';
      return;
    }
    tagsWrap.innerHTML = '';
    selectedEnemies.forEach(h => {
      const tag = document.createElement('span');
      tag.className = 'enemy-tag';
      tag.textContent = `✕ ${h}`;
      tag.addEventListener('click', () => toggleEnemyHero(h));
      tagsWrap.appendChild(tag);
    });

    if (selectedEnemies.length === 1) {
      const hero = selectedEnemies[0];
      const info = countersData[hero];
      resBox.innerHTML = `
        <div style="font-weight:700; color:var(--primary); margin-bottom:4px;">Suggested counters vs ${hero}:</div>
        <div class="c-row"><span style="color:var(--text-secondary);">🛡️ Tank</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.Tank}</span></div>
        <div class="c-row"><span style="color:var(--text-secondary);">⚔️ DPS</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.DPS}</span></div>
        <div class="c-row"><span style="color:var(--text-secondary);">💉 Support</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.Support}</span></div>
      `;
      return;
    }

    const scores = { Tank: {}, DPS: {}, Support: {} };
    selectedEnemies.forEach(enemy => {
      const info = countersData[enemy];
      if (!info) return;
      ['Tank', 'DPS', 'Support'].forEach(role => {
        info[role].split(',').map(s => s.trim()).forEach(pick => { scores[role][pick] = (scores[role][pick] || 0) + 1; });
      });
    });

    const topPicks = (role) => Object.entries(scores[role]).sort((a, b) => b[1] - a[1]).slice(0, 3)
      .map(([name, cnt]) => cnt > 1 ? `${name} (vs ${cnt})` : name).join(', ');

    resBox.innerHTML = `
      <div style="font-weight:700; color:var(--primary); margin-bottom:4px;">Counters vs (${selectedEnemies.join(' + ')}):</div>
      <div class="c-row"><span style="color:var(--text-secondary);">🛡️ Tank</span><span style="font-family:'Inter',sans-serif; font-weight:600; color:var(--green);">${topPicks('Tank')}</span></div>
      <div class="c-row"><span style="color:var(--text-secondary);">⚔️ DPS</span><span style="font-family:'Inter',sans-serif; font-weight:600; color:var(--green);">${topPicks('DPS')}</span></div>
      <div class="c-row"><span style="color:var(--text-secondary);">💉 Support</span><span style="font-family:'Inter',sans-serif; font-weight:600; color:var(--green);">${topPicks('Support')}</span></div>
    `;
  }

  function renderCounters() {
    const wrap = document.getElementById('counterChips');
    const query = document.getElementById('counterSearch').value.toLowerCase().trim();
    wrap.innerHTML = '';
    Object.entries(heroesData).forEach(([role, list]) => {
      if (currentCounterFilter !== 'All' && currentCounterFilter !== role) return;
      list.forEach(hero => {
        if (query && !hero.toLowerCase().includes(query)) return;
        const chip = document.createElement('div');
        chip.className = 'c-chip' + (selectedEnemies.includes(hero) ? ' selected' : '');
        chip.innerHTML = `<span>${hero}</span><span class="role-pip pip-${role}"></span>`;
        chip.onclick = () => toggleEnemyHero(hero);
        wrap.appendChild(chip);
      });
    });
  }

  function filterMaps(mode, btn) {
    currentMapFilter = mode;
    btn.parentElement.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    renderMaps();
  }

  function renderMaps() {
    const wrap = document.getElementById('mapChips');
    const query = document.getElementById('mapSearch').value.toLowerCase().trim();
    wrap.innerHTML = '';
    Object.entries(mapsData).forEach(([mapName, info]) => {
      if (currentMapFilter !== 'All' && info.mode !== currentMapFilter) return;
      if (query && !mapName.toLowerCase().includes(query)) return;
      const chip = document.createElement('div');
      chip.className = 'c-chip';
      chip.innerHTML = `<span>${mapName}</span><span style="font-size:10px; color:var(--text-muted);">${info.mode}</span>`;
      chip.onclick = () => {
        wrap.querySelectorAll('.c-chip').forEach(c => c.classList.remove('selected'));
        chip.classList.add('selected');
        document.getElementById('mapResult').innerHTML = `
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:4px; gap:6px; flex-wrap:wrap;">
            <span style="font-weight:700; color:var(--primary); font-size:14px;">🗺️ ${mapName} (${info.mode})</span>
            <div style="display:flex; gap:6px;">
              <button class="btn-outline" style="height:26px; font-size:11px; color:var(--primary);" onclick="sendMapToBuilder('${mapName.replace(/'/g, "\\'")}')">Send to Builder ↗</button>
              <button class="btn-outline" style="height:26px; font-size:11px; color:var(--green);" onclick="openCompFromMap('${info.comp_key}')">📖 ${info.comp_key} Guide ↗</button>
            </div>
          </div>
          <div style="font-size:11.5px; color:var(--text-secondary);">${info.style}</div>
          <div class="c-row"><span style="color:var(--text-secondary);">🛡️ Tank</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.Tank}</span></div>
          <div class="c-row"><span style="color:var(--text-secondary);">⚔️ DPS</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.DPS}</span></div>
          <div class="c-row"><span style="color:var(--text-secondary);">💉 Support</span><span style="font-family:'Inter',sans-serif; font-weight:600;">${info.Support}</span></div>
        `;
      };
      wrap.appendChild(chip);
    });
  }

  function renderStats() {
    document.getElementById('winCount').innerText = wins;
    document.getElementById('lossCount').innerText = losses;
    document.getElementById('drawCount').innerText = draws;
    const total = wins + losses;
    document.getElementById('winRate').innerText = (total > 0 ? Math.round((wins / total) * 100) : 0) + '%';
  }

  async function addStat(type) {
    const prev = [wins, losses, draws];
    if (type === 'w') wins++;
    else if (type === 'l') losses++;
    else if (type === 'd') draws++;
    renderStats();
    const res = await safeCall('update_stats', wins, losses, draws);
    if (!res || !res.ok) {
      [wins, losses, draws] = prev;
      renderStats();
      showToast((res && res.msg) ? res.msg : 'Failed to save record');
    }
  }

  async function subStat(type) {
    const prev = [wins, losses, draws];
    if (type === 'w' && wins > 0) wins--;
    else if (type === 'l' && losses > 0) losses--;
    else if (type === 'd' && draws > 0) draws--;
    renderStats();
    const res = await safeCall('update_stats', wins, losses, draws);
    if (!res || !res.ok) {
      [wins, losses, draws] = prev;
      renderStats();
    }
  }

  async function resetStats() {
    if (!confirm('Reset win/loss/draw record?')) return;
    const prev = [wins, losses, draws];
    wins = 0; losses = 0; draws = 0; renderStats();
    const res = await safeCall('update_stats', 0, 0, 0);
    if (!res || !res.ok) {
      [wins, losses, draws] = prev;
      renderStats();
      showToast((res && res.msg) ? res.msg : 'Failed to reset');
      return;
    }
    showToast('Record reset');
  }

  async function toggleRecordPin() {
    const res = await safeCall('toggle_record_pin');
    if (!res) return;
    if (res.ok) {
      document.body.classList.toggle('mini-mode', res.pinned);
      document.getElementById('pinRecordBtn').classList.toggle('active', res.pinned);
      const lang = document.getElementById('langSelect').value || 'ar';
      const dict = I18N[lang] || I18N.ar;
      document.getElementById('pinRecordLabel').innerText = res.pinned ? dict.unpin_btn : dict.pin_btn;
    } else if (res.msg) showToast(res.msg);
  }

  function showToast(msg) {
    if (!msg) return;
    const t = document.getElementById('toast');
    t.innerText = msg;
    t.classList.add('visible');
    setTimeout(() => t.classList.remove('visible'), 3200);
  }

  function switchView(viewName, btn) {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');
    document.querySelectorAll('.page').forEach(v => v.classList.remove('active'));
    document.getElementById('view-' + viewName).classList.add('active');
  }

  async function syncConfig() {
    const useChal = document.getElementById('chalCheck').checked;
    const res = await safeCall('save_settings', Array.from(blacklist), useChal);
    if (res && !res.ok && res.msg) showToast(res.msg);
  }

  function renderHeroes() {
    const grid = document.getElementById('heroesGrid');
    grid.innerHTML = '';
    Object.entries(heroesData).forEach(([role, list]) => {
      if (currentFilter !== 'All' && currentFilter !== role) return;
      list.forEach(hero => {
        const cell = document.createElement('div');
        cell.className = 'hero-cell' + (blacklist.has(hero) ? ' excluded' : '');
        cell.innerHTML = `<span>${hero}</span><span class="role-pip pip-${role}"></span>`;
        cell.onclick = () => {
          if (blacklist.has(hero)) { blacklist.delete(hero); cell.classList.remove('excluded'); }
          else { blacklist.add(hero); cell.classList.add('excluded'); }
          syncConfig();
        };
        grid.appendChild(cell);
      });
    });
  }

  function filterHeroes(role, btn) {
    currentFilter = role;
    btn.parentElement.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    btn.classList.add('active');
    renderHeroes();
  }

  function clearBlacklist() { blacklist.clear(); syncConfig(); renderHeroes(); showToast('All heroes restored'); }

  async function pingAll() {
    const keys = ['me', 'eu', 'na', 'as'];
    keys.forEach(k => {
      const el = document.getElementById('ping-' + k);
      el.innerText = '...'; el.style.color = '#F59E0B';
    });
    for (const k of keys) {
      safeCall('ping_server', k).then(res => {
        const el = document.getElementById('ping-' + k);
        if (res && res.status === 'ok') {
          el.innerText = res.ms + ' ms';
          el.style.color = res.ms < 85 ? '#10B981' : (res.ms < 145 ? '#F59E0B' : '#EF4444');
        } else { el.innerText = 'Timeout'; el.style.color = '#EF4444'; }
      });
    }
  }

  async function resetBlocks() {
    const res = await safeCall('reset_all_blocks');
    if (!res) return;
    if (res.blocked_servers) applyBlockedServersUI(res.blocked_servers);
    if (res.msg) showToast(res.msg);
  }

  async function roll(role) {
    const useChal = document.getElementById('chalCheck').checked;
    const res = await safeCall('roll_hero', role, Array.from(blacklist), useChal);
    if (!res) return;
    const heroEl = document.getElementById('resHero');
    document.getElementById('resRole').innerText = res.role;
    heroEl.innerText = res.hero;
    heroEl.classList.remove('pop-in');
    void heroEl.offsetWidth;
    heroEl.classList.add('pop-in');
    document.getElementById('resChallenge').innerText = res.challenge;
  }

  window.addEventListener('keydown', (event) => {
    if (event.repeat || event.ctrlKey || event.altKey || event.metaKey) return;
    const tag = (event.target && event.target.tagName || '').toLowerCase();
    if (['input', 'textarea', 'select'].includes(tag) || event.target?.isContentEditable) return;
    if (event.key === 'F9') { event.preventDefault(); addStat('w'); }
    else if (event.key === 'F10') { event.preventDefault(); addStat('l'); }
    else if (event.key === 'F11') { event.preventDefault(); toggleRecordPin(); }
  });
</script>
</body>
</html>
"""


if __name__ == "__main__":
    api = Api()
    win = webview.create_window(
        "OW2 Route & Roster Utility",
        html=HTML_UI,
        js_api=api,
        width=1060,
        height=720,
    )
    api._set_window(win)
    webview.start(gui="edgechromium")