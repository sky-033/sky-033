#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import random
import time
import requests

# Set your birthday in "DD-MM" format (e.g., "15-08")
BIRTHDAY_DD_MM = "07-04"

# Load JSON files
with open("jsons/Personal.json", "r", encoding="utf-8") as f:
    personal_data = json.load(f)

with open("jsons/Random.json", "r", encoding="utf-8") as f:
    random_data = json.load(f)

with open("jsons/Phrases.json", "r", encoding="utf-8") as f:
    phrases = json.load(f)

today = time.strftime("%d-%m")
christmas_no = phrases["Christmas"]["No"] + phrases["No"]
christmas_yes = phrases["Christmas"]["Yes"] + phrases["Yes"]
birthday_no = phrases["Birthday"]["No"] + phrases["No"]
birthday_yes = phrases["Birthday"]["Yes"] + phrases["Yes"]


def choose(items):
    return random.choice(items)


def request_json(url, timeout=10):
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return response.json()


def sanitize(text):
    return text.replace('"', "'").replace("\n", " ").replace("\r", "").strip()


def format_json(obj, level=0):
    indent = "   "
    if isinstance(obj, dict):
        items = []
        for k, v in obj.items():
            items.append(f'{indent * (level + 1)}"{k}": {format_json(v, level + 1)}')
        return "{\n" + ",\n".join(items) + "\n" + indent * level + "}"
    if isinstance(obj, list):
        return "[" + ", ".join(format_json(e, level + 1) for e in obj) + "]"
    if isinstance(obj, bool):
        return "true" if obj else "false"
    if isinstance(obj, (int, float)):
        return str(obj)
    if obj is None:
        return "null"
    return f'"{obj}"'


# Populate dynamic daily fields
random_stuff = random_data["RandomStuff"]
random_stuff["IsTodayChristmas?"] = choose(christmas_yes) if today == "25-12" else choose(christmas_no)
random_stuff["IsTodayMyBirthday?"] = choose(birthday_yes) if today == BIRTHDAY_DD_MM else choose(birthday_no)

try:
    fact = request_json("https://uselessfacts.jsph.pl/random.json?language=en")["text"]
    random_stuff["FunFactOfTheDay"] = sanitize(fact)
except Exception as err:
    print(f"FunFactOfTheDay error: {err}")
    random_stuff["FunFactOfTheDay"] = choose(phrases["ErrorMessages"])

try:
    advice = request_json("https://api.adviceslip.com/advice")["slip"]["advice"]
    random_stuff["CoolAdviceOfTheDay"] = sanitize(advice)
except Exception as err:
    print(f"CoolAdviceOfTheDay error: {err}")
    random_stuff["CoolAdviceOfTheDay"] = choose(phrases["ErrorMessages"])

try:
    joke = request_json("https://icanhazdadjoke.com/slack")["attachments"][0]["text"]
    random_stuff["DadJokeOfTheDay"] = sanitize(joke)
except Exception as err:
    print(f"DadJokeOfTheDay error: {err}")
    random_stuff["DadJokeOfTheDay"] = choose(phrases["ErrorMessages"])

combined = {**personal_data, **random_data}
block = "\n```json\n" + format_json(combined) + "\n```\n"

with open("README.md", "r", encoding="utf-8") as f:
    content = f.read()

start_marker = "<!--START_SECTION:mydata-->"
end_marker = "<!--END_SECTION:mydata-->"

start_idx = content.index(start_marker) + len(start_marker)
end_idx = content.index(end_marker)

updated = content[:start_idx] + "\n" + block + "\n" + content[end_idx:]

with open("README.md", "w", encoding="utf-8") as f:
    f.write(updated)
