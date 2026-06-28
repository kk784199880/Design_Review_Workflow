# Batch 008: Literature Card Generation for Scoping Review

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

### Paper 36: LIT_14780771241254637

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_14780771241254637` |
| **Title** | Can artificial intelligence support creativity in early design processes? |
| **Authors** | Tilanka Chandrasekera; Zahrasadat Hosseini; Ubhaya Perera |
| **Year** | 2024 |
| **Journal / Venue** | International Journal of Architectural Computing |
| **DOI** | 10.1177/14780771241254637 |
| **Source Database** | OpenAlex |
| **Citation Count** | 98 |
| **Keywords** | Creativity; Computer science; Architectural engineering; Artificial intelligence; Engineering; Systems engineering; Cognitive science; Psychology; Social psychology |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Experimental / Quasi-experimental |
| **Theory / Framework (pre-assigned)** | Design Thinking / Design Cognition |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://journals.sagepub.com/doi/pdf/10.1177/14780771241254637?download=true |
| **Abstract** (2088 chars) | This study focuses on Generative Artificial Intelligence (AI) and its transformative impact on design ideation. Generative AI, recognized for its ability to produce a wide array of design alternatives, has become an important tool in design, reshaping traditional methodologies. It facilitates the generation of novel and diverse design forms, acting as a co-creator in the design process. This technology, through machine learning and pattern recognition, analyzes extensive design datasets, enabling the production of innovative solutions. The utilization of generative AI extends beyond replicating AI-provided solutions; it aids in developing and influencing novel concepts, thus fostering original design solutions. This aligns with the concept of ‘reflective practice’ in design, where designers iteratively refine concepts through a dialogue between thought and action. The study employed a quasi-experimental design with 40 design students, randomly assigned to two groups of 20 each. Conducted in two phases, each phase involved a distinct urban furniture design task. In Phase 1, Group A was provided with a text-to-image generating AI tool, while Group B was not. In Phase 2, both groups undertook a similar task without AI assistance. This design exercise allowed for examining the influence of AI on creativity and cognitive load. Design outcomes from both tasks were anonymized and evaluated by experienced professionals using the Creative Product Semantic Scale (CPSS), which measures Novelty, Resolution, and Elaboration and Synthesis. Additionally, the NASA Task Load Index (NASA TLX) questionnaire assessed cognitive load aspects such as mental demand and effort. Findings suggest that generative AI significantly influences the creative design process, enhancing the quality of design outcomes and reducing cognitive load. The AI group demonstrated better performance in both tasks, indicating the impact of AI tools on design skills. This study underscores the potential of AI too... |

---

### Paper 37: LIT_bjet_12535

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_bjet_12535` |
| **Title** | Collaborative learning in architectural education: Benefits of combining conventional studio, virtual design studio and live projects |
| **Authors** | Carolina Rodriguez; Roland Hudson; Chantelle Niblock |
| **Year** | 2016 |
| **Journal / Venue** | British Journal of Educational Technology |
| **DOI** | 10.1111/bjet.12535 |
| **Source Database** | OpenAlex |
| **Citation Count** | 96 |
| **Keywords** | Studio; Design studio; Context (archaeology); Computer science; Abstraction; Experiential learning; Multimedia; Pedagogy; Sociology; Telecommunications |
| **Review Theme (pre-assigned)** | Design Education and Pedagogy |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Experiential Learning Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://pureadmin.qub.ac.uk/ws/files/164352510/BLIND_REVIEW_Collaborative_Distance_learning_in_Architecture_final_submission_.pdf |
| **Abstract** (1397 chars) | Abstract Combinations of Conventional Studio and Virtual Design Studio (VDS) have created valuable learning environments that take advantage of different instruments of communication and interaction. However, past experiences have reported limitations in regards to student engagement and motivation, especially when the studio projects encourage abstraction or are detached from context or reality. This study proposes a hybrid approach that overcomes these limitations by blending conventional studio, VDS and live projects. This blend aims to foster opportunities from within a real design situation, while promoting different levels of motivation and engagement. Two case studies comprising academic projects between the University of Los Andes, Colombia and the University of Nottingham, UK were used to validate the approach. In these, students interacted with peers, teachers, people from industry and the community to build 1:1 scale projects, with budgets and timeframe constraints. The study proved that students could successfully work collaboratively and build confidence in their own abilities when placed in a real setting, which enabled interactions face‐to‐face and at a distance to solve a challenge and achieve a common goal. The article reports on lessons learnt from these collaborative learning experiences, which reflect on contemporary cross‐cultural design practiced today. |

---

