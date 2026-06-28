# Batch 010: Literature Card Generation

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

### Paper 46: LIT_dsj_2019_9

- **Title**: Design thinking, fast and slow: A framework for Kahneman’s dual-system theory in design
- **Authors**: Udo Kannengiesser; John S. Gero
- **Year**: 2019
- **Journal**: Design Science
- **DOI**: 10.1017/dsj.2019.9
- **Source Database**: OpenAlex
- **Citation Count**: 86
- **Keywords**: Brainstorming; Computer science; Design thinking; Cognition; Function (biology); Cognitive science; Artificial intelligence; Human–computer interaction; Psychology; Biology
- **Review Theme (pre-assigned)**: Design Creativity
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Design Thinking / Design Cognition
- **Abstract**: In his book Thinking, Fast and Slow , Daniel Kahneman presented a model of human cognition based on two modes or ‘systems’ of thinking: system 1 thinking that is fast and intuitive and system 2 thinking that is slow and tedious. This paper proposes a framework for applying Kahneman’s model to designing based on the function–behaviour–structure ontology. It casts four instances of designing in this framework: design fixation, case-based design, pattern-language-based design and brainstorming.

---

### Paper 47: LIT_s10639_024_13151_7

- **Title**: Students’ perceptions of ‘AI-giarism’: investigating changes in understandings of academic misconduct
- **Authors**: Cecilia Ka Yuk Chan
- **Year**: 2024
- **Journal**: Education and Information Technologies
- **DOI**: 10.1007/s10639-024-13151-7
- **Source Database**: OpenAlex
- **Citation Count**: 85
- **Keywords**: Misconduct; Perception; Educational technology; Psychology; Academic achievement; Pedagogy; Academic integrity; Mathematics education; Sociology; Social psychology
- **Review Theme (pre-assigned)**: Ethics and Authorship
- **Research Method (pre-assigned)**: Survey / Questionnaire
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: Abstract This novel study explores AI-giarism , an emergent form of academic dishonesty involving AI and plagiarism, within the higher education context. The objective of this study is to investigate students’ perception of adopting generative AI for research and study purposes, and their understanding of traditional plagiarism and their perception of AI-plagiarism. A survey, undertaken by 393 undergraduate and postgraduate students from a variety of disciplines, investigated their perceptions of diverse AI-giarism scenarios. The findings portray a complex landscape of understanding with clear disapproval for direct AI content generation and ambivalent attitudes towards subtler uses of AI. The study introduces a novel instrument to explore conceptualisation of AI-giarism, offering a significant tool for educators and policy-makers. This scale facilitates understanding and discussions around AI-related academic misconduct, contributing to pedagogical design and assessment in an era of AI integration. Moreover, it challenges traditional definitions of academic misconduct, emphasising the need to adapt in response to evolving AI technology. The study provides pivotal insights for academics and policy-makers concerning the integration of AI technology in education.

---

### Paper 48: LIT_bs15040523

- **Title**: Exploring the Dynamics of Artificial Intelligence Literacy on English as a Foreign Language Learners’ Willingness to Communicate: The Critical Mediating Roles of Artificial Intelligence Learning Self-Efficacy and Classroom Anxiety
- **Authors**: Qinqing Zhang; Nie Hua; Jiqun Fan; Honggang Liu
- **Year**: 2025
- **Journal**: Behavioral Sciences
- **DOI**: 10.3390/bs15040523
- **Source Database**: OpenAlex
- **Citation Count**: 83
- **Keywords**: Willingness to communicate; Psychology; Literacy; Foreign language; Construct (python library); Context (archaeology); Language acquisition; Anxiety; Self-efficacy; Mathematics education
- **Review Theme (pre-assigned)**: AI-assisted Design Ideation
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: The increasing incorporation of artificial intelligence (AI) in English as a foreign language (EFL) instruction has garnered much attention on the importance of technological elements in language instruction. However, while AI in education (AIED) is still in its early development, research on how learners' AI literacy affects their language learning outcomes is insufficient. Furthermore, studies examining the impact of learners' emotional states within the context of AIED are remarkably few. This study examines the interplay between AI literacy and EFL learners' willingness to communicate (WTC), emphasizing the mediating roles of learners' AI learning self-efficacy and foreign language classroom anxiety. This study utilizes structural equation modeling, analyzing data from 517 university students in China to construct a prediction model for WTC in AI-enhanced EFL contexts. The findings indicate that AI literacy improves self-efficacy in AI learning and diminishes classroom anxiety, both of which are significant mediators in the relationship between AI literacy and willingness to communicate. The study highlights the imperative of integrating AI literacy into EFL instruction to enhance learners' expressive confidence and mitigate fear. The findings improve understanding of the interplay between AI literacy, psychological factors, and language learning outcomes, offering practical insights for the integration of AI in EFL education.

