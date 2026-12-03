"""Turn latexdiff output into 'additions blue, pure deletions red, replacements blue only'."""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
tex = open(src).read()

DEL = r"\\DIFdelbegin(?:FL)?(?![A-Za-z])(?:(?!\\DIFdelend).)*\\DIFdelend(?:FL)?(?![A-Za-z])"
ADD_BEGIN = r"\\DIFaddbegin(?:FL)?(?![A-Za-z])"
ADD_END = r"\\DIFaddend(?:FL)?(?![A-Za-z])"

head, sep, body = tex.partition("%DIF END PREAMBLE EXTENSION ADDED BY LATEXDIFF")
n_before = len(re.findall(DEL, body, flags=re.S))
# Deletion immediately followed by an addition = replacement: keep only the addition.
body = re.sub(DEL + r"(\s*)(?=" + ADD_BEGIN + ")", r"\1", body, flags=re.S)
# Addition immediately followed by a deletion: same.
body = re.sub("(" + ADD_END + r")(\s*)" + DEL, r"\1\2", body, flags=re.S)
n_after = len(re.findall(DEL, body, flags=re.S))
# Changed tables are marked as whole blocks (see make_diff.sh); color the new block.
body = re.sub(r"(\\DIFaddbeginFL\s*)(\\begin\{tabular\}.*?\\end\{tabular\})", r"\1{\\color{DIFADD}\2}", body, flags=re.S)
# Tables that are entirely new (caption fully added) also get their tabular colored.
def color_new_table(m):
    table = m.group(0)
    if r"\caption{\DIFaddFL{" not in table or r"{\color{DIFADD}\begin{tabular}" in table:
        return table
    return re.sub(r"\\begin\{tabular\}.*?\\end\{tabular\}", lambda t: "{\\color{DIFADD}" + t.group(0) + "}", table, flags=re.S)
body = re.sub(r"\\begin\{table\}.*?\\end\{table\}", color_new_table, body, flags=re.S)
# latexdiff swallows the space between an added sentence and the following unchanged one.
body = re.sub(r"([.:;,]\})(\\DIFaddend(?:FL)? )(?=[A-Za-z])", r"\1\2{} ", body)

head = head.replace(r"\definecolor{BLUE}{rgb}{0,0,1}", r"\definecolor{BLUE}{rgb}{0,0,1}\definecolor{DIFADD}{rgb}{0,0.2,0.85}")
head = head.replace(r"\providecommand{\DIFadd}[1]{{\protect\color{blue}\uwave{#1}}}", r"\providecommand{\DIFadd}[1]{{\protect\color{DIFADD}#1}}")
head = head.replace(r"\providecommand{\DIFaddbegin}{\protect\color{blue}}", r"\providecommand{\DIFaddbegin}{\protect\color{DIFADD}}")
head = head.replace(r"{\color{blue}\fbox{\DIFOincludegraphics[#1]{#2}}}", r"{\color{DIFADD}\fbox{\DIFOincludegraphics[#1]{#2}}}")
head = head.replace(r"[\color{blue}\uwave]", r"[\color{DIFADD}]")

assert "color{blue}" not in head, "unreplaced blue in preamble"

open(dst, "w").write(head + sep + body)
print(f"deletion blocks: {n_before} -> {n_after} (removed {n_before - n_after} that were replacements)")
