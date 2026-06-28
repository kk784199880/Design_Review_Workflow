# Future Roadmap

## v0.1.0 (Current) - MVP Foundation
- [x] CLI workflow with interactive prompts
- [x] Project folder generation
- [x] Search query builder for 6 databases
- [x] OpenAlex & Crossref API integration
- [x] Semantic Scholar API framework
- [x] Unpaywall OA status checking
- [x] Deduplication (DOI + title + author/year)
- [x] Literature matrix Excel generation
- [x] Markdown reading card generation
- [x] Review outline templates (EN/CN)
- [x] AI prompt export mode
- [x] BibTeX/RIS export
- [x] Local file import (CNKI/WoS/Scopus exports)
- [x] Sample data for demo/testing

## v0.2.0 - Enhanced API & AI (PARTIALLY COMPLETED)
- [x] PRISMA flow diagram auto-generation (rule-based, v0.3.0)
- [x] Improved abstract extraction (v0.3.0)
- [ ] Live Claude API integration (target v0.4)
- [ ] Live DeepSeek API for Chinese writing (target v0.4)
- [ ] Live OpenAI-compatible API (target v0.4)
- [ ] Automatic paper summarization (batch) (target v0.4)
- [ ] Theme clustering with LLM assistance (target v0.4)
- [ ] Author affiliation parsing
- [ ] Funding information extraction

## v0.3.0 - Analysis & Visualization (COMPLETED)
- [x] Publication trend charts (matplotlib)
- [x] Journal distribution charts
- [x] Method distribution visualization
- [ ] Keyword co-occurrence visualization
- [ ] Co-citation network export (VOSviewer format)
- [ ] Geographic distribution maps
- [ ] Timeline visualization of research themes
- [ ] Interactive HTML reports

## v0.3.1 - Data Quality & Dedup Hardening (COMPLETED)
- [x] 5-Level deduplication (DOI/title/fuzzy/author-year-journal)
- [x] Data quality auditor (field completeness, DOI validity, A-F score)
- [x] Cross-source overlap analysis
- [x] Candidate pool builder (4 pools: final/AI/manual/excluded)
- [x] Enhanced DOI/title/author normalization
- [x] 65 tests

## v0.3.2 - QA Gate Before AI Reading (COMPLETED)
- [x] Conservative dedup thresholds (L3>=0.94, L4>=0.90, L5>=0.88)
- [x] Potential duplicate tracking (not auto-merged)
- [x] AI reading pool capped at 50, quality-scored
- [x] Priority rename: core/supporting/manual_check
- [x] v0.4 AI reading input manifest
- [x] 74 tests

## v0.4.0 - Writing Support
- [ ] Automatic section drafting from matrix data
- [ ] Citation suggestion engine
- [ ] Academic language polish (real-time)
- [ ] Multi-format reference generation (APA/MLA/Chicago)
- [ ] Word .docx template with proper formatting
- [ ] LaTeX template support
- [ ] Writing progress tracking
- [ ] Version history for drafts

## v0.5.0 - Chinese Database Support
- [ ] CNKI export format optimization
- [ ] Chinese keyword processing (jieba)
- [ ] Bilingual matrix support
- [ ] Chinese academic writing templates
- [ ] Chinese-English terminology mapping
- [ ] 万方/维普 export parsers

## v1.0.0 - Full Release
- [ ] Web UI (Streamlit or Gradio)
- [ ] Multi-project dashboard
- [ ] Project comparison tools
- [ ] Team collaboration features
- [ ] Zotero two-way sync
- [ ] Comprehensive test suite (>80% coverage)
- [ ] User documentation
- [ ] Video tutorials

## Future Ideas (v1.x+)
- Snowball citation tracking
- Journal selection advisor (match review to journals)
- Peer review simulation
- Automatic PRISMA checklist verification
- Integration with systematic review tools (Covidence, Rayyan)
- LLM-based research gap identification
- Automated research proposal generation
