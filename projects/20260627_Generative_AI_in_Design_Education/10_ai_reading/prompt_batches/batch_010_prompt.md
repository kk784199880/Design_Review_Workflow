# Batch 010: Literature Card Generation for Scoping Review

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

### Paper 46: LIT_bs15040523

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_bs15040523` |
| **Title** | Exploring the Dynamics of Artificial Intelligence Literacy on English as a Foreign Language Learners’ Willingness to Communicate: The Critical Mediating Roles of Artificial Intelligence Learning Self-Efficacy and Classroom Anxiety |
| **Authors** | Qinqing Zhang; Nie Hua; Jiqun Fan; Honggang Liu |
| **Year** | 2025 |
| **Journal / Venue** | Behavioral Sciences |
| **DOI** | 10.3390/bs15040523 |
| **Source Database** | OpenAlex |
| **Citation Count** | 83 |
| **Keywords** | Willingness to communicate; Psychology; Literacy; Foreign language; Construct (python library); Context (archaeology); Language acquisition; Anxiety; Self-efficacy; Mathematics education |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.mdpi.com/2076-328X/15/4/523/pdf?version=1744610680 |
| **Abstract** (1454 chars) | The increasing incorporation of artificial intelligence (AI) in English as a foreign language (EFL) instruction has garnered much attention on the importance of technological elements in language instruction. However, while AI in education (AIED) is still in its early development, research on how learners' AI literacy affects their language learning outcomes is insufficient. Furthermore, studies examining the impact of learners' emotional states within the context of AIED are remarkably few. This study examines the interplay between AI literacy and EFL learners' willingness to communicate (WTC), emphasizing the mediating roles of learners' AI learning self-efficacy and foreign language classroom anxiety. This study utilizes structural equation modeling, analyzing data from 517 university students in China to construct a prediction model for WTC in AI-enhanced EFL contexts. The findings indicate that AI literacy improves self-efficacy in AI learning and diminishes classroom anxiety, both of which are significant mediators in the relationship between AI literacy and willingness to communicate. The study highlights the imperative of integrating AI literacy into EFL instruction to enhance learners' expressive confidence and mitigate fear. The findings improve understanding of the interplay between AI literacy, psychological factors, and language learning outcomes, offering practical insights for the integration of AI in EFL education. |

---

### Paper 47: LIT_bjet_13556

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_bjet_13556` |
| **Title** | A Competency Framework for AI Literacy: Variations by Different Learner Groups and an Implied Learning Pathway |
| **Authors** | Hyunkyung Chee; Solmoe Ahn; Jihyun Lee |
| **Year** | 2024 |
| **Journal / Venue** | British Journal of Educational Technology |
| **DOI** | 10.1111/bjet.13556 |
| **Source Database** | OpenAlex |
| **Citation Count** | 80 |
| **Keywords** | Psychology; Literacy; Mathematics education; Pedagogy; Computer science |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/bjet.13556 |
| **Abstract** (2936 chars) | This study aims to develop a comprehensive competency framework for artificial intelligence (AI) literacy, delineating essential competencies and sub‐competencies. This framework and its potential variations, tailored to different learner groups (by educational level and discipline), can serve as a crucial reference for designing and implementing AI curricula. However, the research on AI literacy by target learners is still in its infancy, and the findings of several existing studies provide inconsistent guidelines for educational practices. Following the 2020 PRISMA guidelines, we searched the Web of Science, Scopus, and ScienceDirect databases to identify relevant studies published between January 2012 and October 2024. The quality of the included studies was evaluated using QualSyst. A total of 29 studies were identified, and their research findings were synthesized. Results show that at the K‐12 level, the required competencies include basic AI knowledge, device usage, and AI ethics. For higher education, the focus shifts to understanding data and algorithms, problem‐solving, and career‐related competencies. For general workforce, emphasis is placed on the interpretation and utilization of data and AI tools for specific careers, along with error detection and AI‐based decision‐making. This study connects the progression of specific learning objectives, which should be intensively addressed at each stage, to propose an AI literacy education pathway. We discuss the findings, potentials, and limitations of the derived competency framework for AI literacy, including its theoretical and practical implications and future research suggestions. Practitioner notes What is already known about this topic AI literacy is becoming increasingly important as AI technologies are integrated into various aspects of life and work. Research on AI literacy competencies across diverse learner groups and disciplines remains fragmented and inconsistent to guide educational practices. St... |

---

