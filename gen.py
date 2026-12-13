#!/usr/bin/env python3
"""Rebuild data.json + INDEX.md from the bot's case file.

Usage: python3 gen.py [path-to-ai-money-cases.md]
Default: /Users/richard_han/.orca/bots/bot/memory/ai-money-cases.md
Exits 0 with no changes when the file is unchanged.
"""
import json, os, sys

import glob
if len(sys.argv) > 1:
    SRCS = [sys.argv[1]]
elif glob.glob('cases*.md'):
    SRCS = sorted(glob.glob('cases*.md'))
else:
    SRCS = ['/Users/richard_han/.orca/bots/bot/memory/ai-money-cases.md']

cases, cur_round, inb, buf = [], '', False, []
for src_path in SRCS:
  src = open(src_path, encoding='utf-8').read()
  for line in src.splitlines():
      if line.startswith('## 第'):
          cur_round = line[3:].strip()
      if line.strip() == '```tsv':
          inb, buf = True, []
          continue
      if inb and line.strip() == '```':
          inb = False
          for r in buf:
              f = r.split('\t')
              if len(f) != 13:
                  continue
              cases.append({'time': f[0], 'product': f[1], 'type': f[2], 'region': f[3], 'what': f[4],
                            'who': f[5], 'evidence': f[6], 'period': f[7], 'grade': f[8],
                            'limits': f[9], 'try': f[10], 'source': f[11], 'key': f[12], 'round': cur_round})
          continue
      if inb:
          buf.append(line)

seen, uniq = set(), []
for c in cases:
    if not c['key'] or c['key'] in seen:
        continue
    seen.add(c['key'])
    c['band'] = c['grade'].strip()[0] if c['grade'].strip()[:1] in 'ABCD' else 'C'
    uniq.append(c)
uniq.sort(key=lambda c: c['time'], reverse=True)

data = {'updated': uniq[0]['time'][:10] if uniq else '', 'count': len(uniq), 'cases': uniq}
open('data.json', 'w', encoding='utf-8').write(json.dumps(data, ensure_ascii=False, separators=(',', ':')))

lines = ['# AI 賺錢成功案例庫 — 索引', '',
         f'- 筆數：{len(uniq)}', f'- 更新：{data["updated"]}（台灣時間）',
         '- 網站：https://richardhan.github.io/ai-money-cases/', '',
         '證據等級：A＝支付平台／API 連線資料；B＝創辦人或公司自述、截圖；C＝媒體引述；D＝公司揭露。標「反例」者為有歷史付款但收入下滑、歸零或關閉。', '',
         '| # | 產品 | 地區 | 證據 | 等級 | 來源 |', '|---|---|---|---|---|---|']
for i, x in enumerate(uniq, 1):
    name = x['product'].replace('|', '／')
    lines.append(f"| {i} | [{name}]({x['source']}) | {x['region'].replace('|', '／')} | {x['evidence'][:90].replace('|', '／')}… | {x['band']} | [link]({x['source']}) |")
open('INDEX.md', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

# standalone build (single file, data inlined)
html = open('index.html', encoding='utf-8').read()
inline = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
repl = "Promise.resolve({json:()=>(" + inline + ")}).then(r=>r.json()).then(d=>{"
html = html.replace("fetch('data.json').then(r=>r.json()).then(d=>{", repl)
open('standalone.html', 'w', encoding='utf-8').write(html)
print(f'{len(uniq)} cases')
