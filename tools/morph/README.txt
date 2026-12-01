Gen.java - small driver around the Tezaurs/LUMII morphology library (https://github.com/PeterisP/morphology, GPL-3.0; used only as a build-time tool, not shipped with the program).
It reads lines "lemma" or "lemma<TAB>paradigm[<TAB>stem1<TAB>stem2<TAB>stem3]" from stdin and prints one JSON object per line with all generated word forms.
Paradigm numbers and stems come from Tezaurs wordlists/entries.txt (https://github.com/LUMII-AILab/Tezaurs).

How vocab_x.py was built (needs Java 17+):
  1. Get the library sources and its jars (guava, jackson, ...), compile them (the maven build of the library works; in the original session Maven Central was
     unreachable, so the sources were compiled with plain javac), put Gen.java next to the compiled classes and compile it too.
  2. python3 tools/build_vocab.py --morph DIR --entries Tezaurs/wordlists/entries.txt --freq lvtb_freq.json
     (DIR contains out/ with Lexicon.xml + classes, drv/Gen.class, lib/*.jar). Raw output is cached in tools/vocab_raw.jsonl (about 65 MB, not in git).
  3. python3 tools/verify_vocab.py DIR_WITH_UD_Latvian-LVTB_conllu_files
The generated vocab_x.py is committed, so none of this is needed to run or build the program.