### Paper 38: LIT_21650349_2023_2167124

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_21650349_2023_2167124` |
| **Title** | The effect of AI-based inspiration on human design ideation |
| **Authors** | Jingoog Kim; Mary Lou Maher |
| **Year** | 2023 |
| **Journal / Venue** | International Journal of Design Creativity and Innovation |
| **DOI** | 10.1080/21650349.2023.2167124 |
| **Source Database** | OpenAlex |
| **Citation Count** | 95 |
| **Keywords** | Ideation; Conceptual design; Creativity; Similarity (geometry); Novelty; Conceptual model; Process (computing); Task (project management); Computer science; Engineering design process |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Creativity Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://www.tandfonline.com/doi/pdf/10.1080/21650349.2023.2167124?needAccess=true&role=button |
| **Abstract** (1365 chars) | Computational co-creative systems in design allow users to collaborate with an AI partner on open-ended creative tasks in the design process. Co-creative systems can enhance design creativity by inspiring the exploration of novel design solutions in the initial idea generation. However, there are a lack of studies about the effect of co-creative systems on the cognitive process during ideation. This study examines the effect of an AI-based co-creative design tool that provides inspirations based on conceptual similarity on design ideation. It was hypothesized that conceptually similar inspirations have a significant influence on design ideation than random inspirations. The Collaborative Ideation Partner (CIP), a co-creative design system that provides inspirational images based on conceptual similarity, was developed to examine the effect of an AI Model for conceptual similarity on ideation during a design task. We conducted an experiment with a control condition in which the images are selected randomly from a curated database for inspiration and a treatment condition in which conceptual similarity is the basis for selecting the next inspiring image. Our findings show that the AI model of conceptual similarity used in the treatment condition has a significant effect on the novelty, variety, and quantity of ideas during human design ideation. |

---

### Paper 39: LIT_m_v4i1_2164

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_m_v4i1_2164` |
| **Title** | Generative AI tools in art education: Exploring prompt engineering and iterative processes for enhanced creativity |
| **Authors** | Peter Cotroneo; James Hutson |
| **Year** | 2023 |
| **Journal / Venue** | Metaverse |
| **DOI** | 10.54517/m.v4i1.2164 |
| **Source Database** | OpenAlex |
| **Citation Count** | 93 |
| **Keywords** | Generative grammar; Process (computing); Creativity; Context (archaeology); Computer science; Artificial intelligence; Engineering design process; Iterative and incremental development; Management science; Software engineering |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Experimental / Quasi-experimental |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://doi.org/10.54517/m.v4i1.2164 |
| **Abstract** (1930 chars) | &lt;p&gt;The rapid development and adoption of generative artificial intelligence (AI) tools in the art and design education landscape have introduced both opportunities and challenges. This timely study addresses the need to effectively integrate these tools into the classroom while considering ethical implications and the importance of prompt engineering. By examining the iterative process of refining original ideas through multiple iterations, verbal expansion, and the use of OpenAI’s DALL-E2 for generating diverse visual outcomes, researchers gain insights into the potential benefits and pitfalls of these tools in an educational context. Students in the digital at case study were taught prompt engineering techniques and were tasked with crafting multiple prompts, focusing on refining their ideas over time. Participants demonstrated an increased understanding of the potential and limitations of generative AI tools and how to manipulate subject matter for more effective results. The iterative process encouraged students to explore and experiment with their creative ideas, leading to a deeper understanding of the possibilities offered by AI tools. Despite acknowledging the ethical concerns regarding copyright and the potential replacement of artists, students appreciated the value of generative AI tools for enhancing their sketchbooks and ideation process. Through prompt engineering and iterative processes, students developed a more detail-oriented approach to their work. The challenge of using AI-generated images as final products was conceptually intriguing, requiring further investigation and consideration of the prompts. This study highlights the potential benefits and challenges of integrating generative AI tools into art and design classrooms, emphasizing the importance of prompt engineering, iterative processes, and ethical considerations as these technologies continue to evolve.&lt;/p&gt; |

---

### Paper 40: LIT_s41239_022_00343_9

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s41239_022_00343_9` |
| **Title** | Augmented reality in architecture and construction education: state of the field and opportunities |
| **Authors** | Aso Hajirasouli; Saeed Banihashemi |
| **Year** | 2022 |
| **Journal / Venue** | International Journal of Educational Technology in Higher Education |
| **DOI** | 10.1186/s41239-022-00343-9 |
| **Source Database** | OpenAlex |
| **Citation Count** | 92 |
| **Keywords** | Augmented reality; Curriculum; Computer science; Educational technology; Field (mathematics); Higher education; Architecture; Mobile device; Transformational leadership; Engineering ethics |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://educationaltechnologyjournal.springeropen.com/counter/pdf/10.1186/s41239-022-00343-9 |
| **Abstract** (1664 chars) | Abstract Over the past decade, the architecture and construction (AC) industries have been evolving from traditional practices into more current, interdisciplinary and technology integrated methods. Complex and intricate digital technologies and mobile computing such as simulation, computational design and immersive technologies, have been exploited for different purposes such as reducing cost and time, improving design and enhancing overall project efficiency. Immersive technologies and augmented reality (AR), in particular, have proven to be extremely beneficial in this field. However, the application and usage of these technologies and devices in higher education teaching and learning environments are yet to be fully explored and still scarce. More importantly, there is still a significant gap in developing pedagogies and teaching methods that embrace the usage of such technologies in the AC curricula. This study, therefore, aims to critically analyse the current state-of-the-art and present the developed and improved AR approaches in teaching and learning methods of AC, addressing the identified gap in the extant literature, while developing transformational frameworks to link the gaps to their future research agenda. The conducted analysis incorporates the critical role of the AR implications on the AC students’ skillsets, pedagogical philosophies in AC curricula, techno-educational aspects and content domains in the design and implementation of AR environments for AC learning. The outcomes of this comprehensive study prepare trainers, instructors, and the future generation of AC workers for the rapid advancements in this industry. |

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
