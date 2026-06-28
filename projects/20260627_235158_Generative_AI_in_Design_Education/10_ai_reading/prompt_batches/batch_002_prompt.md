# Batch 002: Literature Card Generation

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

### Paper 6: LIT_electronics13020269

- **Title**: A Review of Immersive Technologies, Knowledge Representation, and AI for Human-Centered Digital Experiences
- **Authors**: Nikolaos Partarakis; Xenophon Zabulis
- **Year**: 2024
- **Journal**: Electronics
- **DOI**: 10.3390/electronics13020269
- **Source Database**: OpenAlex
- **Citation Count**: 97
- **Keywords**: Computer science; Interoperability; Digitization; Semantic technology; Human–computer interaction; Semantic Web; Knowledge management; Emerging technologies; Data science; World Wide Web
- **Review Theme (pre-assigned)**: Human-AI Co-creation
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: The evolution of digital technologies has resulted in the emergence of diverse interaction technologies. In this paper, we conducted a review of seven domains under a human-centric approach user interface design, human-centered web-based information systems, semantic knowledge representation, X-reality applications, human motion and 3D digitization, serious games, and AI. In this review, we studied these domains concerning their impact on the way we interact with digital interfaces, process information, and engage in immersive experiences. As such, we highlighted the shifts in design paradigms, user-centered principles, and the rise of web-based information systems. The results of such shifts are materialized in modern immersive technologies, semantic knowledge representation, serious games, and the facilitation of artificial intelligence for interactions. Through this exploration, we aimed to assist our understanding of the challenges that lie ahead. The seamless integration of technologies, ethical considerations, accessibility, education for technological literacy, interoperability, user trust, environmental sustainability, and regulatory frameworks are becoming significant. These challenges present opportunities for the future to enrich human experiences while addressing societal needs. This paper lays the groundwork for thoughtful and innovative approaches to the challenges that will define the future of human–computer interaction and information technologies.

---

### Paper 7: LIT_s10734_023_01148_z

- **Title**: A review of the benefits and drawbacks of high-stakes final examinations in higher education
- **Authors**: Sarah French; Ashton L. Dickerson; Raoul A. Mulder
- **Year**: 2023
- **Journal**: Higher Education
- **DOI**: 10.1007/s10734-023-01148-z
- **Source Database**: OpenAlex
- **Citation Count**: 93
- **Keywords**: Summative assessment; Psychology; Cheating; Empirical evidence; Recall; Higher education; Grading (engineering); Anxiety; Empirical research; Social psychology
- **Review Theme (pre-assigned)**: Design Evaluation and Assessment
- **Research Method (pre-assigned)**: Unclear
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: Abstract High-stakes examinations enjoy widespread use as summative assessments in higher education. We review the arguments for and against their use, across seven common themes: memory recall and knowledge retention; student motivation and learning; authenticity and real-world relevance; validity and reliability; academic misconduct and contract cheating; stress, anxiety and wellbeing; and fairness and equity. For each theme, we evaluate empirical evidence for the perceived pedagogical benefits and pedagogical drawbacks of high-stakes examinations. We find that relatively few of the perceived academic benefits of high-stakes examinations have a strong evidence base. Support for their use is largely rooted in opinion and pragmatism, rather than being justified by scientific evidence or pedagogical merit. By contrast, there is substantial evidence for pedagogical drawbacks of high-stakes summative examinations. We conclude that the current heavy reliance on high-stakes final examinations in many university subjects is poorly justified by the balance of empirical evidence.

---

### Paper 8: LIT_s21165439

- **Title**: Generative Design in Building Information Modelling (BIM): Approaches and Requirements
- **Authors**: Wei Ma; Xiangyu Wang; Jun Wang; Xiaolei Xiang; Junbo Sun
- **Year**: 2021
- **Journal**: Sensors
- **DOI**: 10.3390/s21165439
- **Source Database**: OpenAlex
- **Citation Count**: 84
- **Keywords**: Building information modeling; Systems engineering; Generative Design; Computer science; Engineering; Construction engineering; Generative grammar; Artificial intelligence; Operations management; Metric (unit)
- **Review Theme (pre-assigned)**: Unclassified
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Unclear
- **Abstract**: The integration of generative design (GD) and building information modelling (BIM), as a new technology consolidation, can facilitate the constructability of GD's automatic design solutions, while improving BIM's capability in the early design phase. Thus, there has been an increasing interest to study GD-BIM, with current focuses mainly on exploring applications and investigating tools. However, there are a lack of studies regarding methodological relationships and skill requirement based on different development objectives or GD properties; thus, the threshold of developing GD-BIM still seems high. This study conducts a critical review of current approaches for developing GD in BIM, and analyses methodological relationships, skill requirements, and improvement of GD-BIM development. Accordingly, novel perspectives of objective-oriented, GD component-based, and skill-driven GD-BIM development as well as reference guides are proposed. Finally, future research directions, challenges, and potential solutions are discussed. This research aims to guide designers in the building industry to properly determine approaches for developing GD-BIM and inspire researchers' future studies.

