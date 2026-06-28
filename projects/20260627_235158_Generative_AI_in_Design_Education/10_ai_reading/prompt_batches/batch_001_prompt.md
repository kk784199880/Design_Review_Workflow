# Batch 001: Literature Card Generation

You are analyzing academic papers for a SSCI/AHCI scoping review on
"Generative AI in Design Education".

## Instructions

For each paper below, output a structured JSON object with the fields
specified in the OUTPUT SCHEMA section. Follow these rules:

1. Only use information from the provided metadata (title, abstract, keywords, journal).
2. Do NOT invent DOIs, authors, years, or findings not present in the input.
3. If the abstract is insufficient, set confidence to "low" and mark needs_manual_check=true.
4. If the paper's full text is not available, note this in evidence_limitations.
5. Wrap your entire response in a JSON object with a "literature_cards" array.

## Papers

### Paper 1: LIT_ejed_12599

- **Title**: A systematic review of <scp>ChatGPT</scp> use in K‐12 education
- **Authors**: Peng Zhang; Gemma Tur
- **Year**: 2023
- **Journal**: European Journal of Education
- **DOI**: 10.1111/ejed.12599
- **Source Database**: OpenAlex
- **Citation Count**: 217
- **Keywords**: SWOT analysis; Curriculum; Strengths and weaknesses; Systematic review; Engineering ethics; Quality (philosophy); Pedagogy; Psychology; Management science; Knowledge management
- **Review Theme (pre-assigned)**: Ethics and Authorship
- **Research Method (pre-assigned)**: Systematic / Scoping Review
- **Theory Framework (pre-assigned)**: Unclear
- **Abstract**: Abstract This systematic review, adhering to the PRISMA framework, investigated the utilisation of ChatGPT, a language model developed by OpenAI, throughout Kindergarten to 12th grade (K‐12) educational settings. The review synthesises findings from 13 selected papers, encompassing the strengths, weaknesses, opportunities, and threats (SWOT) analysis of ChatGPT's implementation in K‐12 education, implications for various stakeholders, and practical recommendations. It is highlighted that ChatGPT could empower educators through curriculum, lesson planning, materials generation, differentiation, and optimising student learning experience through personalised learning. However, concerns regarding academic integrity and output quality must be addressed. The paper provides pedagogical recommendations and ethical considerations to utilise ChatGPT better. It contributes to the ongoing discourse about AI, particularly ChatGPT's role in K‐12 education, further inspiring future research and educational practices and facilitating the effective integration of ChatGPT into K‐12 educational settings where collaboration arises as a key role, in particular under the approach of co‐design for learning.

---

### Paper 2: LIT_feduc_2024_1328769

- **Title**: The use of ChatGPT in teaching and learning: a systematic review through SWOT analysis approach
- **Authors**: Dương Thị Thủy; C Da; Nguyễn Văn Hạnh
- **Year**: 2024
- **Journal**: Frontiers in Education
- **DOI**: 10.3389/feduc.2024.1328769
- **Source Database**: OpenAlex
- **Citation Count**: 172
- **Keywords**: SWOT analysis; Computer science; Context analysis; Management science; Data science; Artificial intelligence; Engineering; Business; Linguistics; Philosophy
- **Review Theme (pre-assigned)**: AI-assisted Design Ideation
- **Research Method (pre-assigned)**: Systematic / Scoping Review
- **Theory Framework (pre-assigned)**: Unclear
- **Abstract**: Introduction The integration of ChatGPT, an advanced AI-powered chatbot, into educational settings, has caused mixed reactions among educators. Therefore, we conducted a systematic review to explore the strengths and weaknesses of using ChatGPT and discuss the opportunities and threats of using ChatGPT in teaching and learning. Methods Following the PRISMA flowchart guidelines, 51 articles were selected among 819 studies collected from Scopus, ERIC and Google Scholar databases in the period from 2022-2023. Results The synthesis of data extracted from the 51 included articles revealed 32 topics including 13 strengths, 10 weaknesses, 5 opportunities and 4 threats of using ChatGPT in teaching and learning. We used Biggs’s Presage-Process-Product (3P) model of teaching and learning to categorize topics into three components of the 3P model. Discussion In the Presage stage, we analyzed how ChatGPT interacts with student characteristics and teaching contexts to ensure that the technology adapts effectively to diverse needs and backgrounds. In the Process stage, we analyzed how ChatGPT impacted teaching and learning activities to determine its ability to provide personalized, adaptive, and effective instructional support. Finally, in the Product stage, we evaluated how ChatGPT contributed to student learning outcomes. By carefully considering its application in each stage of teaching and learning, educators can make informed decisions, leveraging the strengths and addressing the wea...

