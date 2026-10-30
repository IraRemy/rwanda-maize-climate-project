# Thesis build

Builds the thesis draft from the department template (Kyungdong University Global, Smart Computing,
`template/Smart_Computing_Thesis_Template_2026.dotx`) and the text in `content/`.

```
python reports/thesis_build/make_diagrams.py    # 4 diagrams -> figures/
python reports/thesis_build/build_thesis.py     # -> reports/final/Thesis_Draft_v2.docx
```

| File | Content |
|---|---|
| `content/ch1_ch2.py` | Chapter 1 Introduction, Chapter 2 Literature review (5 related studies, Table 2.1) |
| `content/ch3_ch4.py` | Chapter 3 Methodology, Chapter 4 System design and implementation |
| `content/ch5_ch6.py` | Chapter 5 Results and discussion, Chapter 6 Conclusion |
| `content/front_back.py` | Title, abstract, acknowledgement, abbreviations, appendices A-E |
| `content/references.py` | IEEE references; numbered in order of first citation `[@key]` |
| `build_thesis.py` | Fills the template using its own styles (Chapters, Sections, Caption, Appendix_Head) |

Notes
- Chapter, section, figure and table numbers, the table of contents and the lists of figures and
  tables are Word fields. Word updates them when the file is opened (accept the prompt), or
  right-click a list and choose Update Field > Update entire table.
- Placeholders highlighted in yellow must be filled in: your name, student ID, supervisor's name and
  the submission date (the template's sample date is replaced).
- Rebuilding overwrites `reports/final/Thesis_Draft_v2.docx`. Once you start editing the draft in
  Word, save your edited version under a new name.
- Every number in Chapter 5 comes from `outputs/tables/`. If the results change, rebuild.
