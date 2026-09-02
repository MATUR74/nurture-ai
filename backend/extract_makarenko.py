# -*- coding: utf-8 -*-
"""Одноразовый скрипт: извлекает текст «Лекций о воспитании детей» Макаренко
из скачанной HTML-страницы Викитеки в чистый текст (public domain)."""
import re
import html

raw = open('data/makarenko_raw.html', encoding='utf-8').read()
i = raw.find('id="Общие_условия_семейного_воспитания"')
if i > 0:
    raw = raw[i:]
j = raw.find('КОММЕНТАРИИ')
if j > 0:
    raw = raw[:j]
raw = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw, flags=re.S)
raw = re.sub(r'<sup[^>]*>.*?</sup>', '', raw, flags=re.S)
text = re.sub(r'<[^>]+>', '\n', raw)
text = html.unescape(text)
lines = [l.strip() for l in text.split('\n') if l.strip()]
text = '\n'.join(lines)
open('data/makarenko_full.txt', 'w', encoding='utf-8').write(text)
print('LEN', len(text))
for kw in ['О родительском авторитете', 'Дисциплина', 'авторитет подавления', 'ложный', 'требование']:
    print(repr(kw), '->', text.find(kw))
