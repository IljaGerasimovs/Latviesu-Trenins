# -*- coding: utf-8 -*-
import unittest
import content, semantics
from vocab_x import TAGS_X, GLOSS_X
from locales import gloss_en


class DictionarySize(unittest.TestCase):
    def test_size(self):
        total = len(content.NOUNS) + len(content.VERBS) + len(content.ADJ)
        self.assertGreaterEqual(total, 1800)
        self.assertLessEqual(total, 2200)

    def test_every_extended_word_has_gloss_and_tags(self):
        for w, t in TAGS_X.items():
            self.assertIn(w, GLOSS_X, w)
            self.assertIn(t['pos'], ('n', 'v', 'a'), w)

    def test_every_noun_has_class(self):
        for w in content.NOUNS:
            if w in TAGS_X:
                self.assertTrue(semantics.cls(w), w)

    def test_everyday_words_present(self):
        for w in ('virtuve', 'maize', 'ledusskapis', 'brālis', 'galva', 'lietus', 'pirkt', 'ēst', 'skaists', 'kafija', 'autobuss'):
            self.assertTrue(w in content.NOUNS or w in content.VERBS or w in content.ADJ, w)

    def test_frames_exclude_odd_members(self):
        eju = [f for f in semantics.FRAMES if f[2].startswith('Es eju uz')][0][3]
        self.assertNotIn('tilts', eju)
        pec = [f for f in semantics.FRAMES if f[2].startswith('Es piezvanīšu pēc')][0][3]
        self.assertNotIn('karš', pec)


if __name__ == '__main__':
    unittest.main()
