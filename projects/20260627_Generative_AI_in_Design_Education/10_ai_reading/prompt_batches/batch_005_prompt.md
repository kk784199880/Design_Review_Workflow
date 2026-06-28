# Batch 005: Literature Card Generation for Scoping Review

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

### Paper 21: LIT_1_20_5_02

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_1_20_5_02` |
| **Title** | Prompting Higher Education Towards AI-Augmented Teaching and Learning Practice |
| **Authors** | Bronwyn Eager; Ryan Brunton |
| **Year** | 2023 |
| **Journal / Venue** | Journal of University Teaching and Learning Practice |
| **DOI** | 10.53761/1.20.5.02 |
| **Source Database** | OpenAlex |
| **Citation Count** | 249 |
| **Keywords** | Affordance; Higher education; Instructional design; Teaching method; Leverage (statistics); Computer science; Augmented reality; Psychology; Mathematics education; Pedagogy |
| **Review Theme (pre-assigned)** | Design Education and Pedagogy |
| **Research Method (pre-assigned)** | Case Study |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://ro.uow.edu.au/cgi/viewcontent.cgi?article=3299&context=jutlp |
| **Abstract** (885 chars) | Large Language Models (LLMs) and conversational-style generative artificial intelligence (AI) are causing major disruption to higher education pedagogy. The emergence of tools like ChatGPT has raised concerns about plagiarism detection but also presents opportunities for educators to leverage AI to build supportive learning environments. In this commentary, we explore the potential of AI-augmented teaching and learning practice in higher education, discussing both the productive affordances and challenges associated with these technologies. We offer instructional advice for writing instructional text to guide the generation of quality outputs from AI models, as well as a case study to illustrate using AI for assessment design. Ultimately, we suggest that AI should be seen as one tool among many that can be used to enhance teaching and learning outcomes in higher education. |

---

### Paper 22: LIT_2331186x_2023_2290342

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_2331186x_2023_2290342` |
| **Title** | Critical thinking in the AI era: An exploration of EFL students’ perceptions, benefits, and limitations |
| **Authors** | Darwin Darwin; Diyenti Rusdin; Nur Mukminatien; Nunung Suryati; Ekaning Dewanti Laksmi; Marzuki Marzuki |
| **Year** | 2023 |
| **Journal / Venue** | Cogent Education |
| **DOI** | 10.1080/2331186x.2023.2290342 |
| **Source Database** | OpenAlex |
| **Citation Count** | 227 |
| **Keywords** | Critical thinking; Generalizability theory; Psychology; Context (archaeology); Scrutiny; Perception; Mathematics education; Developmental psychology; Neuroscience; Political science |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Qualitative (Interview / Focus Group) |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.tandfonline.com/doi/pdf/10.1080/2331186X.2023.2290342?needAccess=true |
| **Abstract** (1585 chars) | This study aimed to provide an in-depth understanding of English as a Foreign Language (EFL) students’ perceptions concerning both the benefits and limitations of Artificial Intelligence (AI) in the context of critical thinking. Utilizing a qualitative research design that focuses on case studies and employs semi-structured interviews, seven master’s degree students from two different Indonesian universities were purposively selected for the sample. The findings revealed a complex view of critical thinking that involves questioning norms, analyzing context, and evaluating evidence. Students acknowledged AI’s utility in enriching various facets of critical thinking, such as academic research and theory scrutiny. However, concerns were also raised about AI’s limitations, including lack of personalization, potential for echo chambers, and difficulties in nuanced understanding. The study concludes that AI can be an asset in the development of critical thinking skills, but with caveats that require careful management. A balanced approach that capitalizes on AI’s strengths while being aware of its limitations is necessary for cultivating robust critical thinking abilities among EFL students. Limitations of the study include its reliance on self-reported data, which may introduce biases, and the heterogeneity in the participants’ backgrounds, affecting generalizability. Future research may consider more objective measures such as observations or psychometric tests, and investigate pedagogical methods for integrating critical thinking and AI applications effectively. |

---

