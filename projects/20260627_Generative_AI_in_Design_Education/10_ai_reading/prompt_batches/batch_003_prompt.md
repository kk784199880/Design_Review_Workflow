# Batch 003: Literature Card Generation for Scoping Review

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

### Paper 11: LIT_educsci14020192

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_educsci14020192` |
| **Title** | Creative Thinking in Art and Design Education: A Systematic Review |
| **Authors** | Mariela Verónica Samaniego López; Nancy Usca; José Rafael Salguero Rosero; William Quevedo |
| **Year** | 2024 |
| **Journal / Venue** | Education Sciences |
| **DOI** | 10.3390/educsci14020192 |
| **Source Database** | OpenAlex |
| **Citation Count** | 69 |
| **Keywords** | Systematic review; Mathematics education; Instructional design; Creative thinking; Visual arts education; Pedagogy; Engineering ethics; Psychology; Management science; Sociology |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Experiential Learning Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.mdpi.com/2227-7102/14/2/192/pdf?version=1707998834 |
| **Abstract** (1430 chars) | This study aims to identify and analyze relevant characteristics associated with creative thinking, particularly in arts and design education. A systematic literature review was conducted following the PRISMA protocol, utilizing the Scopus database, where 292 studies were retrieved through search strings. From these, 187 studies were selected for the final analysis. The results highlight an emphasis on experiential learning, STEAM (Science, Technology, Engineering, Arts, and Mathematics), and interdisciplinary approaches as prevalent educational methodologies for fostering creative thinking. The identified techniques include interdisciplinary projects, artistic practices, nature-based activities, and the use of digital tools. The core skills identified include originality, fluency, flexibility, and elaboration. Furthermore, it was observed that most of the studies were conducted in higher education institutions. The study underscores the urgency of promoting research in specific regions, such as Latin America, to contribute to advancing and enriching the educational landscape in these areas. Additionally, it emphasizes the importance of fostering creativity from an early age. The significance of this study lies in its contribution to more effective pedagogical practices for the development of creative thinking that positively impacts education and prepares individuals for the challenges of the 21st century. |

---

### Paper 12: LIT_s10798_025_09975_0

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s10798_025_09975_0` |
| **Title** | AI-assisted architectural design studio (AI-a-ADS): How artificial intelligence join the architectural design studio? |
| **Authors** | Güliz Özorhon; Dilara Nitelik Gelirli; Gülbin Lekesiz; Can Müezzinoğlu |
| **Year** | 2025 |
| **Journal / Venue** | International Journal of Technology and Design Education |
| **DOI** | 10.1007/s10798-025-09975-0 |
| **Source Database** | Crossref |
| **Citation Count** | 16 |
| **Keywords** | nan |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1007/s10798-025-09975-0.pdf |
| **Abstract** (1582 chars) | Abstract Incorporating AI into design is a current and promising research topic. This article investigates and discusses the integration of AI tools into architectural design studios. A 4-stage research methodology (DCIE) is adopted in the article. Accordingly, in the first stage (discovery), the relationship between architectural design education and technology is examined. The second stage (creating) involves planning the architectural design studio (AI-a-ADS) and the workshop with an original setup by instrumentalising AI. In this workshop, AI (Midjourney) is used to relate different materials (text, perspective, and model) in the design process in a heterogeneous dialogue. The third phase (implementation) is the implementation of the workshop. In the final phase (evaluation), the workshop was evaluated by its participants within the framework of AI-a-ADS. The research findings indicate that AI integration supports students in developing their projects and forming the basis for some spatial solutions. Additionally, key issues emerged regarding AI applications in architectural design studios. It is crucial to produce materials that provide design context clues, define AI requirements in advance, and convey technical knowledge in such cases. At the same time, the research has demonstrated the significance of generating uncertain outputs for artificial intelligence to become co-designers. Thus, strategies can be prepared to trigger innovative ideas, and discussing vague outputs in a polyphonic studio environment can trigger the emergence of new potentials. |

---

