import lv.semti.morphology.analyzer.*;
import java.io.*;
import java.util.*;
public class Gen {
  static String esc(String s){ return s.replace("\\","\\\\").replace("\"","\\\""); }
  public static void main(String[] a) throws Exception {
    PrintStream out = new PrintStream(System.out, true, "UTF-8");
    Analyzer an = new Analyzer("Lexicon.xml", false);   // core lexicon only
    BufferedReader in = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
    String lemma;
    while ((lemma = in.readLine()) != null) {
      lemma = lemma.trim(); if (lemma.isEmpty()) continue;
      // line format: lemma [TAB paradigm [TAB stem1 TAB stem2 TAB stem3]]  (paradigm/stems come from Tezaurs entries.txt)
      String[] p = lemma.split("\t", -1); lemma = p[0];
      ArrayList<Wordform> wfs = new ArrayList<Wordform>();
      try {
      if (p.length >= 5) wfs = an.generateInflectionsFromParadigm(lemma, Integer.parseInt(p[1]), p[2], p[3], p[4]);
      else if (p.length >= 2) wfs = an.generateInflectionsFromParadigm(lemma, Integer.parseInt(p[1]));
      else wfs = an.generateInflections(lemma);
      } catch (Throwable t) { System.err.println("ERROR " + lemma + ": " + t); }
      StringBuilder sb = new StringBuilder("{\"lemma\":\"" + esc(lemma) + "\",\"forms\":[");
      boolean first = true;
      for (Wordform wf : wfs) {
        if (!first) sb.append(","); first = false;
        sb.append("{\"t\":\"" + esc(wf.getToken()) + "\"");
        for (Map.Entry<String,String> e : wf.entrySet()) sb.append(",\"" + esc(e.getKey()) + "\":\"" + esc(e.getValue()) + "\"");
        sb.append("}");
      }
      sb.append("]}"); out.println(sb);
    }
  }
}
