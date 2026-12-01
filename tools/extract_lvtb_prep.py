# -*- coding: utf-8 -*-
"""Pulls short real sentences with a case-governing preposition out of the UD Latvian LVTB treebank (CC BY-SA 4.0) -> candidates file.
Usage: python3 tools/extract_lvtb_prep.py DIR_WITH_conllu_files lvtb_freq.json out.json
Filters: 6-13 words, no digits / quotes / brackets / names, every word occurs at least 6 times in the corpus, exactly one preposition in the sentence,
the preposition governs a noun whose annotated case is genitive or accusative. The final selection is made by hand (data_lvtb.py)."""
import sys, os, json, collections
GEN = ('bez', 'no', 'pie', 'pēc', 'pirms', 'kopš'); ACC = ('par', 'pret', 'caur')
BAD = set('0123456789"“”„«»()[]:;…/%€$&')

def main(d, freqf, out):
    freq = collections.Counter()
    for lem, pos, n in json.load(open(freqf))['freq']: freq[lem.lower()] += n
    res = collections.defaultdict(list)
    for f in ('train', 'dev', 'test'):
        sent = []
        for ln in open(os.path.join(d, 'lv_lvtb-ud-%s.conllu' % f), encoding='utf-8'):
            ln = ln.rstrip('\n')
            if ln.startswith('# sent_id'): sid = ln.split('=', 1)[1].strip()
            if ln and ln[0] != '#':
                c = ln.split('\t')
                if '-' not in c[0] and '.' not in c[0]: sent.append(c)
                continue
            if ln or not sent: continue
            toks, sent = sent, []
            if not 6 <= len(toks) <= 13: continue
            text = ' '.join(t[1] for t in toks)
            if any(ch in BAD for ch in text) or toks[0][1][0].islower(): continue
            if any(t[3] in ('PROPN', 'X', 'SYM', 'NUM') for t in toks): continue
            if any(t[3] in ('NOUN', 'VERB', 'ADJ') and freq[t[2].lower()] < 6 for t in toks): continue
            adps = [t for t in toks if t[3] == 'ADP']
            if len(adps) != 1 or adps[0][1].lower() not in GEN + ACC or adps[0] is toks[0] or adps[0][1] != adps[0][1].lower(): continue
            a = adps[0]; head = toks[int(a[6]) - 1] if a[7] == 'case' else None
            if not head or head[3] != 'NOUN': continue
            case = dict(x.split('=', 1) for x in head[5].split('|')).get('Case')
            if case != ('Gen' if a[1] in GEN else 'Acc'): continue
            if text[-1] not in '.?' or int(head[0]) < int(a[0]): continue            # postpositions (atalgojuma pēc) are left out
            import re
            detok = lambda x: re.sub(r' ([,.?!])', r'\1', x)
            text = detok(text); blank = detok(' '.join('___' if t is a else t[1] for t in toks))
            res[a[1]].append({'id': sid, 'text': blank, 'prep': a[1], 'case': case, 'noun': head[1], 'full': text})
    json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in res.items()})

if __name__ == '__main__': main(*sys.argv[1:4])
