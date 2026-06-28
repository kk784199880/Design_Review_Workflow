# Batch 007: Literature Card Generation for Scoping Review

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

### Paper 31: LIT_electreng_2019_2_181

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_electreng_2019_2_181` |
| **Title** | A systematic review of the current state of collaborative mixed reality technologies: 2013–2018 |
| **Authors** | Ryan Anthony J. de Belen; Huyen N. Nguyen; Daniel Filonik; Dennis Del Favero; Tomasz Bednarz; 2 CSIRO Data61, Australian Technology Park, Eveleigh, NSW 2015, Astralia |
| **Year** | 2019 |
| **Journal / Venue** | AIMS Electronics and Electrical Engineering |
| **DOI** | 10.3934/electreng.2019.2.181 |
| **Source Database** | OpenAlex |
| **Citation Count** | 112 |
| **Keywords** | Perception; Computer science; Process (computing); Workload; Cognition; Object (grammar); Task (project management); Mixed reality; Systematic review; Human–computer interaction |
| **Review Theme (pre-assigned)** | Human-AI Co-creation |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://doi.org/10.3934/electreng.2019.2.181 |
| **Abstract** (1629 chars) | Over the last few decades, Mixed Reality (MR) interfaces have received great attention from academia and industry. Although a considerable amount of research has already been done to support collaboration between users in MR, there is still no systematic review to determine the current state of collaborative MR applications. In this paper, collaborative MR studies published from 2013 to 2018 were reviewed. A total of 259 papers have been categorised based on their application areas, types of display devices used, collaboration setups, and user interaction and experience aspects. The primary contribution of this paper is to present a high-level overview of collaborative MR influence across several research disciplines. The achievements from each application area are summarised. In addition, remarkable papers in their respective areas are highlighted. Among other things, our study finds that there are three complementary factors to support and enhance collaboration in MR environments: (i) annotation techniques, which provide non-verbal communication cues to users, (ii) cooperative object manipulation techniques, which divide complex 3D object manipulation process into simpler tasks between different users, and (iii) user perception and cognition studies, which aim to lessen cognitive workload for task understanding and completion, and to increase users’ perceptual awareness and presence. Finally, this paper identifies research gaps and future directions that can be useful for researchers who want to explore ways on how to foster collaboration between users and to develop collaborative applications in MR. |

---

### Paper 32: LIT_arxiv_2305_01185

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_arxiv_2305_01185` |
| **Title** | The AI Revolution in Education: Will AI Replace or Assist Teachers in Higher Education? |
| **Authors** | Cecilia Ka Yuk Chan; Louisa H.Y. Tsi |
| **Year** | 2023 |
| **Journal / Venue** | arXiv (Cornell University) |
| **DOI** | 10.48550/arxiv.2305.01185 |
| **Source Database** | OpenAlex |
| **Citation Count** | 112 |
| **Keywords** | Curriculum; Creativity; Psychology; Engineering ethics; Perspective (graphical); Mathematics education; Pedagogy; Computer science; Artificial intelligence; Engineering |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://arxiv.org/pdf/2305.01185 |
| **Abstract** (1789 chars) | This paper explores the potential of artificial intelligence (AI) in higher education, specifically its capacity to replace or assist human teachers. By reviewing relevant literature and analysing survey data from students and teachers, the study provides a comprehensive perspective on the future role of educators in the face of advancing AI technologies. Findings suggest that although some believe AI may eventually replace teachers, the majority of participants argue that human teachers possess unique qualities, such as critical thinking, creativity, and emotions, which make them irreplaceable. The study also emphasizes the importance of social-emotional competencies developed through human interactions, which AI technologies cannot currently replicate. The research proposes that teachers can effectively integrate AI to enhance teaching and learning without viewing it as a replacement. To do so, teachers need to understand how AI can work well with teachers and students while avoiding potential pitfalls, develop AI literacy, and address practical issues such as data protection, ethics, and privacy. The study reveals that students value and respect human teachers, even as AI becomes more prevalent in education. The study also introduces a roadmap for students, teachers, and universities. This roadmap serves as a valuable guide for refining teaching skills, fostering personal connections, and designing curriculums that effectively balance the strengths of human educators with AI technologies. The future of education lies in the synergy between human teachers and AI. By understanding and refining their unique qualities, teachers, students, and universities can effectively navigate the integration of AI, ensuring a well-rounded and impactful learning experience. |

---

