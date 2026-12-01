# -*- coding: utf-8 -*-
"""Independent check of vocab_x.py: every word form that occurs in the UD Latvian LVTB treebank (CC BY-SA 4.0) under a lemma of ours
must be among the forms we generated. Usage: python3 tools/verify_vocab.py DIR_WITH_conllu_files"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vocab_x as X

def attested(d):
    att = collections.defaultdict(collections.Counter)
    for f in ('train', 'dev', 'test'):
        for ln in open(os.path.join(d, 'lv_lvtb-ud-%s.conllu' % f), encoding='utf-8'):
            if not ln.strip() or ln[0] == '#': continue
            c = ln.rstrip('\n').split('\t')
            if '-' in c[0] or '.' in c[0] or c[3] not in ('NOUN', 'VERB', 'ADJ'): continue
            fd = dict(x.split('=', 1) for x in c[5].split('|')) if c[5] != '_' else {}
            att[(c[2].lower(), c[3])][(c[1].lower(), fd.get('VerbForm'), fd.get('Mood'), fd.get('Degree'), fd.get('Voice'))] += 1
    return att

def main(d):
    att = attested(d); tot = ok = 0; bad = []; seen_words = 0
    for lem, t in X.TAGS_X.items():
        pos = {'n': 'NOUN', 'v': 'VERB', 'a': 'ADJ'}[t['pos']]
        if t['pos'] == 'n': gen = {f.rstrip('!') for f in X.NOUNS_X[lem][2] + X.NOUNS_X[lem][3]}
        elif t['pos'] == 'a': gen = {f.rstrip('!') for k, v in X.ADJ_X[lem].items() if k != 'ru' for f in v}
        else: gen = {f for k, v in X.VERBS_X[lem].items() if k != 'ru' for f in v}
        a = att.get((lem, pos))
        if not a: continue
        seen_words += 1
        for (form, vf, mood, deg, voice), n in a.items():
            if t['pos'] == 'v' and not (vf == 'Fin' and mood == 'Ind'): continue          # only finite indicative forms are tabulated
            if t['pos'] == 'a' and deg not in (None, 'Pos'): continue
            tot += n
            if form in gen or (form.startswith('ne') and form[2:] in gen): ok += n
            else: bad.append((lem, form, n))
    print('words with LVTB attestations: %d of %d; attested tokens checked: %d, explained by generated forms: %d (%.2f%%)' % (seen_words, len(X.TAGS_X), tot, ok, 100.0 * ok / max(tot, 1)))
    for lem, form, n in sorted(bad, key=lambda x: -x[2])[:60]: print('  unexplained: %-16s %-18s x%d' % (lem, form, n))
if __name__ == '__main__': main(sys.argv[1])
