# Sustainable Industrial Design — 100 Record Trial Report

**Date**: 2026-06-28 15:18:01
**Project**: `20260628_151241_Sustainable_Industrial_Design`
**Version**: v0.4.8
**Topic**: 工业设计视角下的可持续设计
**Review Type**: Scoping Review | **Language**: Bilingual (CN/EN)

---

## 1. Executive Summary

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Decision | **ADJUST_QUERY_FIRST** | — | — |
| Final candidate pool | 46 | ≥ 50 | ✗ |
| H+M relevance | 46 | ≥ 50 | ✗ |
| AI reading pool | 46 | ≥ 30 | ✓ |
| Drift rate | 2.9% | ≤ 20% | ✓ |
| Sample data | 0 | = 0 | ✓ |
| Crossref precision | 76.3% | ≥ 80% | ✗ |
| OpenAlex precision | 10.0% | ≥ 30% | ✗ |

---

## 2. Retrieval Summary

| Metric | Value |
|--------|-------|
| Crossref returned | **60** |
| OpenAlex fetched | **25** (passed topic filter: 10, excluded: 15) |
| Semantic Scholar returned | **0** |
| API failed / rate limited | 0 |
| Total before dedup | **70** |
| Duplicates removed | 1 |
| Strict exclusion filtered | 0 |
| Final after all filters | **69** |
| Sample data count | **0** (all real) |

### Query Strategy

**Group A** (Industrial/Product Design — AND-mandatory):
```
industrial design, product design, product development, design engineering, design research, product redesign, design process
```

**Group B** (Sustainable Design):
```
sustainable design, sustainable product design, design for sustainability, eco-design, ecodesign, life cycle design, lifecycle design, life cycle assessment, LCA, design for environment, green design
```

**Group C** (Circular Design):
```
circular design, circular product design, circular economy, design for circular economy, product-service system, PSS design, design for disassembly, design for repair, repairability, durability, design for longevity, material circularity, design for remanufacturing
```

**Logic**: (Group A) AND (Group B OR Group C)

**OpenAlex query**: `("industrial design" OR "product design" OR "eco-design" OR "ecodesign" OR "design for sustainability" OR "design engineering") AND ("sustainable design" OR "life cycle assessment" OR "circular econom...`
**Crossref query**: `"industrial design" OR "product design" OR "product development" OR "design engineering" OR "design research" OR "product redesign" OR "design process" OR "sustainable design" OR "sustainable product ...`
**S2 query**: `"sustainable product design" OR "industrial design" sustainability OR "eco-design" product OR "circular product design" OR "design for sustainability" OR "product lifecycle design" OR "design for disa...`

---

## 3. Data Validity

| Metric | Value |
|--------|-------|
| DOI valid | 69 (100.0%) |
| DOI missing | 0 |
| Requested year range | 2015–2026 |
| Actual year range | 2015–2026 |
| Out of range records | 0 |
| Verified records | 66 |

---

## 4. Candidate Pools

| Metric | Value |
|--------|-------|
| **Final candidate pool** | **46** |
| **AI reading pool** | **46** |
| Manual review pool | 23 |
| Excluded pool | 0 |
| Relevance: High | 35 (50.7%) |
| Relevance: Medium | 11 (15.9%) |
| Relevance: Low | 22 (31.9%) |
| Relevance: Exclude | 1 (1.4%) |
| **High + Medium** | **46** (66.7%) |

---

## 5. Full-Text Acquisition (Legal OA Only)

| Metric | Value |
|--------|-------|
| Full text downloaded | 0 |
| Full text URL available (OA link found) | **55** |
| Abstract only | 0 |
| Metadata only | 14 |
| Inaccessible full text | 0 |

---

## 6. Direction Drift Check

| Category | Count | Percentage |
|----------|-------|------------|
| **ON_TOPIC** (industrial/product/eco/circular design) | **42** | 60.9% |
| MIXED (industrial + drift keywords) | 4 | 5.8% |
| DRIFT (off-topic adjacent fields) | 2 | 2.9% |
| UNCLEAR | 21 | 30.4% |
| **Drift rate** | **2.9%** | Threshold: ≤ 20% |

### Drift Categories Applied
- **architecture_urban** (flag_as_drift): architecture, urban, landscape, building, construction, city, regional planning, civil engineering...
- **medical_clinical** (flag_as_drift): food, nutrition, clinical, patient, medical, healthcare, disease, dementia...
- **pure_materials_energy** (flag_as_drift): lithium-ion, battery, electrode, electrocatalysis, photocatalysis, ammonia synthesis, hydrogen fuel, concrete...
- **agriculture_water** (flag_as_drift): agriculture, crop, soil, water treatment, wastewater, irrigation, fertilizer...
- **environmental_policy_no_design** (flag_unclear): climate policy, carbon tax, energy policy, environmental regulation, environmental governance...

