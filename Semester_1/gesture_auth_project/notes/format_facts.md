# Format facts (verified from docs/Report format .docx XML)

Source: word/document.xml (sectPr), word/styles.xml, word/header1.xml, word/footer1.xml.

| Item | Value in template XML | Note |
|---|---|---|
| Page size | w=12240, h=15840 twips = 21.59 x 27.94 cm | US Letter portrait |
| Margin top | 851 twips = 1.50 cm | matches project_details.md |
| Margin bottom | 1135 twips = 2.00 cm | matches |
| Margin left | 1800 twips = 3.18 cm (~3.2) | matches |
| Margin right | 1325 twips = 2.34 cm (~2.3) | matches |
| Header / footer distance | 720 twips = 1.27 cm | gutter 0 |
| Document default font | Times New Roman (ascii/hAnsi/cs) | docDefaults |
| Style `Normal` | 13 pt (sz 26), line 276 (1.15), 10 pt after | |
| Style `Body Text` | 12 pt (sz 24), single (240), justified, 0 after | font attribute is the typo "Times New" (falls back to default); lang en-GB |
| Style `Heading 1` | bold, ALL CAPS, 14 pt (sz 28), centred, numbered (numId 1), line 480, 18 pt before | |
| Style `Heading 2` | bold, ALL CAPS, 13 pt (inherited from Normal), numbered level 2, line 360, 18 pt before | |
| Run sizes used in document.xml | 12 pt (292 runs), 14 pt (40), 13 pt (27), 16 pt (24), others rare | cover/title use 14-18 pt |
| Line spacing in document.xml | mostly 240 (single); 360 (1.5) in 14 paragraphs | project_details.md says 1.5 for body until guide decides |
| Header | one paragraph, right-aligned, PAGE field | page number top right confirmed |
| Footer | empty (no PAGE field) | |
| Custom styles | cfr_submittedby, cfr_Scholarname, cfr_certificatesignee, cfr_supervisordetail (used on cover/certificate); cfr_Abstractheading, cfr_Acknowledgementtitle, cfr_Ackcontent are referenced by paragraphs but not found as styleId in styles.xml - check when building | |

Points to resolve (also in notes/todo_for_me.md):
- Template body is 12 pt (Body Text) but `Normal` is 13 pt; use 12 pt as stated in CLAUDE.md.
- Heading sizes in template are 14 pt (H1) and 13 pt (H2); CLAUDE.md says "~14-16 pt".
- Only one section in the document (single sectPr): no separate front-matter page numbering.
