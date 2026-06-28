# Batch 006: Literature Card Generation for Scoping Review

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

### Paper 26: LIT_msarr_2024_10_2_0039

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_msarr_2024_10_2_0039` |
| **Title** | Integrating AI in education: Opportunities, challenges, and ethical considerations |
| **Authors** | Chima Abimbola Eden; Onyebuchi Nneamaka Chisom; Idowu Sulaimon Adeniyi |
| **Year** | 2024 |
| **Journal / Venue** | Magna Scientia Advanced Research and Reviews |
| **DOI** | 10.30574/msarr.2024.10.2.0039 |
| **Source Database** | OpenAlex |
| **Citation Count** | 169 |
| **Keywords** | Engineering ethics; Psychology; Management science; Political science; Sociology; Engineering |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Unclear |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://magnascientiapub.com/journals/msarr/sites/default/files/MSARR-2024-0039.pdf |
| **Abstract** (2133 chars) | Integrating Artificial Intelligence (AI) in education presents a promising frontier with manifold opportunities, yet it also poses significant challenges and necessitates ethical considerations. This review explores the multifaceted landscape of AI integration in education, highlighting its potential to revolutionize traditional pedagogical approaches, personalize learning experiences, and streamline administrative tasks. However, it also addresses the challenges pertaining to implementation, including issues related to accessibility, data privacy, and the digital divide. The opportunities afforded by AI in education are vast and transformative. AI-driven technologies have the capacity to adapt instruction to individual learning styles, thereby enhancing student engagement and academic outcomes. Additionally, AI-powered tools can automate administrative tasks, allowing educators to allocate more time to meaningful interactions with students. Moreover, AI holds promise in facilitating the creation of immersive learning environments through virtual reality and augmented reality applications, enriching the educational experience. Nevertheless, the integration of AI in education presents ethical considerations that warrant careful examination. Concerns regarding data privacy and security arise as educational institutions collect and analyze vast amounts of student data. Moreover, there are apprehensions about the potential for AI algorithms to perpetuate biases or reinforce inequalities if not implemented with conscientious oversight. Furthermore, questions surrounding the ethical use of AI in assessing student performance and making consequential decisions underscore the importance of establishing transparent and accountable practices. While the integration of AI in education offers unprecedented opportunities for innovation and improvement, it is imperative to navigate the associated challenges with diligence and ethical foresight. By addressing these challenges thoug... |

---

### Paper 27: LIT_s11423_024_10366_w

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_s11423_024_10366_w` |
| **Title** | A classification tool to foster self-regulated learning with generative artificial intelligence by applying self-determination theory: a case of ChatGPT |
| **Authors** | Thomas K. F. Chiu |
| **Year** | 2024 |
| **Journal / Venue** | Educational Technology Research and Development |
| **DOI** | 10.1007/s11423-024-10366-w |
| **Source Database** | OpenAlex |
| **Citation Count** | 164 |
| **Keywords** | Generative grammar; Educational technology; Artificial intelligence; Computer science; Generative model; Self-regulated learning; Psychology; Mathematics education |
| **Review Theme (pre-assigned)** | AI-assisted Design Ideation |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Self-Determination Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://link.springer.com/content/pdf/10.1007/s11423-024-10366-w.pdf |
| **Abstract** (1587 chars) | Abstract Generative AI such as ChatGPT provides an instant and individualized learning environment, and may have the potential to motivate student self-regulated learning (SRL), more effectively than other non-AI technologies. However, the impact of ChatGPT on student motivation, SRL, and needs satisfaction is unclear. Motivation and the SRL process can be explained using self-determination theory (SDT) and the three phases of forethought, performance, and self-reflection, respectively. Accordingly, a Delphi design was employed in this study to determine how ChatGPT-based learning activities satisfy students’ each SDT need, and foster each SRL phase from a teacher perspective. We involved 36 SDT school teachers with extensive expertise in technology enhanced learning to develop a classification tool for learning activities that affect student needs satisfaction and SRL phases using ChatGPT. We collaborated with the teachers in three rounds to investigate and identify the activities, and we revised labels, descriptions, and explanations. The major finding is that a classification tool for 20 learning activities using ChatGPT was developed. The tool suggests how ChatGPT better satisfy SDT-based needs, and fosters the three SRL phrases. This classification tool can assist researchers in replicating, implementing, and integrating successful ChatGPT in education research and development projects. The tool can inspire teachers to modify the activities using generative AI for their own teaching, and inform policymakers on how to develop guidelines for AI in education. |

