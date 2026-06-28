# Batch 008: Literature Card Generation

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

### Paper 36: LIT_arxiv_2303_10158

- **Title**: Data-centric Artificial Intelligence: A Survey
- **Authors**: Daochen Zha; Zaid Pervaiz Bhat; Kwei-Herng Lai; Fan Yang; Zhimeng Jiang; Shaochen Zhong; Xia Hu
- **Year**: 2023
- **Journal**: arXiv (Cornell University)
- **DOI**: 10.48550/arxiv.2303.10158
- **Source Database**: OpenAlex
- **Citation Count**: 99
- **Keywords**: Computer science; Data science; Enabling; Data quality; Field (mathematics); GRASP; Quality (philosophy); Domain (mathematical analysis); Inference; Automation
- **Review Theme (pre-assigned)**: Human-AI Co-creation
- **Research Method (pre-assigned)**: Survey / Questionnaire
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: Artificial Intelligence (AI) is making a profound impact in almost every domain. A vital enabler of its great success is the availability of abundant and high-quality data for building machine learning models. Recently, the role of data in AI has been significantly magnified, giving rise to the emerging concept of data-centric AI. The attention of researchers and practitioners has gradually shifted from advancing model design to enhancing the quality and quantity of the data. In this survey, we discuss the necessity of data-centric AI, followed by a holistic view of three general data-centric goals (training data development, inference data development, and data maintenance) and the representative methods. We also organize the existing literature from automation and collaboration perspectives, discuss the challenges, and tabulate the benchmarks for various tasks. We believe this is the first comprehensive survey that provides a global view of a spectrum of tasks across various stages of the data lifecycle. We hope it can help the readers efficiently grasp a broad picture of this field, and equip them with the techniques and further research ideas to systematically engineer data for building AI systems. A companion list of data-centric AI resources will be regularly updated on https://github.com/daochenzha/data-centric-AI

---

### Paper 37: LIT_j_system_2024_103225

- **Title**: Academic communication with AI-powered language tools in higher education: From a post-humanist perspective
- **Authors**: Amy Wanyu Ou; Christian Stöhr; Hans Malmström
- **Year**: 2024
- **Journal**: System
- **DOI**: 10.1016/j.system.2024.103225
- **Source Database**: OpenAlex
- **Citation Count**: 99
- **Keywords**: Viewpoints; Humanism; Thematic analysis; Perspective (graphical); Pedagogy; Agency (philosophy); English for academic purposes; Higher education; Mathematics education; Identity (music)
- **Review Theme (pre-assigned)**: AI-assisted Design Ideation
- **Research Method (pre-assigned)**: Survey / Questionnaire
- **Theory Framework (pre-assigned)**: Unclear
- **Abstract**: AI-powered language tools (AILTs) are commonly used by university students, yet there is a limited understanding of how students utilise and perceive these tools in everyday academic communication practice. Employing a post-humanist lens and based on over 1700 open-ended comments from a nationwide student survey, this qualitative study examined students' lived AILT experiences to explicate the impact of AILTs on academic communication in higher education learning and assessment. Thematic analysis of the data shows that students' academic writing is realised by assemblages of distributed spatial and personal linguistic repertoires, underscoring AILT's role in enhancing students' communicative performance and personal language development. AILTs are also conducive to transforming the academic writing process into an additional learning space. Students have developed a new identity as spatially advised learners, enabling them to assert their agency in terms of language development and subject-content knowledge while also holding critical perspectives on the limitations of AI. Furthermore, the findings point to divergent and eclectic student viewpoints on the ethical concerns of AILTs in assessment in the absence of university instructions. The study discusses implications for university policymaking and pedagogy in developing teaching and assessment methods that match students' stances and needs in AI-mediated academic communication.

---

### Paper 38: LIT_14780771241254637