---

### Paper 3: LIT_s41239_025_00503_7

- **Title**: Prompt engineering in higher education: a systematic review to help inform curricula
- **Authors**: Daniel Lee; Edward Palmer
- **Year**: 2025
- **Journal**: International Journal of Educational Technology in Higher Education
- **DOI**: 10.1186/s41239-025-00503-7
- **Source Database**: OpenAlex
- **Citation Count**: 147
- **Keywords**: Curriculum; Higher education; Engineering ethics; Engineering education; Medical education; Engineering management; Sociology; Pedagogy; Engineering; Political science
- **Review Theme (pre-assigned)**: AI-assisted Design Ideation
- **Research Method (pre-assigned)**: Systematic / Scoping Review
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: Abstract This paper presents a systematic review of the role of prompt engineering during interactions with Generative Artificial Intelligence (GenAI) in Higher Education (HE) to discover potential methods of improving educational outcomes. Drawing on a comprehensive search of academic databases and relevant literature, key trends, including multiple framework designs, are presented and explored to review the role, relevance, and applicability of prompt engineering to purposefully improve GenAI-generated responses in higher education contexts. Multiple experiments using a variety of prompt engineering frameworks are compared, contrasted and discussed. Analysis reveals that well-designed prompts have the potential to transform interactions with GenAI in higher education teaching and learning. Further findings show it is important to develop and teach pragmatic skills in AI interaction, including meaningful prompt engineering, which is best managed through a well-designed framework for creating and evaluating GenAI applications that are aligned with pre-determined contextual educational goals. The paper outlines some of the key concepts and frameworks that educators should be aware of when incorporating GenAI and prompt engineering into their teaching practices, and when teaching students the necessary skills for successful GenAI interaction.

---

### Paper 4: LIT_brb3_540

- **Title**: Functional neuroimaging of visual creativity: a systematic review and meta‐analysis
- **Authors**: Laura M. Pidgeon; Madeleine Grealy; Alex Duffy; Laura Hay; Chris McTeague; Tijana Vuletic; Damien Coyle; Sam J. Gilbert
- **Year**: 2016
- **Journal**: Brain and Behavior
- **DOI**: 10.1002/brb3.540
- **Source Database**: OpenAlex
- **Citation Count**: 133
- **Keywords**: Creativity; Psychology; Functional magnetic resonance imaging; Neuroimaging; Cognitive psychology; Functional neuroimaging; Electroencephalography; Brain activity and meditation; Cognition; Neural correlates of consciousness
- **Review Theme (pre-assigned)**: Design Creativity
- **Research Method (pre-assigned)**: Systematic / Scoping Review
- **Theory Framework (pre-assigned)**: Cognitive Load Theory
- **Abstract**: INTRODUCTION: The generation of creative visual imagery contributes to technological and scientific innovation and production of visual art. The underlying cognitive and neural processes are, however, poorly understood. METHODS: This review synthesizes functional neuroimaging studies of visual creativity. Seven functional magnetic resonance imaging (fMRI) and 19 electroencephalography (EEG) studies were included, comprising 27 experiments and around 800 participants. RESULTS: Activation likelihood estimation meta-analysis of the fMRI studies comparing visual creativity to non-rest control tasks yielded significant clusters in thalamus, left fusiform gyrus, and right middle and inferior frontal gyri. The EEG studies revealed a tendency for decreased alpha power during visual creativity compared to baseline, but comparisons of visual creativity to non-rest control tasks revealed inconsistent findings. CONCLUSIONS: The findings are consistent with suggested contributions to visual creativity of prefrontally mediated inhibition, evaluation, and working memory, as well as visual imagery processes. Findings are discussed in relation to prominent theories of the neural basis of creativity.

