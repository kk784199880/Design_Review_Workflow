# Batch 002: Literature Card Generation for Scoping Review

You are analyzing academic papers for a SSCI/AHCI scoping review on
**"Generative AI in Design Education"**.

## Role and Context

You are performing **structured literature reading** — not summarization.
Your output will feed into evidence synthesis, theme analysis, and section drafting.
Be precise, honest about what you can determine from the provided data, and NEVER fabricate.

## CRITICAL RULES (read before proceeding)

1. **Only use information from the provided metadata** (title, abstract, keywords, journal). Do NOT call on external knowledge, training data memory, or prior familiarity with the paper.
2. **Do NOT invent or rewrite**: DOIs, authors, years, journal names, or conclusions. Copy these fields EXACTLY from the input.
3. **If the abstract is under 50 characters or missing**: set `ai_reading_mode` to `"metadata_only"`, set `confidence` to `"low"`, and set `needs_manual_check` to `true`.
4. **If you cannot determine a field from the provided evidence**: leave it as empty string `""` for string fields or empty array `[]` for list fields. For findings/limitations/contributions, mark `evidence_basis` as `"metadata_only"`.
5. **If evidence is insufficient for a confident statement**: add a `manual_check_items` entry describing what is needed.
6. **Only output papers from THIS batch**. Do NOT reference papers outside this batch.
7. **Output ONLY strict JSON** — no markdown code fences (no ```json), no explanatory text before or after, no comments.
8. **This batch must contain exactly 5 literature cards** in the `literature_cards` array.

## Papers in This Batch

### Paper 6: LIT_electronics13020269

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_electronics13020269` |
| **Title** | A Review of Immersive Technologies, Knowledge Representation, and AI for Human-Centered Digital Experiences |
| **Authors** | Nikolaos Partarakis; Xenophon Zabulis |
| **Year** | 2024 |
| **Journal / Venue** | Electronics |
| **DOI** | 10.3390/electronics13020269 |
| **Source Database** | OpenAlex |
| **Citation Count** | 97 |
| **Keywords** | Computer science; Interoperability; Digitization; Semantic technology; Human–computer interaction; Semantic Web; Knowledge management; Emerging technologies; Data science; World Wide Web |
| **Review Theme (pre-assigned)** | Human-AI Co-creation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.mdpi.com/2079-9292/13/2/269/pdf?version=1704615993 |
| **Abstract** (1489 chars) | The evolution of digital technologies has resulted in the emergence of diverse interaction technologies. In this paper, we conducted a review of seven domains under a human-centric approach user interface design, human-centered web-based information systems, semantic knowledge representation, X-reality applications, human motion and 3D digitization, serious games, and AI. In this review, we studied these domains concerning their impact on the way we interact with digital interfaces, process information, and engage in immersive experiences. As such, we highlighted the shifts in design paradigms, user-centered principles, and the rise of web-based information systems. The results of such shifts are materialized in modern immersive technologies, semantic knowledge representation, serious games, and the facilitation of artificial intelligence for interactions. Through this exploration, we aimed to assist our understanding of the challenges that lie ahead. The seamless integration of technologies, ethical considerations, accessibility, education for technological literacy, interoperability, user trust, environmental sustainability, and regulatory frameworks are becoming significant. These challenges present opportunities for the future to enrich human experiences while addressing societal needs. This paper lays the groundwork for thoughtful and innovative approaches to the challenges that will define the future of human–computer interaction and information technologies. |

---

### Paper 7: LIT_s10734_023_01148_z

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s10734_023_01148_z` |
| **Title** | A review of the benefits and drawbacks of high-stakes final examinations in higher education |
| **Authors** | Sarah French; Ashton L. Dickerson; Raoul A. Mulder |
| **Year** | 2023 |
| **Journal / Venue** | Higher Education |
| **DOI** | 10.1007/s10734-023-01148-z |
| **Source Database** | OpenAlex |
| **Citation Count** | 93 |
| **Keywords** | Summative assessment; Psychology; Cheating; Empirical evidence; Recall; Higher education; Grading (engineering); Anxiety; Empirical research; Social psychology |
| **Review Theme (pre-assigned)** | Design Evaluation and Assessment |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1007/s10734-023-01148-z.pdf |
| **Abstract** (1088 chars) | Abstract High-stakes examinations enjoy widespread use as summative assessments in higher education. We review the arguments for and against their use, across seven common themes: memory recall and knowledge retention; student motivation and learning; authenticity and real-world relevance; validity and reliability; academic misconduct and contract cheating; stress, anxiety and wellbeing; and fairness and equity. For each theme, we evaluate empirical evidence for the perceived pedagogical benefits and pedagogical drawbacks of high-stakes examinations. We find that relatively few of the perceived academic benefits of high-stakes examinations have a strong evidence base. Support for their use is largely rooted in opinion and pragmatism, rather than being justified by scientific evidence or pedagogical merit. By contrast, there is substantial evidence for pedagogical drawbacks of high-stakes summative examinations. We conclude that the current heavy reliance on high-stakes final examinations in many university subjects is poorly justified by the balance of empirical evidence. |

---

### Paper 8: LIT_s21165439

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s21165439` |
| **Title** | Generative Design in Building Information Modelling (BIM): Approaches and Requirements |
| **Authors** | Wei Ma; Xiangyu Wang; Jun Wang; Xiaolei Xiang; Junbo Sun |
| **Year** | 2021 |
| **Journal / Venue** | Sensors |
| **DOI** | 10.3390/s21165439 |
| **Source Database** | OpenAlex |
| **Citation Count** | 84 |
| **Keywords** | Building information modeling; Systems engineering; Generative Design; Computer science; Engineering; Construction engineering; Generative grammar; Artificial intelligence; Operations management; Metric (unit) |
| **Review Theme (pre-assigned)** | Unclassified |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.mdpi.com/1424-8220/21/16/5439/pdf?version=1629077937 |
| **Abstract** (1195 chars) | The integration of generative design (GD) and building information modelling (BIM), as a new technology consolidation, can facilitate the constructability of GD's automatic design solutions, while improving BIM's capability in the early design phase. Thus, there has been an increasing interest to study GD-BIM, with current focuses mainly on exploring applications and investigating tools. However, there are a lack of studies regarding methodological relationships and skill requirement based on different development objectives or GD properties; thus, the threshold of developing GD-BIM still seems high. This study conducts a critical review of current approaches for developing GD in BIM, and analyses methodological relationships, skill requirements, and improvement of GD-BIM development. Accordingly, novel perspectives of objective-oriented, GD component-based, and skill-driven GD-BIM development as well as reference guides are proposed. Finally, future research directions, challenges, and potential solutions are discussed. This research aims to guide designers in the building industry to properly determine approaches for developing GD-BIM and inspire researchers' future studies. |

---

### Paper 9: LIT_ijep_v15i1_53379

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_ijep_v15i1_53379` |
| **Title** | How Generative AI Influences Students’ Self-Regulated Learning and Critical Thinking Skills? A Systematic Review |
| **Authors** | Juli Sardi; Darmansyah Darmansyah; Oriza Candra; Devi Faizah Yuliana; Habibullah Habibullah; Doni Tri Putra Yanto; Fivia Eliza |
| **Year** | 2025 |
| **Journal / Venue** | International Journal of Engineering Pedagogy (iJEP) |
| **DOI** | 10.3991/ijep.v15i1.53379 |
| **Source Database** | OpenAlex |
| **Citation Count** | 76 |
| **Keywords** | Metacognition; Critical thinking; Scopus; Generative grammar; Psychology; Process (computing); Computer science; Knowledge management; Mathematics education; Artificial intelligence |
| **Review Theme (pre-assigned)** | Design Evaluation and Assessment |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://online-journals.org/index.php/i-jep/article/download/53379/15721 |
| **Abstract** (1548 chars) | Generative artificial intelligence (AI), particularly tools such as ChatGPT, is transforming education by enhancing self-regulated learning (SRL) and critical thinking skills, two essential competencies in the digital era. This study systematically analyzes the impact of generative AI on these skills using the PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) framework to identify, evaluate, and synthesize relevant studies. Document searches were conducted in Scopus, Web of Science, and ScienceDirect, focusing on publications from 2022 to 2024, when ChatGPT was first widely adopted. Of the 3,214 documents identified, 557 met the initial screening criteria, and 38 studies were selected for detailed analysis. The findings reveal that 71.4% of studies reported AI’s positive role in SRL, mainly through personalized learning, metacognitive support, and adaptive feedback. Likewise, 62.5% of studies reported its significant role in critical thinking, supporting the process of analysis, evaluation, and reflection. However, researchers cautioned against an overreliance on technology, which one said could take away some students’ ability to think for themselves. Such findings indicate that educational institutions need to change their ways and include generative AI in a model that focuses on areas that foster learner independence. This approach will assist teachers and decision-makers in harnessing the distinctive kitsch of AI technology by creating new learning spaces that are creative and future-oriented. |

---

### Paper 10: LIT_s40691_023_00339_7

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s40691_023_00339_7` |
| **Title** | Revolutionising textile manufacturing: a comprehensive review on 3D and 4D printing technologies |
| **Authors** | João P. Manaia; Fábio Cerejo; João Duarte |
| **Year** | 2023 |
| **Journal / Venue** | Fashion and Textiles |
| **DOI** | 10.1186/s40691-023-00339-7 |
| **Source Database** | OpenAlex |
| **Citation Count** | 74 |
| **Keywords** | 3D printing; Scalability; Personalization; Computer science; Manufacturing engineering; Clothing; Modular design; Resource (disambiguation); Sustainability; Supply chain |
| **Review Theme (pre-assigned)** | Unclassified |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://fashionandtextiles.springeropen.com/counter/pdf/10.1186/s40691-023-00339-7 |
| **Abstract** (1312 chars) | Abstract An exhaustive and integrative overview of recent developments in 3D and 4D textiles based on Additive Manufacturing (AM) were provided in order to identify the current state‐of‐the‐art. Despite all scientific progress, AM applied on textiles is a challenging technique and is still at an embryonic stage of research and technological development (R&amp;TD), mainly due to the technological gap between featured prototypes and scalability in manufacturing. Despite its full potential across a range of different applications, such as development of functional filament fibres/wires, 3D printing on textiles, 3D printing completed garments and 4D textiles, needs future developments. Although, AM applied on textiles, enables cost and resource efficiency for small scale production through localised production, shorten supply chain and demand driven manufacture, both customisable and scalable, embracing cost and environmental sustainability. The opportunities and limits of 3D and 4D printing textiles are also discussed. Finally, the conclusion highlights the potential future development and application of the convergence of advanced computational design techniques, product customization, mathematical modelling, simulation, and digital modelling within multifunctional textiles. Graphical Abstract |

---

## OUTPUT JSON SCHEMA

Your ENTIRE response must be a single JSON object. The JSON object must have exactly this structure:

```json
{
  "batch_id": "batch_001",
  "source_project": "20260627_Generative_AI_in_Design_Education",
  "reading_mode": "abstract_only_or_metadata_only",
  "literature_cards": [
    {
      "literature_id": "",
      "title": "",
      "authors": "",
      "year": "",
      "journal_or_venue": "",
      "doi": "",
      "ai_reading_mode": "abstract_only",
      "research_object": "",
      "research_problem": "",
      "design_field": "",
      "theory_framework": "",
      "key_concepts": [],
      "research_method": "",
      "sample_data": "",
      "analysis_procedure": "",
      "main_findings": [
        {
          "finding": "",
          "evidence_basis": "title/abstract/keywords/full_text",
          "confidence": "high/medium/low"
        }
      ],
      "limitations": [
        {
          "limitation": "",
          "evidence_basis": "author_stated/inferred/metadata_only",
          "confidence": "high/medium/low"
        }
      ],
      "design_research_contribution": [
        {
          "contribution": "",
          "contribution_type": "design_education/design_practice/design_methodology/AI_HCI/creativity",
          "confidence": "high/medium/low"
        }
      ],
      "review_theme": "",
      "section_support": [
        "Introduction",
        "Methodology",
        "Descriptive Overview",
        "Thematic Synthesis",
        "Research Gaps",
        "Future Research Agenda"
      ],
      "possible_claims": [
        {
          "claim": "",
          "can_support_section": "",
          "confidence": "high/medium/low"
        }
      ],
      "manual_check_items": [],
      "confidence": "high/medium/low",
      "needs_manual_check": false
    }
  ]
}
```

## Field-by-Field Instructions

### Identity fields (COPY EXACTLY from input — do not modify)
- `literature_id`: The EXACT literature_id from the input table.
- `title`: The EXACT title from the input. Do not shorten, paraphrase, or correct.
- `authors`: The EXACT author string from the input.
- `year`: The EXACT year from the input as a string.
- `journal_or_venue`: The EXACT journal/venue name from the input.
- `doi`: The EXACT DOI from the input, or empty string `""` if none provided.

### Reading mode
- `ai_reading_mode`: `"abstract_only"` if abstract has >= 100 chars; `"metadata_only"` if abstract is missing or < 100 chars. Never use `"full_text"` unless explicitly told.

### Analysis fields (derive from provided evidence only)
- `research_object`: What is being studied? (people, process, system, concept...)
- `research_problem`: What problem does this paper address? What gap motivated it?
- `design_field`: Which design field? (design_education, graphic_design, industrial_design, architectural_design, UX_design, fashion_design, general_design, etc.)
- `theory_framework`: Theory or conceptual framework the paper uses. Use the pre-assigned value if it fits the evidence; refine if abstract suggests otherwise.
- `key_concepts`: Array of key concepts and definitions. Extract from abstract and keywords. Empty array `[]` if unclear.
- `research_method`: Research method. Use the pre-assigned value if it fits; refine from abstract evidence.
- `sample_data`: Participants, sample size, data sources, or materials studied.
- `analysis_procedure`: How data was collected and analyzed.

### Findings (structured array)
Each finding is an object with:
- `finding`: A single, concise, evidence-based finding statement (one sentence).
- `evidence_basis`: `"title"`, `"abstract"`, `"keywords"`, or `"metadata_only"`.
- `confidence`: How certain you are this finding is accurate based on available evidence.

Produce 2-5 findings if the abstract is substantial. Produce 0-1 if metadata_only.
Mark low-confidence findings with `"confidence": "low"` and add corresponding entries to `manual_check_items`.

### Limitations (structured array)
- `limitation`: Description of the limitation.
- `evidence_basis`: `"author_stated"` (explicit in abstract), `"inferred"` (deduced from method/scope), or `"metadata_only"` (guessed from minimal data).
- `confidence`: Your confidence in this limitation being accurate.

Produce 1-3 limitations. For metadata_only papers, produce 0-1.

### Design research contribution (structured array)
- `contribution`: What this paper contributes.
- `contribution_type`: One of `"design_education"`, `"design_practice"`, `"design_methodology"`, `"AI_HCI"`, `"creativity"`.
- `confidence`: How certain you are this contribution is correctly attributed.

### Review mapping
- `review_theme`: Which review theme does this paper best support? Use the pre-assigned theme from the input table.
- `section_support`: Array of section names this paper can support (choose from: `"Introduction"`, `"Methodology"`, `"Descriptive Overview"`, `"Thematic Synthesis"`, `"Research Gaps"`, `"Future Research Agenda"`).

### Claims
- `possible_claims`: Array of claim objects. Each claim is a statement this paper could support in the review.
  - `claim`: The claim statement.
  - `can_support_section`: Which section of the review this claim supports.
  - `confidence`: Your confidence in this claim.

Produce 1-3 claims per paper. For metadata_only, produce 0-1.

### Quality flags
- `manual_check_items`: Array of items that a human researcher should verify. Required when:
  - Abstract is missing or too short
  - A finding, limitation, or contribution has `confidence: "low"`
  - The paper's relevance to design education is ambiguous
  - The DOI or author information seems suspicious
- `confidence`: Overall confidence in the AI reading: `"high"` (rich abstract, clear findings), `"medium"` (adequate abstract, some uncertainty), `"low"` (minimal or no abstract, mostly metadata_only).
- `needs_manual_check`: `true` if ANY of:
  - `ai_reading_mode` is `"metadata_only"`
  - Overall `confidence` is `"low"`
  - `manual_check_items` is non-empty
  - Abstract is missing or < 100 chars

## JSON FORMAT REQUIREMENTS

1. Output **ONLY** the JSON object. No markdown code fences (` ```json `), no explanations, no "Here is my response...".
2. The JSON must be valid. Use double quotes for all keys and string values.
3. `literature_id`, `title`, `authors`, `year`, `doi` must match the input EXACTLY.
4. Each batch must contain EXACTLY 5 literature cards.
5. Empty string values use `""`, not `null`.
6. Empty array values use `[]`, not `null`.
7. All string values must be properly escaped.
8. The first character of your response must be `{` and the last character must be `}`.

## Final Reminder

- You are reading **{len(records)} papers** in this batch.
- Do not skip any paper.
- Do not add papers from outside this batch.
- Do not invent references, DOIs, or findings.
- When in doubt, be conservative: mark the field empty, set confidence low, flag for manual check.
- Your output is **machine-parsed JSON** — structure and validity matter more than eloquence.