### Paper 23: LIT_su151814025

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_su151814025` |
| **Title** | Generative AI and ChatGPT in School Children’s Education: Evidence from a School Lesson |
| **Authors** | Jussi S. Jauhiainen; Agustín Garagorry Guerra |
| **Year** | 2023 |
| **Journal / Venue** | Sustainability |
| **DOI** | 10.3390/su151814025 |
| **Source Database** | OpenAlex |
| **Citation Count** | 201 |
| **Keywords** | Generative grammar; Mathematics education; Test (biology); Generative model; Adaptation (eye); Psychology; Pedagogy; Computer science; Artificial intelligence; Neuroscience |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.mdpi.com/2071-1050/15/18/14025/pdf?version=1695347129 |
| **Abstract** (1381 chars) | In 2023, the global use of generative AI, particularly ChatGPT-3.5 and -4, witnessed a significant surge, sparking discussions on its sustainable implementation across various domains, including education from primary schools to universities. However, practical testing and evaluation in school education are still relatively unexplored. This article examines the utilization of generative AI in primary school education. The study involved 110 pupils, aged 8–14 years old, studying in the 4th–6th grades across four classes in two schools. Using laptops, pupils participated in test lessons where content, text, figures, and exercises were generated and modified using generative AI, specifically ChatGPT-3.5. The results demonstrated that it was possible to use ChatGPT-3.5, as one example of generative AI, to personify learning material so that it would meet the knowledge and learning skills of pupils with different levels of knowledge. A clear majority of pupils enjoyed learning the generative AI-modified material. There is a promising potential of generative AI use in school education, supporting pupils’ motivated learning and skills development. However, these tools need to be developed, refined and optimized to ensure proper adaptation and to create impactful, inclusive, and sustainable learning in schools to benefit pupils, teachers and education managers alike. |

---

### Paper 24: LIT_jcal_12988

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_jcal_12988` |
| **Title** | <scp>AI</scp> in teacher education: Unlocking new dimensions in teaching support, inclusive learning, and digital literacy |
| **Authors** | Jia Zhang; Zhuo Zhang |
| **Year** | 2024 |
| **Journal / Venue** | Journal of Computer Assisted Learning |
| **DOI** | 10.1111/jcal.12988 |
| **Source Database** | OpenAlex |
| **Citation Count** | 193 |
| **Keywords** | Mathematics education; Teacher education; Teaching method; Learning styles; Literacy; Psychology; Learning Management; Curriculum; Computer science; Pedagogy |
| **Review Theme (pre-assigned)** | Unclassified |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jcal.12988 |
| **Abstract** (1730 chars) | Abstract Background AI can positively influence teaching by offering support for classroom management, creating inclusive learning environments, enhancing digital skills, personalizing teaching methods, and strengthening teacher‐student relationships. Objectives This quantitative research study investigates the opportunities, difficulties, and consequences of incorporating AI into teacher education. Methods Data were collected through structured questionnaires from 202 college students and 68 staff members. The analysis was conducted using SPSS software. Results The study provides a novel contribution by its thorough investigation of the diverse effects of AI on teacher education. It offers beneficial perspectives on the possible benefits and challenges, illuminating the far‐reaching changes that AI could bring to the terrain of learning and instruction and teaching methods in the time yet to come. The research sought to assess the effect of AI adoption in teacher education across five main dimensions: (i) its influence on teaching support and classroom management, (ii) its role in creating inclusive and accessible learning environments, (iii) its contribution to improving teachers' digital literacy and computer skills, and enhancing access to digital teaching resources, (iv) its positive influence on identifying students' learning styles and facilitating the adoption of diverse teaching methods, and (v) its role in strengthening teacher‐student relationships through improved interactions. Conclusion The findings elucidate the promising opportunities that AI presents in the field of teacher education, along with the obstacles that require resolution for the effective fusion of AI educational settings. |

---

### Paper 25: LIT_s11042_019_08214_8

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s11042_019_08214_8` |
| **Title** | Immersive virtual reality to enforce teaching in engineering education |
| **Authors** | Osama Halabi |
| **Year** | 2019 |
| **Journal / Venue** | Multimedia Tools and Applications |
| **DOI** | 10.1007/s11042-019-08214-8 |
| **Source Database** | OpenAlex |
| **Citation Count** | 188 |
| **Keywords** | Computer science; Virtual reality; Usability; Context (archaeology); Virtual prototyping; Project-based learning; Human–computer interaction; Multimedia; Simulation; Mathematics education |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1007/s11042-019-08214-8.pdf |
| **Abstract** (1593 chars) | Abstract Prior studies on the use of digital prototyping and virtual reality (VR) in designing as well as evaluating new products have shown that VR reduces both development time and costs whilst augmenting student motivation and creativity. The current study demonstrates that VR and 3D prototyping in the context of project-based learning (PBL) promote effective communication, increase problem solving skills, and enhance learning outcomes. VR and digital prototyping have been extensively used in industries for the purpose of product design and usability evaluation. In the context of engineering education, many research studies have attempted to explore the effect of VR on teamwork, engagement, retention, and motivation. In this paper, VR is used in conjunction with PBL in self-directed approach to design and implement a product using 3D software whilst also using virtual reality immersive CAVE display to evaluate their design. The hypothesis is that the use of VR with a project-based-learning approach to facilitate the attainment of desirable goals in the engineering design project, improved achievement of course learning outcomes and promoted effective communication. According to the research findings, VR approach significantly affected the distribution of cumulative project grades. Students’ project grades improved, particularly the implementation component. In addition, the course outcomes related to project design were better achieved in VR approach. The communication and problem-solving skills were improved in the VR approach as compared to traditional approach. |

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
