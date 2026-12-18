# MP SI General Studies: Notes and Question Banks

- **GS Paper II (Part A):** notes for syllabus points **ii, iii, iv, vi, vii** (science and tech, IT/AI/robotics/nano/bio/space/IPR, environment and EIA, new tech applications, energy), built from the previous-year PYQ set, plus a question bank and a current-affairs bank.
- **GS Paper I (Part A), point (i):** the line "accounts of social life given by travellers who came to the subcontinent in the 11th–14th centuries", with the earlier and later travellers and the books and authors the paper asks about.
- **GS Paper I Part A (rest) and Part B:** modern India and Indian society; the Constitution, polity and social justice, article by article.

| File | What it is |
|---|---|
| `GS_Paper2_Notes_Bilingual.pdf` | Main notes, English + हिन्दी |
| `GS_Paper2_Notes_English.pdf` | The same notes, English only |
| `GS_Paper2_Question_Bank_Bilingual.pdf` | 500 MCQs (100 per unit) with answer keys and explanations |
| `GS_Paper2_Question_Bank_English.pdf` | The same question bank, English only |
| `GS_Paper2_Question_Bank_With_Answers_Bilingual.pdf` / `_English.pdf` | The same 500 MCQs with the answer and explanation right under every question |
| `GS_Paper2_Current_Affairs_Bilingual.pdf` | **Current Affairs 2025–26**: 300 MCQs (Jan 2025 – Nov 2026) in 10 areas, the solved current-affairs PYQs of the 2026 paper, a "last four months" revision page and a watch-list |
| `GS_Paper2_Current_Affairs_English.pdf` | The same current-affairs bank, English only |
| `GS_Paper1_Travellers_Bilingual.pdf` | **Paper I: travellers' accounts and history books.** 8 chapters (big picture and master timeline; before the 11th c.; Al-Biruni and Al-Idrisi; Marco Polo, the friars and Ibn Battuta; Vijayanagara and Bahmani visitors; Mughal-era travellers and colonial surveyors; books and authors; theme-wise revision with MP links), the 8 solved traveller/book PYQs, 136 practice MCQs, one-liners and a glossary |
| `GS_Paper1_Travellers_English.pdf` | The same Paper I notes, English only |
| `GS_Paper1_PartA_Notes_Bilingual.pdf` | **Paper I Part A: modern India and society.** Company rule, wars and land systems; 1857 and colonial cities; Gandhi; making of the Constitution; integration and reorganisation (MP's formation); Indian society, diversity and globalisation; demography of India and MP, MP tribes; women, population, poverty and urbanisation. 97 MCQs, one-liners |
| `GS_Paper1_PartA_Notes_English.pdf` | The same, English only |
| `GS_Paper1_PartB_Notes_Bilingual.pdf` | **Paper I Part B: Constitution, polity and social justice.** Sources and structure, rights and duties, Union and States, judiciary, Centre–State, elections, emergency and amendments, Panchayati Raj and municipalities, bodies, pressure groups, vulnerable sections and MP schemes, poverty and hunger, and an articles master sheet. 97 MCQs, one-liners |
| `GS_Paper1_PartB_Notes_English.pdf` | The same, English only |
| `GS_Paper1_Ancient_Medieval_Bilingual.pdf` | **Paper I: ancient and medieval India.** Harappa, Mauryas, Guptas and Harsha, Bhakti–Sufi, Vijayanagara and Bahmanis, Mughals, with MP links. 69 MCQs, one-liners |
| `GS_Paper1_Ancient_Medieval_English.pdf` | The same, English only |
| `GS_Paper2_Gap_Filler_Bilingual.pdf` | **Paper II Part A gap-filler.** An audit of the Paper II notes for points ii, iii, iv, vi and vii against the syllabus and all 27 PYQs, plus only the missing pieces: motion and numericals, reactions, body systems and genetics, deeper computer, robotics, AI and biotech concepts, MP environment, police and energy facts, confused pairs. 100 MCQs, one-liners |
| `GS_Paper2_Gap_Filler_English.pdf` | The same, English only |
| `GS_Paper2_Predicted_Questions_Bilingual.pdf` | **Paper II Part A predicted questions.** Each of the 27 PYQs turned into the two most likely next questions (answer + where to read), then only the ~20 concepts missing from both the notes and the gap-filler. 25 MCQs |
| `GS_Paper2_Predicted_Questions_English.pdf` | The same, English only |
| `GS_Mains_Plan_Bilingual.pdf` | **Mains strategy and 60-day plan**: the advice of the video "MPSI mains 2 month full strategy" unit by unit, corrections to the video, what our PDFs cover and what is missing, and a day-by-day plan for both papers |
| `GS_Mains_Plan_English.pdf` | The same plan, English only |
| `*.html` | The same documents as web pages |

## How the notes are organised
- Every topic is split into **Level 1 Beginner → Level 2 Intermediate → Level 3 Advanced**.
- Every underlined term links to the **glossary**. Each glossary entry links back to every place the term is used.
- **§ chips** link to the one section where a fact is explained, so nothing is written twice.
- Each **PYQ** links to the section that teaches it, and each section shows which PYQs came from it.
- A separate question bank has 100 MCQs per unit, sorted Level 1 → 3, with an answer key, explanations and the notes section (§) to revise for each question.

## Editing
Content lives in `content/`:
- `u2.txt`, `u3a.txt`, `u3b.txt`, `u3c.txt`, `u4.txt`, `u6.txt`, `u7.txt`: the unit notes
- `glossary.txt`: one line per term, `Term; alias | हिंदी | unit | English :: Hindi`
- `pyqs.py`: the previous-year questions
- `mcqs.py`: the first 91 practice MCQs (with their § sections) and the one-liners
- `ca/meta.py`: current-affairs sections, the solved current-affairs PYQs (`CA_PYQS`) and the watch-list of upcoming events (`WATCH`)
- `ca/<a–j>_*.py`: current-affairs questions, written with `ca/cahelpers.py` (`CQ`, `CS`, `CAR` = the qbank helpers plus an event date such as `"Feb 2026"`). Questions dated Aug–Nov 2026 appear automatically on the "last four months" page.
- `p1/ch1-2.txt`, `p1/ch3-4.txt`, `p1/ch5-6.txt`, `p1/ch7-8.txt`: the Paper I travellers chapters T1–T8 (same markup; `{{tq:3}}` links a Paper I PYQ and `@tq 3, 5` adds an "asked" row)
- `p1/glossary.txt`: Paper I terms (kept separate from the Paper II glossary); `p1/meta.py`: the solved PYQs (`TQ`) and one-liners; `p1/practice.py`: the practice MCQs, written with the `Q`, `S`, `AR` helpers
- `plan/plan.txt`: the mains strategy and 60-day plan (same markup)
- `pa/a*.txt`, `pb/b*.txt`: Paper I Part A and Part B chapters (same markup); `pa/practice.py`, `pb/practice.py` (and `pc/` for ancient and medieval, `pd/` for the Paper II gap-filler, `pe/` for predicted questions): their MCQs, one-liners (`ONELINERS`) and answer-sheet notes (`PYQ_NOTES`)
- `qbank/<unit>.py`: the remaining question-bank items, written with the helpers in `qbank/qhelpers.py` (`Q` = single answer, `S` = statements, `AR` = assertion–reason). Options are shuffled deterministically. The build checks that each unit has exactly 100 questions.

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

To rebuild, run `python3 build.py` (add `--only=current`, `--only=notes`, `--only=question`, `--only=travellers`, `--only=parta`, `--only=partb`, `--only=ancient`, `--only=gap`, `--only=predicted` or `--only=plan` to render just one PDF pair, or `--html-only` to skip PDFs). It needs Node with Playwright and the Mukta, Poppins and Noto Sans Devanagari fonts. The build stops with an error if any link points to a glossary term, section or PYQ that doesn't exist.
