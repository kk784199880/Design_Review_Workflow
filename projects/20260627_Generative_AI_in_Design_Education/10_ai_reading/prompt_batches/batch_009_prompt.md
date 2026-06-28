# Batch 009: Literature Card Generation for Scoping Review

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

### Paper 41: LIT_j_chb_2024_108407

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_j_chb_2024_108407` |
| **Title** | A systematic review of digital transformation technologies in museum exhibition |
| **Authors** | Jingjing Li; Xiaoyang Zheng; Ikumu Watanabe; Yoichi Ochiai |
| **Year** | 2024 |
| **Journal / Venue** | Computers in Human Behavior |
| **DOI** | 10.1016/j.chb.2024.108407 |
| **Source Database** | OpenAlex |
| **Citation Count** | 91 |
| **Keywords** | Exhibition; Visitor pattern; Conceptualization; Digital transformation; Cultural heritage; Thematic analysis; Museology; Sociology; Visual arts; Engineering ethics |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://doi.org/10.1016/j.chb.2024.108407 |
| **Abstract** (1390 chars) | Museum exhibitions, both temporary and permanent, form an essential link between a society and its cultural, historical, and artistic heritage sites. Curating artifacts and thematic displays in museum exhibitions can promote dialogue, foster cultural appreciation, and contribute to heritage preservation. The traditional way of holding museum exhibitions, heavily reliant on the expertise of designers and curatorial staff, makes them a labor-intensive process, from conceptualization to visitor engagement analysis. This review systematically compiles and examines how the application of digital transformation technologies (DTTs) has revolutionized museum exhibitions and augmented their future potential. DTTs such as artificial intelligence, immersive technologies, additive manufacturing, the Internet of Things, and cloud computing can help create engaging designs, improve accessibility and inclusivity, enhance educational potential, and allow for sophisticated visitor experience data collection and analyses, improving exhibit management. However, despite multiple specialized studies on DTTs and their roles in museum exhibitions, the connections between technology and application scenarios remain underexplored. By addressing this gap, this study is expected to inform and inspire practitioners in the museum and heritage sectors and present new research avenues for scholars. |

---

### Paper 42: LIT_10494820_2024_2400090

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_10494820_2024_2400090` |
| **Title** | Systematics review on artificial intelligence chatbots and ChatGPT for language learning and research from self-determination theory (SDT): what are the roles of teachers? |
| **Authors** | Yan Li; Xinyan Zhou; Thomas K. F. Chiu |
| **Year** | 2024 |
| **Journal / Venue** | Interactive Learning Environments |
| **DOI** | 10.1080/10494820.2024.2400090 |
| **Source Database** | OpenAlex |
| **Citation Count** | 87 |
| **Keywords** | Mathematics education; Language acquisition; Computer science; Educational technology; Psychology; Cognitive science |
| **Review Theme (pre-assigned)** | Unclassified |
| **Research Method (pre-assigned)** | Experimental / Quasi-experimental |
| **Theory / Framework (pre-assigned)** | Self-Determination Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.tandfonline.com/doi/pdf/10.1080/10494820.2024.2400090?needAccess=true |
| **Abstract** (1487 chars) | Recent advances in artificial intelligence (AI) give chatbots, e.g. ChatGPT, more human-like interaction and conversational capability. AI chatbots are becoming more popular for supporting language learning. Most current review research disregards the significance of teachers’ roles in chatbot-assisted language learning. Self-determination theory (SDT) explains the roles by suggesting how teachers satisfy student needs and how chatbots thwart those needs. Therefore, this systemic review aims to: (i) suggest the roles that teachers play in student English learning with AI chatbot; (ii) discuss how those roles satisfy SDT needs of the students; and (iii) discuss the challenges in this learning. This review selected 23 articles published throughout the last ten years (2014–2023). The findings offer (i) four empirical and theoretical contributions: technological pedagogical content knowledge (TPACK) for chatbots, needs satisfaction from teachers, needs thwarting from chatbots, and SDT-based research designs for chatbots; (ii) two practical suggestions: understanding technological knowledge of chatbots and SDT needs support for chatbots; and (iii) six research directions: experimental studies, student language proficiency, more teacher roles, revisiting TPACK, future development of chatbots, and large language model teacher-like chatbots. Overall, the findings enhance our knowledge of TPACK and teacher digital and AI competences for chatbot-assisted language learning. |

---

