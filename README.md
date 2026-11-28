# GS Paper II (Part A): Complete Notes

Notes for syllabus points **ii, iii, iv, vi, vii** (science and tech, IT/AI/robotics/nano/bio/space/IPR, environment and EIA, new tech applications, energy), built from the previous-year PYQ set.

| File | What it is |
|---|---|
| `GS_Paper2_Notes_Bilingual.pdf` | Main notes, English + हिन्दी |
| `GS_Paper2_Notes_English.pdf` | The same notes, English only |
| `*.html` | The same notes as web pages |

## How the notes are organised
- Every topic is split into **Level 1 Beginner → Level 2 Intermediate → Level 3 Advanced**.
- Every underlined term links to the **glossary**. Each glossary entry links back to every place the term is used.
- **§ chips** link to the one section where a fact is explained, so nothing is written twice.
- Each **PYQ** links to the section that teaches it, and each section shows which PYQs came from it.
- Each unit ends with practice MCQs, sorted by level.

## Editing
Content lives in `content/`:
- `u2.txt`, `u3a.txt`, `u3b.txt`, `u3c.txt`, `u4.txt`, `u6.txt`, `u7.txt`: the unit notes
- `glossary.txt`: one line per term, `Term; alias | हिंदी | unit | English :: Hindi`
- `pyqs.py`: the previous-year questions
- `mcqs.py`: practice MCQs and one-liners

Markup used in the unit files:

```
@unit iii | u3 | English title | हिंदी शीर्षक | subtitle :: हिंदी
@section A | English | हिंदी          @level 1|2|3        @h English | हिंदी
- English text :: हिंदी पाठ           @p English :: हिंदी   @note English :: हिंदी
@table Col · हिंदी | Col              | cell :: हिंदी | cell |        @endtable
@box tip|pyq|trick|ca|trap | Label    - lines                          @endbox
@cards  @card Title | हिंदी  - lines  @endcards           @formula text       @pyq 8, 12
inline: **bold**  *italic*  [[glossary term]]  [[term|shown text]]  {{sec:iii-F}}  {{pyq:13}}
```

To rebuild, run `python3 build.py`. It needs Node with Playwright and the Mukta, Poppins and Noto Sans Devanagari fonts. The build stops with an error if any link points to a glossary term, section or PYQ that doesn't exist.