---

### Paper 49: LIT_bjet_13556

- **Title**: A Competency Framework for AI Literacy: Variations by Different Learner Groups and an Implied Learning Pathway
- **Authors**: Hyunkyung Chee; Solmoe Ahn; Jihyun Lee
- **Year**: 2024
- **Journal**: British Journal of Educational Technology
- **DOI**: 10.1111/bjet.13556
- **Source Database**: OpenAlex
- **Citation Count**: 80
- **Keywords**: Psychology; Literacy; Mathematics education; Pedagogy; Computer science
- **Review Theme (pre-assigned)**: Ethics and Authorship
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Socio-technical Systems Theory
- **Abstract**: This study aims to develop a comprehensive competency framework for artificial intelligence (AI) literacy, delineating essential competencies and sub‐competencies. This framework and its potential variations, tailored to different learner groups (by educational level and discipline), can serve as a crucial reference for designing and implementing AI curricula. However, the research on AI literacy by target learners is still in its infancy, and the findings of several existing studies provide inconsistent guidelines for educational practices. Following the 2020 PRISMA guidelines, we searched the Web of Science, Scopus, and ScienceDirect databases to identify relevant studies published between January 2012 and October 2024. The quality of the included studies was evaluated using QualSyst. A total of 29 studies were identified, and their research findings were synthesized. Results show that at the K‐12 level, the required competencies include basic AI knowledge, device usage, and AI ethics. For higher education, the focus shifts to understanding data and algorithms, problem‐solving, and career‐related competencies. For general workforce, emphasis is placed on the interpretation and utilization of data and AI tools for specific careers, along with error detection and AI‐based decision‐making. This study connects the progression of specific learning objectives, which should be intensively addressed at each stage, to propose an AI literacy education pathway. We discuss the findings...

---

### Paper 50: LIT_s10639_024_13094_z

- **Title**: Development and validation of teacher artificial intelligence (AI) competence self-efficacy (TAICS) scale
- **Authors**: Thomas K. F. Chiu; Zubair Ahmad; Murat Çoban
- **Year**: 2024
- **Journal**: Education and Information Technologies
- **DOI**: 10.1007/s10639-024-13094-z
- **Source Database**: OpenAlex
- **Citation Count**: 78
- **Keywords**: Competence (human resources); Psychology; Self-efficacy; Scale (ratio); Mathematics education; Educational technology; Artificial intelligence; Computer science; Social psychology; Physics
- **Review Theme (pre-assigned)**: Human-AI Co-creation
- **Research Method (pre-assigned)**: Theoretical / Conceptual
- **Theory Framework (pre-assigned)**: Self-Determination Theory
- **Abstract**: Abstract Evaluating teacher AI competence levels and building effective, safe, and healthy learning environment are crucial steps in transitioning to AI-based education. Current established digital competence frameworks may indirectly address AI competence but often overlook the impact of AI on society, ethics, and assessment. Research on teacher AI competence is at its first stage, primarily focusing on theoretical and professional discussions, along with qualitative investigations. This study aims to propose and confirm the reliability and validity of a scale measuring teacher AI competence self-efficacy (TAICS) in K-12 education. The scale was developed using a Delphi method, and includes six dimensions: AI knowledge, AI pedagogy, AI assessments, AI ethics, human-centered education, and professional engagement. Each dimension contains four items. The scale was evaluated on a sample of 434 K-12 teachers through confirmatory factor analysis and model comparisons. The analyses showed that the scale is consistent across male and female teachers, as well as scientific and non-science teachers. The completed TAICS scale consists of 24 items and encompasses six dimensions of AI competence. It can be used to examine interventions and correlational research, as well as to inform the creation of new strategies and policies for AI in relation to teacher AI competence development.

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