### Strict Exclusion Keywords Applied
- **architecture_urban**: architecture, urban planning, urban design, landscape, building design, construction...
- **medical_clinical**: food, nutrition, clinical, patient, medical, healthcare...
- **energy_materials_pure**: lithium-ion battery, battery chemistry, battery electrode, ammonia synthesis, hydrogen fuel cell, electrocatalysis...

---

## 7. Source-by-Source Quality Assessment

| Source | Total | ON_TOPIC | DRIFT | UNCLEAR | Precision | Recommendation |
|--------|-------|----------|-------|---------|-----------|----------------|
| **Crossref** | 59 | 42 | 1 | 13 | **76.3%** | Review query |
| **OpenAlex** | 10 | 0 | 1 | 8 | **10.0%** | Needs further tuning |
| **Semantic Scholar** | 0 | 0 | 0 | 0 | — | API key needed |

---

## 8. Crossref Results (Primary Source)

| # | Title | Year | Journal | DOI | Relevance | Direction | FT |
|---|-------|------|---------|-----|-----------|-----------|----|
| 1 | Circular Product Design. A Multiple Loops Life Cycle Design Approach for the Cir | 2017 | The Design Journal | 10.1080/14606925.2017.1352686 | high | ON_TOPIC | full_text_url_available |
| 2 | Design for environmentally sustainable furniture systems – the knowledge and kno | 2023 | The Design Journal | 10.1080/14606925.2023.2178717 | high | ON_TOPIC | metadata_only |
| 3 | OPPORTUNITIES FOR PRODUCT SERVICE SYSTEM DESIGN IN THE PROCESS OF TRANSITION TO  | 2021 | Innovation in Woodworking Industry and E | 10.66211/inno.2021.1.335 | low | UNCLEAR | full_text_url_available |
| 4 | Collaborative product design processes of industrial design and engineering desi | 2016 | Design Studies | 10.1016/j.destud.2016.06.003 | high | ON_TOPIC | full_text_url_available |
| 5 | Metal Product Design Strategy According to the Principles of Circular Economy | 2024 | Journal of Design Sciences and Applied A | 10.21608/jdsaa.2023.222472.134 | high | ON_TOPIC | full_text_url_available |
| 6 | EXAMINING THE ROLE AND FUTURE POTENTIAL OF DESIGN FOR DISASSEMBLY METHODS TO SUP | 2023 | Proceedings of the Design Society | 10.1017/pds.2023.174 | high | ON_TOPIC | full_text_url_available |
| 7 | The impact of Eco-Design strategies in improving Industrial Product Lifecycle | 2024 | International Design Journal | 10.21608/idj.2024.329320 | high | ON_TOPIC | full_text_url_available |
| 8 | Product Eco-Design in the Era of the Circular Economy | 2024 | Sustainability | 10.3390/su17010213 | high | ON_TOPIC | full_text_url_available |
| 9 | Product Design and Consumer Behaviour in a Circular Economy | 2018 | Sustainability | 10.3390/su10103704 | high | ON_TOPIC | full_text_url_available |
| 10 | Evolution of design for sustainability: From product design to design for system | 2016 | Design Studies | 10.1016/j.destud.2016.09.002 | high | ON_TOPIC | full_text_url_available |
| 11 | Product sustainable design for carbon footprint during product life cycle | 2021 | Journal of Engineering Design | 10.1080/09544828.2021.1921130 | medium | ON_TOPIC | metadata_only |
| 12 | From an Ecodesign Guide to a Sustainable Design Guide : Complementing Social Asp | 2017 | Archives of Design Research | 10.15187/adr.2017.05.30.2.47 | high | ON_TOPIC | full_text_url_available |
| 13 | Makigami in the Product Development Process – Using a Lean Methodology to Integr | 2023 | Industry 4.0 Science | 10.30844/i4se.23.1.64 | high | ON_TOPIC | full_text_url_available |
| 14 | Collaborative Circular Design. Incorporating Life Cycle Thinking into an Interdi | 2019 | The Design Journal | 10.1080/14606925.2019.1595416 | high | ON_TOPIC | full_text_url_available |
| 15 | Concurrent Design Strategy in Product Design and Development | 2023 | International Design Journal | 10.21608/idj.2023.227991.1088 | high | ON_TOPIC | full_text_url_available |
| 16 | Methodology of Eco-Design and Software Development for Sustainable Product Desig | 2024 | Sustainability | 10.3390/su16072626 | high | ON_TOPIC | full_text_url_available |
| 17 | A Design Management and Design Thinking Approach for Developing Smart Product Se | 2021 | Journal of Design Studio | 10.46474/jds.933488 | high | ON_TOPIC | full_text_url_available |
| 18 | EXTENDING PRODUCT FAMILY DESIGN METHODS TO PRODUCT-SERVICE-SYSTEM FAMILY DESIGN | 2021 | Proceedings of the Design Society | 10.1017/pds.2021.417 | low | MIXED | full_text_url_available |
| 19 | A methodology for Product redesign and design refresh | 2022 | International Design Journal | 10.21608/idj.2023.149994.1051 | medium | UNCLEAR | full_text_url_available |
| 20 | A Design Method to Improve End-of-Use Product Value Recovery for Circular Econom | 2019 | Journal of Mechanical Design | 10.1115/1.4041574 | medium | MIXED | full_text_url_available |
| 21 | "The technological innovation and Sustainable product manufacturing &amp; design | 2015 | International Design Journal | 10.21608/idj.2015.92612 | medium | UNCLEAR | full_text_url_available |
| 22 | Literature Review: 3D Print on Design Thinking in The Design Process | 2022 | Journal of Industrial Product Design Res | 10.17509/jipdrs.v1i1.47469 | medium | ON_TOPIC | full_text_url_available |
| 23 | Product family architecture design with predictive, data-driven product family d | 2015 | Research in Engineering Design | 10.1007/s00163-015-0201-4 | exclude | DRIFT | full_text_url_available |
| 24 | Spimes and speculative design: Sustainable product futures today | 2017 | Strategic Design Research Journal | 10.4013/sdrj.2017.101.02 | low | UNCLEAR | full_text_url_available |
| 25 | Routledge Handbook of Sustainable Product Design | 2018 | The Design Journal | 10.1080/14606925.2018.1467661 | high | ON_TOPIC | metadata_only |
| 26 | HOW CAN INFORMATION AND COMMUNICATIONS TECHNOLOGY SUPPORT THE LINK BETWEEN CIRCU | 2020 | Proceedings of the Design Society: DESIG | 10.1017/dsd.2020.299 | medium | MIXED | full_text_url_available |
| 27 | Design for Product Care—Development of Design Strategies and a Toolkit for Susta | 2021 | Journal of Sustainability Research | 10.20900/jsr20210013 | low | UNCLEAR | full_text_url_available |
| 28 | Identification of the optimal original design configuration, adapted design conf | 2025 | Journal of Engineering Design | 10.1080/09544828.2025.2518908 | low | UNCLEAR | metadata_only |
| 29 | A Study on the Senior Men’s Hair Care Product-Service Design Utilizing Product-S | 2022 | Korea Institute of Design Research Socie | 10.46248/kidrs.2022.1.59 | medium | ON_TOPIC | metadata_only |
| 30 | Cultural Design in Relation to Consumer Product Design | 2024 | International Design Journal | 10.21608/idj.2024.381120 | high | ON_TOPIC | metadata_only |
| 31 | A framework for total quality product in life cycle assessment (TQLCA) | 2025 | Research in Engineering Design | 10.1007/s00163-025-00457-x | low | ON_TOPIC | full_text_url_available |
| 32 | Design heuristics set for X: A design aid for assistive product concept generati | 2018 | Design Studies | 10.1016/j.destud.2018.04.003 | low | UNCLEAR | metadata_only |
| 33 | PRODUCT CIRCULARITY INDICATORS: WHAT CONTRIBUTIONS IN DESIGNING FOR A CIRCULAR E | 2020 | Proceedings of the Design Society: DESIG | 10.1017/dsd.2020.76 | high | ON_TOPIC | full_text_url_available |
| 34 | Avoid Service Design Trap by Guiding Product/Service System Design with Product- | 2022 | Proceedings of the Design Society | 10.1017/pds.2022.198 | high | ON_TOPIC | full_text_url_available |
| 35 | User-Centered Caring Design for Amblyopic Children to Achieve Life Equality and  | 2024 | Journal of Design Service and Social Inn | 10.59528/ms.jdssi2024.0820a19 | low | UNCLEAR | full_text_url_available |
| 36 | A BP Neural Network Product Design Optimization Model Based on Emotional Design  | 2024 | Applied Sciences | 10.3390/app14146225 | high | ON_TOPIC | full_text_url_available |
| 37 | Development of Domain Knowledge-Based Design-Supporting Tool for Product/System  | 2017 | Journal of Integrated Design Research | 10.21195/jidr.2017.16.3.011 | low | UNCLEAR | full_text_url_available |
| 38 | Integrating User Experience in Practices of Human-Centered Design Process in Pro | 2023 | International Design Journal | 10.21608/idj.2023.380528 | high | ON_TOPIC | full_text_url_available |
| 39 | Development Strategy of Cultural and Creative Product Design for Generation Z Co | 2024 | Tourism Management and Technology Econom | 10.23977/tmte.2024.070101 | high | ON_TOPIC | full_text_url_available |
| 40 | Analysis of product design characteristics for remanufacturing using Fuzzy AHP a | 2017 | Journal of Engineering Design | 10.1080/09544828.2017.1316014 | high | ON_TOPIC | metadata_only |
| 41 | Data-driven smart product design, smart service design, and smart product-servic | 2026 | Advanced Engineering Informatics | 10.1016/j.aei.2026.104534 | high | ON_TOPIC | full_text_url_available |
| 42 | Scalable product platform design based on design structure matrix and axiomatic  | 2015 | International Journal of Product Develop | 10.1504/ijpd.2015.068962 | low | ON_TOPIC | metadata_only |
| 43 | Research on Product Design Education Methodology Using UX Design Process | 2025 | Journal of Cultural Product &amp; Design | 10.18555/kicpd.2025.81.024 | high | ON_TOPIC | metadata_only |
| 44 | A Study of Notebook Design Based on Universal Design | 2020 | Journal of Cultural Product &amp; Design | 10.18555/kicpd.2020.60.23 | low | UNCLEAR | metadata_only |
| 45 | a Design Management Methodology Through Design Thinking for Developing Smart Pro | 2022 | Journal of Design Sciences and Applied A | 10.21608/jdsaa.2022.127800.116 | low | UNCLEAR | full_text_url_available |
| 46 | Circular product design strategies in the apparel industry: toward the circular  | 2024 | Discover Sustainability | 10.1007/s43621-024-00654-z | high | ON_TOPIC | full_text_url_available |
| 47 | Sustainable Design: Circular Economy in Fashion and Textiles | 2017 | The Design Journal | 10.1080/14606925.2017.1352713 | medium | ON_TOPIC | full_text_url_available |
| 48 | Sustainable Product Design Enabling Circular Economy | 2025 | MTZ worldwide | 10.1007/s38313-025-2131-5 | high | ON_TOPIC | full_text_url_available |
| 49 | Re-Envisioning Material Circulation and Designing Process in Upcycling Design Pr | 2018 | Archives of Design Research | 10.15187/adr.2018.11.31.4.5 | medium | ON_TOPIC | full_text_url_available |
| 50 | Product life-cycle cost estimation: a focus on the multi-generation manufacturin | 2015 | Research in Engineering Design | 10.1007/s00163-015-0196-x | low | UNCLEAR | full_text_url_available |
| 51 | A Consideration Study on Functionalism of the Perspective Economy and Culture, a | 2020 | Journal of Cultural Product &amp; Design | 10.18555/kicpd.2020.60.18 | high | ON_TOPIC | metadata_only |
| 52 | Presenting a Consolidated Model of Bionic Product Design Engineering and Systems | 2018 | International Academic Journal of Scienc | 10.9756/iajse/v5i1/1810030 | high | ON_TOPIC | metadata_only |
| 53 | Circular Material Library. An Innovative Tool to Design Circular Economy | 2017 | The Design Journal | 10.1080/14606925.2017.1352685 | medium | UNCLEAR | full_text_url_available |
| 54 | Design Research as competitive advantage in product design | 2021 | International Design Journal | 10.21608/idj.2021.132963 | high | ON_TOPIC | full_text_url_available |
| 55 | Resilient Product Design: Effective Product Development for the Circular Economy | 2025 | Swiss Journal of Business | 10.5771/2944-3741-2025-3-328 | high | ON_TOPIC | full_text_url_available |
| 56 | Circular economy product-service system design: A systematic literature review | 2026 | Procedia CIRP | 10.1016/j.procir.2026.05.319 | medium | ON_TOPIC | full_text_url_available |
| 57 | Smart design engineering: leveraging product design and development to exploit t | 2020 | Design Science | 10.1017/dsj.2020.24 | high | ON_TOPIC | full_text_url_available |
| 58 | Integrating Repair into Product Design Education: Insights on Repair, Design and | 2021 | Sustainability | 10.3390/su131810067 | high | ON_TOPIC | full_text_url_available |
| 59 | IMPACT OF MATERIAL SELECTION ON CONSUMER
      ELECTRONIC PRODUCT DESIGN | 2018 | i-manager's Journal on Material Science | 10.26634/jms.6.2.14330 | high | ON_TOPIC | metadata_only |

