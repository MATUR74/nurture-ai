# -*- coding: utf-8 -*-
"""Собирает knowledge_base.json из реальных фрагментов «Лекций о воспитании детей»
А.С. Макаренко (1937, public domain, Викитека) + сохранённые demo-записи."""
import json

t = open('data/makarenko_full.txt', encoding='utf-8').read()

def frag(a, b):
    s = ' '.join(t[a:b].split())  # нормализуем пробелы
    return s

SRC = "А.С. Макаренко, «Лекции о воспитании детей» (1937), Викитека, общественное достояние"

entries = []
def add(topic, keywords, a, b):
    entries.append({
        "id": f"makarenko-{len(entries)+1}",
        "topic": topic,
        "keywords": keywords,
        "text": frag(a, b),
        "source": SRC,
        "is_demo": False,
    })

add("авторитет, крик, наказания",
    ["кричу", "крик", "орёт", "наказание", "ремень", "грубость", "страх", "боится", "авторитет", "не слушается", "угрожаю"],
    22800, 23900)
add("авторитет, дистанция, общение",
    ["отдалился", "дистанция", "не разговаривает", "холодный", "отстранён", "начальство", "редко общаемся"],
    23900, 24600)
add("авторитет, любовь и требовательность",
    ["любовь", "балую", "балует", "во всём уступаю", "потакаю", "слегка", "разумная требовательность", "требование"],
    27854, 29591)
add("дисциплина, режим, послушание",
    ["дисциплина", "режим", "послушание", "приказ", "выполнять требования", "границы"],
    63546, 64800)
add("игра, общение, занятие с ребёнком",
    ["игра", "играет", "вместе играем", "занят", "сам играет", "общение", "скучно"],
    49300, 51000)

old = json.load(open('data/knowledge_base.json', encoding='utf-8'))
items = old if isinstance(old, list) else old.get('entries', [])
demo = [e for e in items if e.get('is_demo')]
new = {"entries": entries + demo}
json.dump(new, open('data/knowledge_base.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('TOTAL', len(entries) + len(demo), '| real:', len(entries), '| demo kept:', len(demo))
for e in entries:
    print('-', e['topic'], '| len:', len(e['text']), '|', e['text'][:80])