### Paper 43: LIT_tts_2023_3257627

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_tts_2023_3257627` |
| **Title** | Designing AI Using a Human-Centered Approach: Explainability and Accuracy Toward Trustworthiness |
| **Authors** | Jordan Richard Schoenherr; Roba Abbas; Katina Michael; Pablo Rivas; Theresa Dirndorfer Anderson |
| **Year** | 2023 |
| **Journal / Venue** | IEEE Transactions on Technology and Society |
| **DOI** | 10.1109/tts.2023.3257627 |
| **Source Database** | OpenAlex |
| **Citation Count** | 87 |
| **Keywords** | Cognitive reframing; Stakeholder; Computer science; Discipline; Value (mathematics); Trustworthiness; Engineering ethics; Multidisciplinary approach; Data science; Knowledge management |
| **Review Theme (pre-assigned)** | Human-AI Co-creation |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://ieeexplore.ieee.org/ielx7/8566059/10086685/10086944.pdf |
| **Abstract** (1388 chars) | One of the major criticisms of Artificial Intelligence is its lack of explainability. A claim is made by many critics that without knowing how an AI may derive a result or come to a given conclusion, it is impossible to trust in its outcomes. This problem is especially concerning when AI-based systems and applications fail to perform their tasks successfully. In this Special Issue Editorial, we focus on two main areas, explainable AI (XAI) and accuracy, and how both dimensions are critical to building trustworthy systems. We review prominent XAI design themes, leading to a reframing of the design and development effort that highlights the significance of the human, thereby demonstrating the importance of human-centered AI (HCAI). The HCAI approach advocates for a range of deliberate design-related decisions, such as those pertaining to multi-stakeholder engagement and the dissolving of disciplinary boundaries. This enables the consideration and integration of deep interdisciplinary knowledge, as evidenced in our example of social cognitive approaches to AI design. This Editorial then presents a discussion on ways forward, underscoring the value of a balanced approach to assessing the opportunities, risks and responsibilities associated with AI design. We conclude by presenting papers in the Special Issue and their contribution, pointing to future research endeavors. |

---

### Paper 44: LIT_dsj_2019_9

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_dsj_2019_9` |
| **Title** | Design thinking, fast and slow: A framework for Kahneman’s dual-system theory in design |
| **Authors** | Udo Kannengiesser; John S. Gero |
| **Year** | 2019 |
| **Journal / Venue** | Design Science |
| **DOI** | 10.1017/dsj.2019.9 |
| **Source Database** | OpenAlex |
| **Citation Count** | 86 |
| **Keywords** | Brainstorming; Computer science; Design thinking; Cognition; Function (biology); Cognitive science; Artificial intelligence; Human–computer interaction; Psychology; Biology |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Design Thinking / Design Cognition |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.cambridge.org/core/services/aop-cambridge-core/content/view/A200DC637BBDC982D288FC4F8A112DE7/S205347011900009Xa.pdf/div-class-title-design-thinking-fast-and-slow-a-framework-for-kahneman-s-dual-system-theory-in-design-div.pdf |
| **Abstract** (496 chars) | In his book Thinking, Fast and Slow , Daniel Kahneman presented a model of human cognition based on two modes or ‘systems’ of thinking: system 1 thinking that is fast and intuitive and system 2 thinking that is slow and tedious. This paper proposes a framework for applying Kahneman’s model to designing based on the function–behaviour–structure ontology. It casts four instances of designing in this framework: design fixation, case-based design, pattern-language-based design and brainstorming. |

---

### Paper 45: LIT_s10639_024_13151_7

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s10639_024_13151_7` |
| **Title** | Students’ perceptions of ‘AI-giarism’: investigating changes in understandings of academic misconduct |
| **Authors** | Cecilia Ka Yuk Chan |
| **Year** | 2024 |
| **Journal / Venue** | Education and Information Technologies |
| **DOI** | 10.1007/s10639-024-13151-7 |
| **Source Database** | OpenAlex |
| **Citation Count** | 85 |
| **Keywords** | Misconduct; Perception; Educational technology; Psychology; Academic achievement; Pedagogy; Academic integrity; Mathematics education; Sociology; Social psychology |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Survey / Questionnaire |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1007/s10639-024-13151-7.pdf |
| **Abstract** (1281 chars) | Abstract This novel study explores AI-giarism , an emergent form of academic dishonesty involving AI and plagiarism, within the higher education context. The objective of this study is to investigate students’ perception of adopting generative AI for research and study purposes, and their understanding of traditional plagiarism and their perception of AI-plagiarism. A survey, undertaken by 393 undergraduate and postgraduate students from a variety of disciplines, investigated their perceptions of diverse AI-giarism scenarios. The findings portray a complex landscape of understanding with clear disapproval for direct AI content generation and ambivalent attitudes towards subtler uses of AI. The study introduces a novel instrument to explore conceptualisation of AI-giarism, offering a significant tool for educators and policy-makers. This scale facilitates understanding and discussions around AI-related academic misconduct, contributing to pedagogical design and assessment in an era of AI integration. Moreover, it challenges traditional definitions of academic misconduct, emphasising the need to adapt in response to evolving AI technology. The study provides pivotal insights for academics and policy-makers concerning the integration of AI technology in education. |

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