---

## 9. OpenAlex Results (Post Topic-Filter)

| # | Title | Year | Journal | DOI | Relevance | Direction | FT |
|---|-------|------|---------|-----|-----------|-----------|----|
| 60 | Product design and business model strategies for a circular economy | 2016 | Journal of Industrial and Production Eng | 10.1080/21681015.2016.1172124 | high | MIXED | full_text_url_available |
| 61 | The Circular Economy: An Interdisciplinary Exploration of the Concept and Applic | 2015 | Journal of Business Ethics | 10.1007/s10551-015-2693-2 | low | UNCLEAR | full_text_url_available |
| 62 | Characterising the Digital Twin: A systematic literature review | 2020 | CIRP journal of manufacturing science an | 10.1016/j.cirpj.2020.02.002 | low | UNCLEAR | full_text_url_available |
| 63 | Barriers to the Circular Economy: Evidence From the European Union (EU) | 2018 | Ecological Economics | 10.1016/j.ecolecon.2018.04.028 | low | UNCLEAR | full_text_url_available |
| 64 | Beyond Mechanical Recycling: Giving New Life to Plastic Waste | 2020 | Angewandte Chemie International Edition | 10.1002/anie.201915651 | low | UNCLEAR | full_text_url_available |
| 65 | Designing the Business Models for Circular Economy—Towards the Conceptual Framew | 2016 | Sustainability | 10.3390/su8010043 | low | UNCLEAR | full_text_url_available |
| 66 | Sustainable supply chain management and the transition towards a circular econom | 2015 | Omega | 10.1016/j.omega.2015.05.015 | low | UNCLEAR | full_text_url_available |
| 67 | The Emergence of Circular Economy: A New Framing Around Prolonging Resource Prod | 2017 | Journal of Industrial Ecology | 10.1111/jiec.12603 | low | DRIFT | full_text_url_available |
| 68 | Implementation of Circular Economy Business Models by Small and Medium-Sized Ent | 2016 | Sustainability | 10.3390/su8111212 | low | UNCLEAR | full_text_url_available |
| 69 | How Circular is the Global Economy?: An Assessment of Material Flows, Waste Prod | 2015 | Journal of Industrial Ecology | 10.1111/jiec.12244 | low | UNCLEAR | full_text_url_available |