### Paper 33: LIT_feduc_2023_1161777

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_feduc_2023_1161777` |
| **Title** | Do we still need teachers? Navigating the paradigm shift of the teacher's role in the AI era |
| **Authors** | Manuel Gentile; Giuseppe Città; Salvatore Perna; Mario Allegra |
| **Year** | 2023 |
| **Journal / Venue** | Frontiers in Education |
| **DOI** | 10.3389/feduc.2023.1161777 |
| **Source Database** | OpenAlex |
| **Citation Count** | 104 |
| **Keywords** | Paradigm shift; Manifesto; Field (mathematics); Computer science; Data science; Mathematics education; Engineering ethics; Psychology; Epistemology; Political science |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.frontiersin.org/articles/10.3389/feduc.2023.1161777/pdf |
| **Abstract** (536 chars) | Through a systematic analysis of the literature, this study analyzes the change in the teacher's role triggered by the integration of AI into educational systems. The picture offered by the systematic analysis of the literature conducted in this study reveals a less than total awareness of the urgency with which the challenges imposed by AI in the educational field must be addressed. We propose a manifesto to guide the evolution of the teachers' role according to the paradigm shift concept proposed by Kuhn in the scientific field. |

---

### Paper 34: LIT_arxiv_2303_10158

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_arxiv_2303_10158` |
| **Title** | Data-centric Artificial Intelligence: A Survey |
| **Authors** | Daochen Zha; Zaid Pervaiz Bhat; Kwei-Herng Lai; Fan Yang; Zhimeng Jiang; Shaochen Zhong; Xia Hu |
| **Year** | 2023 |
| **Journal / Venue** | arXiv (Cornell University) |
| **DOI** | 10.48550/arxiv.2303.10158 |
| **Source Database** | OpenAlex |
| **Citation Count** | 99 |
| **Keywords** | Computer science; Data science; Enabling; Data quality; Field (mathematics); GRASP; Quality (philosophy); Domain (mathematical analysis); Inference; Automation |
| **Review Theme (pre-assigned)** | Human-AI Co-creation |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://arxiv.org/pdf/2303.10158 |
| **Abstract** (1342 chars) | Artificial Intelligence (AI) is making a profound impact in almost every domain. A vital enabler of its great success is the availability of abundant and high-quality data for building machine learning models. Recently, the role of data in AI has been significantly magnified, giving rise to the emerging concept of data-centric AI. The attention of researchers and practitioners has gradually shifted from advancing model design to enhancing the quality and quantity of the data. In this survey, we discuss the necessity of data-centric AI, followed by a holistic view of three general data-centric goals (training data development, inference data development, and data maintenance) and the representative methods. We also organize the existing literature from automation and collaboration perspectives, discuss the challenges, and tabulate the benchmarks for various tasks. We believe this is the first comprehensive survey that provides a global view of a spectrum of tasks across various stages of the data lifecycle. We hope it can help the readers efficiently grasp a broad picture of this field, and equip them with the techniques and further research ideas to systematically engineer data for building AI systems. A companion list of data-centric AI resources will be regularly updated on https://github.com/daochenzha/data-centric-AI |

---

### Paper 35: LIT_j_system_2024_103225

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_j_system_2024_103225` |
| **Title** | Academic communication with AI-powered language tools in higher education: From a post-humanist perspective |
| **Authors** | Amy Wanyu Ou; Christian Stöhr; Hans Malmström |
| **Year** | 2024 |
| **Journal / Venue** | System |
| **DOI** | 10.1016/j.system.2024.103225 |
| **Source Database** | OpenAlex |
| **Citation Count** | 99 |
| **Keywords** | Viewpoints; Humanism; Thematic analysis; Perspective (graphical); Pedagogy; Agency (philosophy); English for academic purposes; Higher education; Mathematics education; Identity (music) |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://doi.org/10.1016/j.system.2024.103225 |
| **Abstract** (1454 chars) | AI-powered language tools (AILTs) are commonly used by university students, yet there is a limited understanding of how students utilise and perceive these tools in everyday academic communication practice. Employing a post-humanist lens and based on over 1700 open-ended comments from a nationwide student survey, this qualitative study examined students' lived AILT experiences to explicate the impact of AILTs on academic communication in higher education learning and assessment. Thematic analysis of the data shows that students' academic writing is realised by assemblages of distributed spatial and personal linguistic repertoires, underscoring AILT's role in enhancing students' communicative performance and personal language development. AILTs are also conducive to transforming the academic writing process into an additional learning space. Students have developed a new identity as spatially advised learners, enabling them to assert their agency in terms of language development and subject-content knowledge while also holding critical perspectives on the limitations of AI. Furthermore, the findings point to divergent and eclectic student viewpoints on the ethical concerns of AILTs in assessment in the absence of university instructions. The study discusses implications for university policymaking and pedagogy in developing teaching and assessment methods that match students' stances and needs in AI-mediated academic communication. |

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