---

### Paper 9: LIT_ijep_v15i1_53379

- **Title**: How Generative AI Influences Students’ Self-Regulated Learning and Critical Thinking Skills? A Systematic Review
- **Authors**: Juli Sardi; Darmansyah Darmansyah; Oriza Candra; Devi Faizah Yuliana; Habibullah Habibullah; Doni Tri Putra Yanto; Fivia Eliza
- **Year**: 2025
- **Journal**: International Journal of Engineering Pedagogy (iJEP)
- **DOI**: 10.3991/ijep.v15i1.53379
- **Source Database**: OpenAlex
- **Citation Count**: 76
- **Keywords**: Metacognition; Critical thinking; Scopus; Generative grammar; Psychology; Process (computing); Computer science; Knowledge management; Mathematics education; Artificial intelligence
- **Review Theme (pre-assigned)**: Design Evaluation and Assessment
- **Research Method (pre-assigned)**: Systematic / Scoping Review
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: Generative artificial intelligence (AI), particularly tools such as ChatGPT, is transforming education by enhancing self-regulated learning (SRL) and critical thinking skills, two essential competencies in the digital era. This study systematically analyzes the impact of generative AI on these skills using the PRISMA (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) framework to identify, evaluate, and synthesize relevant studies. Document searches were conducted in Scopus, Web of Science, and ScienceDirect, focusing on publications from 2022 to 2024, when ChatGPT was first widely adopted. Of the 3,214 documents identified, 557 met the initial screening criteria, and 38 studies were selected for detailed analysis. The findings reveal that 71.4% of studies reported AI’s positive role in SRL, mainly through personalized learning, metacognitive support, and adaptive feedback. Likewise, 62.5% of studies reported its significant role in critical thinking, supporting the process of analysis, evaluation, and reflection. However, researchers cautioned against an overreliance on technology, which one said could take away some students’ ability to think for themselves. Such findings indicate that educational institutions need to change their ways and include generative AI in a model that focuses on areas that foster learner independence. This approach will assist teachers and decision-makers in harnessing the distinctive kitsch of AI technology by creating new learni...

---

### Paper 10: LIT_s40691_023_00339_7

- **Title**: Revolutionising textile manufacturing: a comprehensive review on 3D and 4D printing technologies
- **Authors**: João P. Manaia; Fábio Cerejo; João Duarte
- **Year**: 2023
- **Journal**: Fashion and Textiles
- **DOI**: 10.1186/s40691-023-00339-7
- **Source Database**: OpenAlex
- **Citation Count**: 74
- **Keywords**: 3D printing; Scalability; Personalization; Computer science; Manufacturing engineering; Clothing; Modular design; Resource (disambiguation); Sustainability; Supply chain
- **Review Theme (pre-assigned)**: Unclassified
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Unclear
- **Abstract**: Abstract An exhaustive and integrative overview of recent developments in 3D and 4D textiles based on Additive Manufacturing (AM) were provided in order to identify the current state‐of‐the‐art. Despite all scientific progress, AM applied on textiles is a challenging technique and is still at an embryonic stage of research and technological development (R&amp;TD), mainly due to the technological gap between featured prototypes and scalability in manufacturing. Despite its full potential across a range of different applications, such as development of functional filament fibres/wires, 3D printing on textiles, 3D printing completed garments and 4D textiles, needs future developments. Although, AM applied on textiles, enables cost and resource efficiency for small scale production through localised production, shorten supply chain and demand driven manufacture, both customisable and scalable, embracing cost and environmental sustainability. The opportunities and limits of 3D and 4D printing textiles are also discussed. Finally, the conclusion highlights the potential future development and application of the convergence of advanced computational design techniques, product customization, mathematical modelling, simulation, and digital modelling within multifunctional textiles. Graphical Abstract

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