**Note**: 15 OpenAlex records were excluded by the post-fetch topic filter (no design anchor terms in title/abstract, or medical/chemistry journal).

---

## 10. Semantic Scholar Results

| # | Title | Year | Journal | DOI | Relevance | Direction | FT |
|---|-------|------|---------|-----|-----------|-----------|----|
| — | No Semantic Scholar results (API rate-limited or empty) | — | — | — | — | — | — |

---

## 11. Decision

**ADJUST_QUERY_FIRST**

**Reason**: Final pool (46) below 50 minimum but above 40

### Criteria Check Detail

| Criterion | Value | Threshold | Pass |
|-----------|-------|-----------|------|
| Sample data = 0 | 0 | = 0 | ✓ |
| Year range | 2015–2026 | 2015–2026 | ✓ |
| Final pool ≥ 50 | 46 | ≥ 50 | ✗ |
| H+M ≥ 50 | 46 | ≥ 50 | ✗ |
| AI reading pool ≥ 30 | 46 | ≥ 30 | ✓ |
| Drift rate ≤ 20% | 2.9% | ≤ 20% | ✓ |
| Crossref precision ≥ 80% | 76.3% | ≥ 80% | ✗ |
| OpenAlex precision ≥ 30% | 10.0% | ≥ 30% | ✗ |

### Next Actions

1. Adjust query strategy to address the issues identified above.
2. Consider: further narrowing of keyword groups, additional exclusion terms, or different source weighting.
3. Re-run 100-record trial after adjustments.

---

*Generated by Design Review Workflow v0.4.8 — 100-Record Trial Runner*
*Real API calls to OpenAlex, Crossref, and Semantic Scholar on 2026-06-28 15:18:01*
*Preset: F:\BaiduNetdiskWorkspace\08、项目开发\文献综述工作流\Design_Review_Workflow\config\presets\sustainable_industrial_design.yaml*