---

### Paper 28: LIT_itp_07_2022_0519

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_itp_07_2022_0519` |
| **Title** | Artificial intelligence (AI) for user experience (UX) design: a systematic literature review and future research agenda |
| **Authors** | Åsne Stige; Efpraxia D. Zamani; Patrick Mikalef; Yuzhen Zhu |
| **Year** | 2023 |
| **Journal / Venue** | Information Technology and People |
| **DOI** | 10.1108/itp-07-2022-0519 |
| **Source Database** | OpenAlex |
| **Citation Count** | 147 |
| **Keywords** | Originality; Computer science; User experience design; Process (computing); Context (archaeology); Creativity; Engineering design process; Selection (genetic algorithm); Design process; Human–computer interaction |
| **Review Theme (pre-assigned)** | Design Creativity |
| **Research Method (pre-assigned)** | Systematic / Scoping Review |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://durham-repository.worktribe.com/preview/1719195/1718378AAM.pdf |
| **Abstract** (1522 chars) | Purpose The aim of this article is to map the use of AI in the user experience (UX) design process. Disrupting the UX process by introducing novel digital tools such as artificial intelligence (AI) has the potential to improve efficiency and accuracy, while creating more innovative and creative solutions. Thus, understanding how AI can be leveraged for UX has important research and practical implications. Design/methodology/approach This article builds on a systematic literature review approach and aims to understand how AI is used in UX design today, as well as uncover some prominent themes for future research. Through a process of selection and filtering, 46 research articles are analysed, with findings synthesized based on a user-centred design and development process. Findings The authors’ analysis shows how AI is leveraged in the UX design process at different key areas. Namely, these include understanding the context of use, uncovering user requirements, aiding solution design, and evaluating design, and for assisting development of solutions. The authors also highlight the ways in which AI is changing the UX design process through illustrative examples. Originality/value While there is increased interest in the use of AI in organizations, there is still limited work on how AI can be introduced into processes that depend heavily on human creativity and input. Thus, the authors show the ways in which AI can enhance such activities and assume tasks that have been typically performed by humans. |

---

### Paper 29: LIT_openpraxis_16_4_777

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_openpraxis_16_4_777` |
| **Title** | The Manifesto for Teaching and Learning in a Time of Generative AI: A Critical Collective Stance to Better Navigate the Future |
| **Authors** | Aras Bozkurt; Junhong Xiao; Robert Farrow; John Y. H. Bai; Chrissi Nerantzi; Stephanie Moore; Jon Dron; Christian M. Stracke; Lenandlar Singh; Helen Crompton; Apostolos Koutropoulos; Evgeniy Terentev; Angelica Pazurek; Mark Nichols; Alexander M. Sidorkin; Eamon Costello; Steven Watson; Dorothy Mulligan; Sarah Honeychurch; Charles B. Hodges; Mike Sharples; Andrew Swindell; Isak Froumin; Ahmed Tlili; Patricia J. Slagter van Tryon; Melissa Bond; Maha Bali; Jing Leng; Kai Zhang; Mutlu Cukurova; Thomas K. F. Chiu; Kyungmee Lee; Stefan Hrastinski; Manuel B. Garcia; Ramesh C. Sharma; Bryan Alexander; Olaf Zawacki‐Richter; Henk Huijser; Petar Jandrić; Chanjin Zheng; Peter Shea; Josep M. Duart; Chryssa Themelis; Anton Vorochkov; Sunagül Sani-Bozkurt; Robert L. Moore; Tutaleni I. Asino |
| **Year** | 2024 |
| **Journal / Venue** | Open Praxis |
| **DOI** | 10.55982/openpraxis.16.4.777 |
| **Source Database** | OpenAlex |
| **Citation Count** | 146 |
| **Keywords** | Manifesto; Generative grammar; Generative model; Sociology; Mathematics education; Computer science; Pedagogy; Cognitive science; Psychology; Epistemology |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Unclear |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://openpraxis.org/articles/777/files/6749b446d17e9.pdf |
| **Abstract** (1327 chars) | This manifesto critically examines the unfolding integration of Generative AI (GenAI), chatbots, and algorithms into higher education, using a collective and thoughtful approach to navigate the future of teaching and learning. GenAI, while celebrated for its potential to personalize learning, enhance efficiency, and expand educational accessibility, is far from a neutral tool. Algorithms now shape human interaction, communication, and content creation, raising profound questions about human agency and biases and values embedded in their designs. As GenAI continues to evolve, we face critical challenges in maintaining human oversight, safeguarding equity, and facilitating meaningful, authentic learning experiences. This manifesto emphasizes that GenAI is not ideologically and culturally neutral. Instead, it reflects worldviews that can reinforce existing biases and marginalize diverse voices. Furthermore, as the use of GenAI reshapes education, it risks eroding essential human elements&mdash;creativity, critical thinking, and empathy&mdash;and could displace meaningful human interactions with algorithmic solutions. This manifesto calls for robust, evidence-based research and conscious decision-making to ensure that GenAI enhances, rather than diminishes, human agency and ethical responsibility in education. |