### Paper 48: LIT_s10639_024_13094_z

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s10639_024_13094_z` |
| **Title** | Development and validation of teacher artificial intelligence (AI) competence self-efficacy (TAICS) scale |
| **Authors** | Thomas K. F. Chiu; Zubair Ahmad; Murat Çoban |
| **Year** | 2024 |
| **Journal / Venue** | Education and Information Technologies |
| **DOI** | 10.1007/s10639-024-13094-z |
| **Source Database** | OpenAlex |
| **Citation Count** | 78 |
| **Keywords** | Competence (human resources); Psychology; Self-efficacy; Scale (ratio); Mathematics education; Educational technology; Artificial intelligence; Computer science; Social psychology; Physics |
| **Review Theme (pre-assigned)** | Human-AI Co-creation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Self-Determination Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1007/s10639-024-13094-z.pdf |
| **Abstract** (1394 chars) | Abstract Evaluating teacher AI competence levels and building effective, safe, and healthy learning environment are crucial steps in transitioning to AI-based education. Current established digital competence frameworks may indirectly address AI competence but often overlook the impact of AI on society, ethics, and assessment. Research on teacher AI competence is at its first stage, primarily focusing on theoretical and professional discussions, along with qualitative investigations. This study aims to propose and confirm the reliability and validity of a scale measuring teacher AI competence self-efficacy (TAICS) in K-12 education. The scale was developed using a Delphi method, and includes six dimensions: AI knowledge, AI pedagogy, AI assessments, AI ethics, human-centered education, and professional engagement. Each dimension contains four items. The scale was evaluated on a sample of 434 K-12 teachers through confirmatory factor analysis and model comparisons. The analyses showed that the scale is consistent across male and female teachers, as well as scientific and non-science teachers. The completed TAICS scale consists of 24 items and encompasses six dimensions of AI competence. It can be used to examine interventions and correlational research, as well as to inform the creation of new strategies and policies for AI in relation to teacher AI competence development. |

---

### Paper 49: LIT_s40561_023_00276_4

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s40561_023_00276_4` |
| **Title** | The influence of sociodemographic factors on students' attitudes toward AI-generated video content creation |
| **Authors** | Νικόλαος Πέλλας |
| **Year** | 2023 |
| **Journal / Venue** | Smart Learning Environments |
| **DOI** | 10.1186/s40561-023-00276-4 |
| **Source Database** | OpenAlex |
| **Citation Count** | 76 |
| **Keywords** | Digital video; Psychology; Digital content; Multimedia; Content (measure theory); Transformative learning; Computer science; Pedagogy; Frame (networking); Telecommunications |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://slejournal.springeropen.com/counter/pdf/10.1186/s40561-023-00276-4 |
| **Abstract** (2007 chars) | Abstract Artificial Intelligence (AI) and Machine Learning (ML) technologies offer the potential to support digital content creation and media production, providing opportunities for individuals from diverse sociodemographic backgrounds to engage in creative activities and enhance their multimedia video content. However, less attention has been paid to recent research exploring any possible relationships between AI-generated video creation and the sociodemographic variables of undergraduate students. This study aims to investigate the multifaceted relationship between AI-generated video content and sociodemographics by examining its implications for inclusivity, equity, and representation in the digital media landscape. An empirical study about the use of AI in video content creation was conducted with a diverse cohort of three hundred ninety-eighth undergraduate ( n = 398) students. Participants voluntarily took part and were tasked with conceiving and crafting their AI-generated video content. All instruments used were combined into a single web-based self-report questionnaire that was delivered to all participants via email. Key research findings demonstrate that students have a favorable disposition when it comes to incorporating AI-supported learning tasks. The factors fostering this favorable attitude among students include their age, the number of devices they use, the time they dedicate to utilizing technological resources, and their level of experience. Nevertheless, it is the student’s participation in AI training courses that exerts a direct impact on students’ ML attitudes, along with their level of contentment with the reliability of these technologies. This study contributes to a more comprehensive understanding of the transformative power of AI in video content creation and underscores the importance of considering instructional contexts and policies to ensure a fair and equitable digital media platform for students from diverse sociodemographic backg... |

---

### Paper 50: LIT_s40561_023_00279_1

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s40561_023_00279_1` |
| **Title** | Designs and practices using generative AI for sustainable student discourse and knowledge creation |
| **Authors** | Alwyn Vwen Yen Lee; Seng Chee Tan; Chew Lee Teo |
| **Year** | 2023 |
| **Journal / Venue** | Smart Learning Environments |
| **DOI** | 10.1186/s40561-023-00279-1 |
| **Source Database** | OpenAlex |
| **Citation Count** | 75 |
| **Keywords** | Generative grammar; Computer science; Knowledge management; Engineering ethics; Artificial intelligence; Engineering |
| **Review Theme (pre-assigned)** | Design Evaluation and Assessment |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://slejournal.springeropen.com/counter/pdf/10.1186/s40561-023-00279-1 |
| **Abstract** (1536 chars) | Abstract Utilizing generative artificial intelligence, especially the more popularly used Generative Pre-trained Transformer (GPT) architecture, has made it possible to employ AI in ways that were previously not possible with conventional assessment and evaluation technologies for learning. As educational use cases and academic studies become increasingly prevalent, it is critical for education stakeholders to discuss design considerations and ideals that are key in supporting and augmenting learning via quality classroom discourse that sets the climate for student learning and thinking, and teachers’ transmission of expectations. In this paper, we seek to address how emergent technological advancements such as GPT, can be considered and utilized in designs that are consistent with the ideals of sustainable student discourse and knowledge creation. We showcase contemporary exemplars of possible designs and practices that are based on the pedagogy of knowledge building, with recent illustrations of how GPT may be utilized to sustain students’ knowledge building discourse. We also examine the potential effects and repercussions of technological utilization and misuse, along with insights into GPT’s role in supporting and enhancing knowledge building practices. We anticipate that the findings, through our exploration of designs and practices for knowledge creation, will be able to resonate with a broader audience and instigate meaningful change on issues of teaching and learning within smart learning environments. |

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
