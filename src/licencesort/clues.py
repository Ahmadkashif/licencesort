"""Things a lawyer would look for, written as patterns. Each is found in a sentence, so it can be shown as the reason."""
from __future__ import annotations

import re

_ANY = r"[^.;]{0,120}"
CLUES = {
    "lets you use, copy, change and pass it on": rf"permission{_ANY}(granted|given){_ANY}|(use|copy|redistribut\w+|reproduce){_ANY}(modif\w+){_ANY}(permitted|granted|allowed)|redistribution and use in source and binary",
    "free of charge or for any purpose": r"free of charge|without fee|for any purpose|royalty-free|no charge",
    "keep the notice": rf"(copyright|permission|this) notice{_ANY}(retain|includ|appear|reproduc|preserv|intact|remain)|retain{_ANY}(copyright|notice)|must{_ANY}(acknowledg|credit|attribut)",
    "changed versions must carry the same licence": rf"(derivative|modif\w+|work|larger|combined|covered)\b{_ANY}(licen[sc]ed|distribut\w+|release\w*){_ANY}under (the )?(terms|the same|this)|same licen[sc]e|share ?alike|under the terms of (this|the) (general|gnu|lesser|licen)",
    "source code must be given": rf"(must|shall|require\w*|provide\w*|accompan\w+|make){_ANY}(complete |corresponding |machine-readable )*source code|source code{_ANY}(must|shall) be (made )?(available|provided)|corresponding source",
    "linking with other programs is allowed": rf"special exception|(link|combin)\w*{_ANY}(librar|other (program|module|code|software)|executable|proprietary|application)|larger work",
    "names the GNU licence": r"\b(gnu|gpl|lgpl|agpl|general public licen[sc]e)\b",
    "copying the whole is governed, own files are not": rf"(file|covered (code|software)|modifications?){_ANY}(remain|governed|subject){_ANY}(this|the) licen[sc]e",
    "no commercial use": rf"non-? ?commercial|not{_ANY}(commercial(ly)?( use| purpose| gain)?|for profit|sold|sell)|(personal|academic|educational|research){_ANY}(use|purposes?) only|only{_ANY}(academic|research|educational|personal|non-?profit)",
    "testing or evaluation only": rf"(evaluat|trial|test|beta|demonstrat)\w*{_ANY}(only|purposes?|period|version|licen[sc]e)",
    "inside your company only": r"internal(ly)?( business| development)? (use|purposes?|operations)|internal business",
    "no taking apart": r"reverse[- ]engineer|decompil|disassembl",
    "you may not change it": rf"(not|no right to|without){_ANY}(modify|alter|translate|adapt|create derivative|modification)|(unmodified|without modification|unaltered) (form|copies|version)",
    "you may not pass it on": rf"not{_ANY}(redistribut|distribut|sublicen[sc]|transfer|rent|lease|loan|resell|assign)",
    "agreeing by installing or clicking": r"by (installing|clicking|downloading|using|copying|accessing|opening)|(end[- ]user|eula)|do not (agree|install|use)|i accept",
    "payment": r"\b(purchase|purchased|payment|fees?|paid|invoice|pricing|subscription|per[- ]seat|order form)\b|licen[sc]e key",
    "it is licensed, not sold": r"licen[sc]ed,? (and )?not sold|retains? (all )?(right|title|ownership)|title{0,1}[^.;]{0,60}(remain|retain)",
    "ends if you break it, or when the owner says": r"terminat\w+",
    "kept secret": r"confidential|trade secret|proprietary (information|and)",
    "only with the owner's own products": rf"(solely|only|exclusively){_ANY}(in conjunction|in connection|with|on){_ANY}(product|platform|device|hardware|system|processor|service)|licen[sc]ed (microsoft|product|hardware)",
    "no competing product or service": rf"compet(e|es|ing|itive)\b|(managed|hosted|software-as-a-)[ -]?service|as a service|change date|production use",
    "limits on the kind of use": rf"(shall|may|must|agree|do|will) not{_ANY}(use|used){_ANY}(military|weapon|nuclear|harm|illegal|unlawful|discriminat|human rights|surveillance|good|evil|war)|good, not evil|ethic|human rights|use restrictions|use-based",
    "no rights kept": r"public domain|unlicen[sc]e|waive[sd]? (all )?|dedicat\w+|no rights reserved|cc0|no copyright",
    "about contributions": r"\bcontribution|\bcontributor licen[sc]e|you (hereby )?(assign|grant) (to )?(us|the project|the foundation)|submitted",
    "about patents": r"patent (claims?|licen[sc]e|rights?|promise|pledge)|necessary claims|essential claims|assert any",
    "creative work, not software": r"\b(image|font|artwork|music|photograph|documentation|dataset|database|collective work|licensed material|icons?)s?\b",
    "export rules": r"export (control|law|regulation|administration)",
    "government users": r"restricted rights|u\.?s\.? government|commercial computer software",
    "changes must be marked": rf"(modif|alter|chang)\w*{_ANY}(plainly|clearly|prominent|marked|misrepresent|must be)|carry prominent",
    "beer, thanks or a joke": r"\bbeer\b|postcard|do what the|whatever you want|wtf|coffee|as you wish",
    "not to use the name": rf"(name|trademark)s?{_ANY}(not|without){_ANY}(endorse|promote|advertis|permission)|neither the name",
}
FOUND = {k: re.compile(v, re.I) for k, v in CLUES.items()}
NAMES = list(CLUES)


def clues(text: str) -> list[float]:
    flat = " ".join(text.split())
    return [min(3, sum(1 for _ in p.finditer(flat))) ** 0.5 for p in FOUND.values()]


# The patterns above are wide on purpose, because the fit weighs them. Before one is shown to a person, it must also pass its stricter check here.
SHOW = {
    "you may not change it": re.compile(r"\b(not|no right|prohibit\w*|forbid\w*)\b[^.;]{0,120}(modif|alter|translate|adapt|create derivative)|unmodified|unaltered|without modification", re.I),
    "no commercial use": re.compile(r"non-? ?commercial|not[^.;]{0,120}(commercial|for profit|\bsell\b)|(personal|academic|educational|research)[^.;]{0,120} only|only[^.;]{0,120}(academic|research|educational|personal|non-?profit)|commercial[^.;]{0,80}(need|requir|separate)", re.I),
    "creative work, not software": re.compile(r"\b(images?|fonts?|artwork|music|photographs?|datasets?|collective work|licensed material)\b", re.I),
    "payment": re.compile(r"\b(purchase|purchased|payment|paid (licen|version|subscription)|invoice|pricing|subscription|per[- ]seat|order form)\b|\b(pay|licen[sc]e|annual) (a |the |any )?fees?\b|licen[sc]e key", re.I),
}


def shown(clue: str, sentence: str) -> bool:
    return clue not in SHOW or bool(SHOW[clue].search(sentence))