- **Title**: Can artificial intelligence support creativity in early design processes?
- **Authors**: Tilanka Chandrasekera; Zahrasadat Hosseini; Ubhaya Perera
- **Year**: 2024
- **Journal**: International Journal of Architectural Computing
- **DOI**: 10.1177/14780771241254637
- **Source Database**: OpenAlex
- **Citation Count**: 98
- **Keywords**: Creativity; Computer science; Architectural engineering; Artificial intelligence; Engineering; Systems engineering; Cognitive science; Psychology; Social psychology
- **Review Theme (pre-assigned)**: Design Creativity
- **Research Method (pre-assigned)**: Experimental / Quasi-experimental
- **Theory Framework (pre-assigned)**: Design Thinking / Design Cognition
- **Abstract**: This study focuses on Generative Artificial Intelligence (AI) and its transformative impact on design ideation. Generative AI, recognized for its ability to produce a wide array of design alternatives, has become an important tool in design, reshaping traditional methodologies. It facilitates the generation of novel and diverse design forms, acting as a co-creator in the design process. This technology, through machine learning and pattern recognition, analyzes extensive design datasets, enabling the production of innovative solutions. The utilization of generative AI extends beyond replicating AI-provided solutions; it aids in developing and influencing novel concepts, thus fostering original design solutions. This aligns with the concept of ‘reflective practice’ in design, where designers iteratively refine concepts through a dialogue between thought and action. The study employed a quasi-experimental design with 40 design students, randomly assigned to two groups of 20 each. Conducted in two phases, each phase involved a distinct urban furniture design task. In Phase 1, Group A was provided with a text-to-image generating AI tool, while Group B was not. In Phase 2, both groups undertook a similar task without AI assistance. This design exercise allowed for examining the influence of AI on creativity and cognitive load. Design outcomes from both tasks were anonymized and evaluated by experienced professionals using the Creative Product Semantic Scale (CPSS), which measures ...

---

### Paper 39: LIT_bjet_12535

- **Title**: Collaborative learning in architectural education: Benefits of combining conventional studio, virtual design studio and live projects
- **Authors**: Carolina Rodriguez; Roland Hudson; Chantelle Niblock
- **Year**: 2016
- **Journal**: British Journal of Educational Technology
- **DOI**: 10.1111/bjet.12535
- **Source Database**: OpenAlex
- **Citation Count**: 96
- **Keywords**: Studio; Design studio; Context (archaeology); Computer science; Abstraction; Experiential learning; Multimedia; Pedagogy; Sociology; Telecommunications
- **Review Theme (pre-assigned)**: Design Education and Pedagogy
- **Research Method (pre-assigned)**: Unclear
- **Theory Framework (pre-assigned)**: Experiential Learning Theory
- **Abstract**: Abstract Combinations of Conventional Studio and Virtual Design Studio (VDS) have created valuable learning environments that take advantage of different instruments of communication and interaction. However, past experiences have reported limitations in regards to student engagement and motivation, especially when the studio projects encourage abstraction or are detached from context or reality. This study proposes a hybrid approach that overcomes these limitations by blending conventional studio, VDS and live projects. This blend aims to foster opportunities from within a real design situation, while promoting different levels of motivation and engagement. Two case studies comprising academic projects between the University of Los Andes, Colombia and the University of Nottingham, UK were used to validate the approach. In these, students interacted with peers, teachers, people from industry and the community to build 1:1 scale projects, with budgets and timeframe constraints. The study proved that students could successfully work collaboratively and build confidence in their own abilities when placed in a real setting, which enabled interactions face‐to‐face and at a distance to solve a challenge and achieve a common goal. The article reports on lessons learnt from these collaborative learning experiences, which reflect on contemporary cross‐cultural design practiced today.

---

### Paper 40: LIT_21650349_2023_2167124

- **Title**: The effect of AI-based inspiration on human design ideation
- **Authors**: Jingoog Kim; Mary Lou Maher
- **Year**: 2023
- **Journal**: International Journal of Design Creativity and Innovation
- **DOI**: 10.1080/21650349.2023.2167124
- **Source Database**: OpenAlex
- **Citation Count**: 95
- **Keywords**: Ideation; Conceptual design; Creativity; Similarity (geometry); Novelty; Conceptual model; Process (computing); Task (project management); Computer science; Engineering design process
- **Review Theme (pre-assigned)**: Design Creativity
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Creativity Theory
- **Abstract**: Computational co-creative systems in design allow users to collaborate with an AI partner on open-ended creative tasks in the design process. Co-creative systems can enhance design creativity by inspiring the exploration of novel design solutions in the initial idea generation. However, there are a lack of studies about the effect of co-creative systems on the cognitive process during ideation. This study examines the effect of an AI-based co-creative design tool that provides inspirations based on conceptual similarity on design ideation. It was hypothesized that conceptually similar inspirations have a significant influence on design ideation than random inspirations. The Collaborative Ideation Partner (CIP), a co-creative design system that provides inspirational images based on conceptual similarity, was developed to examine the effect of an AI Model for conceptual similarity on ideation during a design task. We conducted an experiment with a control condition in which the images are selected randomly from a curated database for inspiration and a treatment condition in which conceptual similarity is the basis for selecting the next inspiring image. Our findings show that the AI model of conceptual similarity used in the treatment condition has a significant effect on the novelty, variety, and quantity of ideas during human design ideation.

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
