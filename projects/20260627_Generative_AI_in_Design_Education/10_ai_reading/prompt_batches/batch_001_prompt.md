# Batch 001: Literature Card Generation for Scoping Review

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

### Paper 1: LIT_ejed_12599

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_ejed_12599` |
| **Title** | A systematic review of <scp>ChatGPT</scp> use in K‐12 education |
| **Authors** | Peng Zhang; Gemma Tur |
| **Year** | 2023 |
| **Journal / Venue** | European Journal of Education |
| **DOI** | 10.1111/ejed.12599 |
| **Source Database** | OpenAlex |
| **Citation Count** | 217 |
| **Keywords** | SWOT analysis; Curriculum; Strengths and weaknesses; Systematic review; Engineering ethics; Quality (philosophy); Pedagogy; Psychology; Management science; Knowledge management |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/ejed.12599 |
| **Abstract** (1204 chars) | Abstract This systematic review, adhering to the PRISMA framework, investigated the utilisation of ChatGPT, a language model developed by OpenAI, throughout Kindergarten to 12th grade (K‐12) educational settings. The review synthesises findings from 13 selected papers, encompassing the strengths, weaknesses, opportunities, and threats (SWOT) analysis of ChatGPT's implementation in K‐12 education, implications for various stakeholders, and practical recommendations. It is highlighted that ChatGPT could empower educators through curriculum, lesson planning, materials generation, differentiation, and optimising student learning experience through personalised learning. However, concerns regarding academic integrity and output quality must be addressed. The paper provides pedagogical recommendations and ethical considerations to utilise ChatGPT better. It contributes to the ongoing discourse about AI, particularly ChatGPT's role in K‐12 education, further inspiring future research and educational practices and facilitating the effective integration of ChatGPT into K‐12 educational settings where collaboration arises as a key role, in particular under the approach of co‐design for learning. |

---

### Paper 2: LIT_feduc_2024_1328769

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_feduc_2024_1328769` |
| **Title** | The use of ChatGPT in teaching and learning: a systematic review through SWOT analysis approach |
| **Authors** | Dương Thị Thủy; C Da; Nguyễn Văn Hạnh |
| **Year** | 2024 |
| **Journal / Venue** | Frontiers in Education |
| **DOI** | 10.3389/feduc.2024.1328769 |
| **Source Database** | OpenAlex |
| **Citation Count** | 172 |
| **Keywords** | SWOT analysis; Computer science; Context analysis; Management science; Data science; Artificial intelligence; Engineering; Business; Linguistics; Philosophy |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.frontiersin.org/articles/10.3389/feduc.2024.1328769/pdf?isPublishedV2=False |
| **Abstract** (1584 chars) | Introduction The integration of ChatGPT, an advanced AI-powered chatbot, into educational settings, has caused mixed reactions among educators. Therefore, we conducted a systematic review to explore the strengths and weaknesses of using ChatGPT and discuss the opportunities and threats of using ChatGPT in teaching and learning. Methods Following the PRISMA flowchart guidelines, 51 articles were selected among 819 studies collected from Scopus, ERIC and Google Scholar databases in the period from 2022-2023. Results The synthesis of data extracted from the 51 included articles revealed 32 topics including 13 strengths, 10 weaknesses, 5 opportunities and 4 threats of using ChatGPT in teaching and learning. We used Biggs’s Presage-Process-Product (3P) model of teaching and learning to categorize topics into three components of the 3P model. Discussion In the Presage stage, we analyzed how ChatGPT interacts with student characteristics and teaching contexts to ensure that the technology adapts effectively to diverse needs and backgrounds. In the Process stage, we analyzed how ChatGPT impacted teaching and learning activities to determine its ability to provide personalized, adaptive, and effective instructional support. Finally, in the Product stage, we evaluated how ChatGPT contributed to student learning outcomes. By carefully considering its application in each stage of teaching and learning, educators can make informed decisions, leveraging the strengths and addressing the weaknesses of ChatGPT to optimize its integration into teaching and learning processes. |

---