---

### Paper 30: LIT_ijimai_2024_02_011

| Field | Value |
|-------|-------|
| **Literature ID** | `LIT_ijimai_2024_02_011` |
| **Title** | Generative Artificial Intelligence in Education: From Deceptive to Disruptive. |
| **Authors** | Marc Alier; Francisco José García‐Peñalvo; Jorge D. Camba |
| **Year** | 2024 |
| **Journal / Venue** | International Journal of Interactive Multimedia and Artificial Intelligence |
| **DOI** | 10.9781/ijimai.2024.02.011 |
| **Source Database** | OpenAlex |
| **Citation Count** | 141 |
| **Keywords** | Computer science; Generative grammar; Artificial intelligence; Data science |
| **Review Theme (pre-assigned)** | Ethics and Authorship |
| **Research Method (pre-assigned)** | Theoretical / Conceptual |
| **Theory / Framework (pre-assigned)** | Socio-technical Systems Theory |
| **AI Reading Priority** | priority_3_manual_check |
| **OA Status** | unchecked |
| **PDF URL** | https://doi.org/10.9781/ijimai.2024.02.011 |
| **Abstract** (1644 chars) | Generative Artificial Intelligence (GenAI) has emerged as a promising technology that can create original content, such as text, images, and sound. The use of GenAI in educational settings is becoming increasingly popular and offers a range of opportunities and challenges. This special issue explores the management and integration of GenAI in educational settings, including the ethical considerations, best practices, and opportunities. The potential of GenAI in education is vast. By using algorithms and data, GenAI can create original content that can be used to augment traditional teaching methods, creating a more interactive and personalized learning experience. In addition, GenAI can be utilized as an assessment tool and for providing feedback to students using generated content. For instance, it can be used to create custom quizzes, generate essay prompts, or even grade essays. The use of GenAI as an assessment tool can reduce the workload of teachers and help students receive prompt feedback on their work. Incorporating GenAI in educational settings also poses challenges related to academic integrity. With availability of GenAI models, students can use them to study or complete their homework assignments, which can raise concerns about the authenticity and authorship of the delivered work. Therefore, it is important to ensure that academic standards are maintained, and the originality of the student's work is preserved. This issue highlights the need for implementing ethical practices in the use of GenAI models and ensuring that the technology is used to support and not replace the student's learning experience. |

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
