# Paper Screening Prompt

## Task
Screen literature records from `06_analysis/literature_matrix.xlsx` for a **Scoping Review** on **Sustainable product design and circular design in industrial design**.

## Instructions
1. Read each record's title, abstract, and keywords from the literature matrix
2. Apply the inclusion/exclusion criteria from `00_project_config/inclusion_exclusion_criteria.md`
3. For each paper, decide: INCLUDE / EXCLUDE / UNCERTAIN
4. Record decisions in the "Inclusion_Decision" and "Exclusion_Reason" columns

## Constraints
- Only use data from `literature_matrix.xlsx` and `reading cards`
- Do NOT fabricate or invent any literature
- Do NOT generate fake DOIs
- If `data_mode = SAMPLE`, skip the record (mark as "SAMPLE - skip")
- If uncertain, mark as "needs_manual_check"

## Output Format
Paper ID | Decision | Reason
1 | INCLUDE | Relevant to design education
2 | EXCLUDE | Not about AI
3 | UNCERTAIN | Unclear from abstract

## Data Source
- `06_analysis/literature_matrix.xlsx`
- `05_reading_cards/`