### Paper 3: LIT_s41239_025_00503_7

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s41239_025_00503_7` |
| **Title** | Prompt engineering in higher education: a systematic review to help inform curricula |
| **Authors** | Daniel Lee; Edward Palmer |
| **Year** | 2025 |
| **Journal / Venue** | International Journal of Educational Technology in Higher Education |
| **DOI** | 10.1186/s41239-025-00503-7 |
| **Source Database** | OpenAlex |
| **Citation Count** | 147 |
| **Keywords** | Curriculum; Higher education; Engineering ethics; Engineering education; Medical education; Engineering management; Sociology; Pedagogy; Engineering; Political science |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1186/s41239-025-00503-7.pdf |
| **Abstract** (1362 chars) | Abstract This paper presents a systematic review of the role of prompt engineering during interactions with Generative Artificial Intelligence (GenAI) in Higher Education (HE) to discover potential methods of improving educational outcomes. Drawing on a comprehensive search of academic databases and relevant literature, key trends, including multiple framework designs, are presented and explored to review the role, relevance, and applicability of prompt engineering to purposefully improve GenAI-generated responses in higher education contexts. Multiple experiments using a variety of prompt engineering frameworks are compared, contrasted and discussed. Analysis reveals that well-designed prompts have the potential to transform interactions with GenAI in higher education teaching and learning. Further findings show it is important to develop and teach pragmatic skills in AI interaction, including meaningful prompt engineering, which is best managed through a well-designed framework for creating and evaluating GenAI applications that are aligned with pre-determined contextual educational goals. The paper outlines some of the key concepts and frameworks that educators should be aware of when incorporating GenAI and prompt engineering into their teaching practices, and when teaching students the necessary skills for successful GenAI interaction. |

---

### Paper 4: LIT_brb3_540

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_brb3_540` |
| **Title** | Functional neuroimaging of visual creativity: a systematic review and meta‐analysis |
| **Authors** | Laura M. Pidgeon; Madeleine Grealy; Alex Duffy; Laura Hay; Chris McTeague; Tijana Vuletic; Damien Coyle; Sam J. Gilbert |
| **Year** | 2016 |
| **Journal / Venue** | Brain and Behavior |
| **DOI** | 10.1002/brb3.540 |
| **Source Database** | OpenAlex |
| **Citation Count** | 133 |
| **Keywords** | Creativity; Psychology; Functional magnetic resonance imaging; Neuroimaging; Cognitive psychology; Functional neuroimaging; Electroencephalography; Brain activity and meditation; Cognition; Neural correlates of consciousness |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Cognitive Load Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/brb3.540 |
| **Abstract** (1201 chars) | INTRODUCTION: The generation of creative visual imagery contributes to technological and scientific innovation and production of visual art. The underlying cognitive and neural processes are, however, poorly understood. METHODS: This review synthesizes functional neuroimaging studies of visual creativity. Seven functional magnetic resonance imaging (fMRI) and 19 electroencephalography (EEG) studies were included, comprising 27 experiments and around 800 participants. RESULTS: Activation likelihood estimation meta-analysis of the fMRI studies comparing visual creativity to non-rest control tasks yielded significant clusters in thalamus, left fusiform gyrus, and right middle and inferior frontal gyri. The EEG studies revealed a tendency for decreased alpha power during visual creativity compared to baseline, but comparisons of visual creativity to non-rest control tasks revealed inconsistent findings. CONCLUSIONS: The findings are consistent with suggested contributions to visual creativity of prefrontally mediated inhibition, evaluation, and working memory, as well as visual imagery processes. Findings are discussed in relation to prominent theories of the neural basis of creativity. |

---

### Paper 5: LIT_systems11120566

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_systems11120566` |
| **Title** | The Exploration of Integrating the Midjourney Artificial Intelligence Generated Content Tool into Design Systems to Direct Designers towards Future-Oriented Innovation |
| **Authors** | Hu Yin; Zipeng Zhang; Yuanyuan Liu |
| **Year** | 2023 |
| **Journal / Venue** | Systems |
| **DOI** | 10.3390/systems11120566 |
| **Source Database** | OpenAlex |
| **Citation Count** | 105 |
| **Keywords** | Pace; Creativity; Design thinking; Product design; Computer science; Knowledge management; New product development; Product (mathematics); Design technology; Set (abstract data type) |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Design-Based Research |
| **Theory / Framework (pre-assigned)** | Design Thinking / Design Cognition |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.mdpi.com/2079-8954/11/12/566/pdf?version=1701672021 |
| **Abstract** (1526 chars) | In an age where computing capabilities are expanding at a breathtaking pace, the advent of Artificial Intelligence-Generated Content (AIGC) technology presents unprecedented opportunities and challenges to the future of design. It is crucial for designers to investigate how to utilize this powerful tool to facilitate innovation effectively. As AIGC technology evolves, it will inevitably shift the expectations of designers, compelling them to delve deeper into the essence of design creativity, transcending traditional sketching or modeling skills. This study provides valuable insights for designers on leveraging AIGC for forward-thinking design innovation. We focus on the representative AIGC tool, “Midjourney”, to explore its integration into design systems for collaborative innovation among content creators. We introduce an AIGC-based Midjourney path for product design and present a supporting tool card set: AMP-Cards. To confirm their utility, we undertook extensive validation through advanced prototype design research, task-specific project practices, and interdisciplinary collaborative seminars. Our findings indicate that AIGC can considerably enhance designers’ efficiency during product development, especially in the “explorative product shape” phase. The technology excels in identifying design styles and quickly producing varied design solutions. Moreover, AIGC’s capacity to swiftly translate creators’ concepts into visual forms greatly aids in multidisciplinary team communication and innovation. |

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
