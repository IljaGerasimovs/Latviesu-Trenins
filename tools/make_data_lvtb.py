# -*- coding: utf-8 -*-
"""Builds data_lvtb.py from tools/lvtb_selection.txt and the candidates made by extract_lvtb_prep.py.
Usage: python3 tools/make_data_lvtb.py candidates.json"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
cand = {x['id']: x for v in json.load(open(sys.argv[1], encoding='utf-8')).values() for x in v}
ids = [l.strip() for l in open(os.path.join(HERE, 'lvtb_selection.txt'), encoding='utf-8') if l.strip() and l[0] != '#']
with open(os.path.join(ROOT, 'data_lvtb.py'), 'w', encoding='utf-8') as fh:
    fh.write('# -*- coding: utf-8 -*-\n"""Example sentences from the Latvian UD treebank LVTB (Latvian Treebank, University of Latvia, Institute of Mathematics and Computer Science).\n'
             'Source: https://github.com/UniversalDependencies/UD_Latvian-LVTB  -  licence CC BY-SA 4.0 (https://creativecommons.org/licenses/by-sa/4.0/).\n'
             'Complete sentences exactly as in the treebank (only the spacing before punctuation is normalised); in the exercise one preposition is blanked.\n'
             'This data file stays under CC BY-SA 4.0 (share-alike). Selection made by the app author; NOT reviewed by a native speaker.\n'
             'Tuple: (LVTB sent_id, sentence, preposition, case of the governed noun, the noun as it stands in the sentence)"""\n\nLVTB_PREP = [\n')
    for i in ids:
        x = cand[i]; fh.write(' (%r, %r, %r, %r, %r),\n' % (i, x['full'], x['prep'], x['case'], x['noun']))
    fh.write(']\n')
print(len(ids))