### Paper 13: LIT_bonviewijce42023051

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_bonviewijce42023051` |
| **Title** | Aligning Design Studio Pedagogy to Industry Practice: Future Proofing Higher Design Education |
| **Authors** | Katja Fleischmann |
| **Year** | 2024 |
| **Journal / Venue** | International Journal of Changes in Education |
| **DOI** | 10.47852/bonviewijce42023051 |
| **Source Database** | Crossref |
| **Citation Count** | 2 |
| **Keywords** | nan |
| **Review Theme (pre-assigned)** | Design Education and Pedagogy |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://ojs.bonviewpress.com/index.php/IJCE/article/download/3051/976 |
| **Abstract** (1860 chars) | Amid the COVID-19 pandemic, design education experienced a significant shift as traditional studio teaching went online. This transition coincided with industry demands for adaptable, technology-proficient graduates prepared to work and collaborate as part of a decentralized workforce. This study examines how design educators in seven countries adapted their post-pandemic studio pedagogy to align with these industry needs. An online survey was used to efficiently reach the wide, geographically dispersed participant pool of educators. Findings indicate a rising acceptance of online technologies in studio teaching. The majority of design educators are now incorporating online elements into their design teaching. Pre-recorded lectures, online feedback and critique sessions, self-paced learning activities, and the use of cloud-based collaboration tools are among the most frequently employed methods. Nearly a third of surveyed educators are even considering teaching fully online design courses. This shift reflects a forward-thinking approach aimed at better aligning design education and industry. However, the study also highlights the importance of remaining open to disruptive technologies like generative artificial intelligence which is currently reshaping the design industry and work practices. Received: 8 April 2024 | Revised: 9 May 2024 | Accepted: 11 June 2024 Conflicts of Interest The author declares that she has no conflicts of interest to this work. Data Abailability Statement The data that support this work are available upon reasonable request to the corresponding author. Author Contribution Statement Katja Fleischmann: Conceptualization, Methodology, Validation, Formal analysis, Investigation, Resources, Data curation, Writing - original draft, Writing - review & editing, Visualization, Supervision, Project administration. |

---

### Paper 14: LIT_jade_12552

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_jade_12552` |
| **Title** | Biophilic Design: An Experiment in Teaching Furniture Design Studio |
| **Authors** | Wael Rashdan; Ayman Fathy Ashour |
| **Year** | 2025 |
| **Journal / Venue** | International Journal of Art &amp; Design Education |
| **DOI** | 10.1111/jade.12552 |
| **Source Database** | Crossref |
| **Citation Count** | 2 |
| **Keywords** | nan |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://onlinelibrary.wiley.com/doi/pdf/10.1111/jade.12552 |
| **Abstract** (1186 chars) | AbstractIn response to increasing societal concerns for environmental issues, there is a growing demand for products that are both functional and eco‐friendly. This study investigates how integrating nature‐inspired furniture design into educational curricula prepares students for the evolving demands of the design industry. Conducted within an undergraduate furniture design studio, students were tasked with creating nature‐inspired furniture, emphasising sustainability. The article examines how this approach enhances student creativity, fosters an appreciation for biophilia and encourages sustainable design practices, highlighting the pedagogical benefits of nature‐inspired design. Research methodologies, including observations, focus groups and surveys, were designed to describe and categorise student learning experiences and the advantages of a nature‐inspired design pedagogy. Findings indicate that using nature as design inspiration positively influences student creativity, encourages innovative concept exploration and fosters environmental empathy, thereby integrating biophilic and sustainable design principles into their work and enhancing their creative skills. |

---

### Paper 15: LIT_journal_pone_0347428

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_journal_pone_0347428` |
| **Title** | Teacher support for generative AI use and design learning outcomes in fashion design education: A structural equation modeling study |
| **Authors** | Zhiyi Zhang |
| **Year** | 2026 |
| **Journal / Venue** | PLOS One |
| **DOI** | 10.1371/journal.pone.0347428 |
| **Source Database** | Crossref |
| **Citation Count** | 0 |
| **Keywords** | nan |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Technology Acceptance Model (TAM) |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://dx.plos.org/10.1371/journal.pone.0347428 |
| **Abstract** (2142 chars) | The rapid integration of generative artificial intelligence (AI) in creative education necessitates empirical investigation of support mechanisms facilitating effective technology adoption and learning outcomes. This study examines the structural relationships among teacher support dimensions, generative AI usage behavior, creative design capability, and design learning outcomes in fashion design education contexts. Drawing on Technology Acceptance Model and Social Cognitive Theory, we developed and tested a chain mediation model using structural equation modeling with data from 500 fashion design students across 18 Chinese universities. Results revealed differential associations among teacher support dimensions and AI usage behavior, with technical support and pedagogical support demonstrating significant predictive relationships, while emotional support showed no significant direct association. AI usage behavior was significantly associated with creative design capability, which in turn predicted design learning outcomes. Mediation analysis revealed significant indirect pathways, with 62.3% of the total association between technical support and learning outcomes mediated through behavioral and cognitive variables. The findings challenge monolithic conceptualizations of educational support, demonstrating patterns wherein instrumental competencies exhibit stronger associations with AI tool adoption than affective dimensions. The validated chain mediation structure elucidates relationship pathways through which environmental support covaries with learning outcomes via behavioral activation and cognitive development. These findings inform evidence-based strategies for AI integration in creative education, emphasizing technical infrastructure development, sustained engagement frameworks, and process-oriented assessment approaches. The study contributes to technology-enhanced learning theory by establishing boundary conditions for support effectiveness in emerging techn... |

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