---

### Paper 5: LIT_systems11120566

- **Title**: The Exploration of Integrating the Midjourney Artificial Intelligence Generated Content Tool into Design Systems to Direct Designers towards Future-Oriented Innovation
- **Authors**: Hu Yin; Zipeng Zhang; Yuanyuan Liu
- **Year**: 2023
- **Journal**: Systems
- **DOI**: 10.3390/systems11120566
- **Source Database**: OpenAlex
- **Citation Count**: 105
- **Keywords**: Pace; Creativity; Design thinking; Product design; Computer science; Knowledge management; New product development; Product (mathematics); Design technology; Set (abstract data type)
- **Review Theme (pre-assigned)**: Design Creativity
- **Research Method (pre-assigned)**: Design-Based Research
- **Theory Framework (pre-assigned)**: Design Thinking / Design Cognition
- **Abstract**: In an age where computing capabilities are expanding at a breathtaking pace, the advent of Artificial Intelligence-Generated Content (AIGC) technology presents unprecedented opportunities and challenges to the future of design. It is crucial for designers to investigate how to utilize this powerful tool to facilitate innovation effectively. As AIGC technology evolves, it will inevitably shift the expectations of designers, compelling them to delve deeper into the essence of design creativity, transcending traditional sketching or modeling skills. This study provides valuable insights for designers on leveraging AIGC for forward-thinking design innovation. We focus on the representative AIGC tool, “Midjourney”, to explore its integration into design systems for collaborative innovation among content creators. We introduce an AIGC-based Midjourney path for product design and present a supporting tool card set: AMP-Cards. To confirm their utility, we undertook extensive validation through advanced prototype design research, task-specific project practices, and interdisciplinary collaborative seminars. Our findings indicate that AIGC can considerably enhance designers’ efficiency during product development, especially in the “explorative product shape” phase. The technology excels in identifying design styles and quickly producing varied design solutions. Moreover, AIGC’s capacity to swiftly translate creators’ concepts into visual forms greatly aids in multidisciplinary team com...

---

## OUTPUT SCHEMA

Respond with a JSON object containing a "literature_cards" array.
Each element must have this structure:

```json
{
  "literature_cards": [
    {
      "literature_id": "LIT_XXX",
      "title": "exact title from input",
      "research_object": "What/who is being studied?",
      "research_problem": "What problem does this address?",
      "design_field": "Design Education / HCI / etc.",
      "relevance_type": "educational / practical / methodological",
      "theory_framework": "Theory or framework used",
      "key_concepts": "Key concepts and definitions",
      "theory_usage": "How the theory is applied in this study",
      "method": "Research method used",
      "sample_data": "Participants, sample size, data sources",
      "analysis_procedure": "How data was analyzed",
      "evidence_type": "empirical / review / conceptual / case_study",
      "main_findings": ["finding 1", "finding 2", "finding 3"],
      "design_education_contribution": "Contribution to design education",
      "design_practice_contribution": "Contribution to design practice",
      "design_methodology_contribution": "Contribution to design methodology",
      "ai_hci_creativity_contribution": "Contribution to AI/HCI/creativity research",
      "stated_limitations": "Limitations stated by authors",
      "inferred_limitations": "Limitations you infer",
      "evidence_limitations": "Limitations of the evidence base",
      "review_theme": "Which review theme does this support?",
      "section_support": ["3", "4.1"],
      "core_supporting_marginal": "core / supporting / marginal",
      "confidence": "high / medium / low",
      "synthesis_notes": "How to use this in synthesis",
      "ai_confidence": "high / medium / low",
      "needs_manual_check": false,
      "pdf_used": false,
      "abstract_used": true
    }
  ]
}
```

## CRITICAL RULES

- Output ONLY the JSON object, no other text before or after.
- Do NOT merge papers. Each paper gets its own entry in the array.
- Do NOT reference papers outside this batch.
- Do NOT invent DOIs, author names, or findings not in the input.
- If the abstract is under 50 chars or missing, set ai_reading_mode to "metadata_only".
- Empty fields should be "" (empty string), not omitted.
