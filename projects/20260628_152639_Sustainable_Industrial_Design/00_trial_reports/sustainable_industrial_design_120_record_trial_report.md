# Sustainable Industrial Design — 120 Record Trial Report

**Date**: 2026-06-28 15:34:32
**Project**: `20260628_152639_Sustainable_Industrial_Design`
**Version**: v0.4.9 — Crossref-Dominant
**Topic**: 工业设计视角下的可持续设计
**Review Type**: Scoping Review | **Language**: Bilingual (CN/EN)

---

## 1. Executive Summary

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Decision | **ADJUST_QUERY_FIRST** | — | — |
| Final candidate pool | 53 | ≥ 50 | ✓ |
| AI reading pool | 50 | ≥ 45 | ✓ |
| Borderline pool | 46 | ≥ 10 (if AI<50) | ✓ |
| H+M relevance | 53 | ≥ 50 | ✓ |
| Drift rate | 2.3% | ≤ 15% | ✓ |
| Sample data | 0 | = 0 | ✓ |
| Crossref precision | 77.4% | — | — |
| OpenAlex precision | 66.7% | — | — |

---

## 2. Retrieval Summary

| Metric | Value |
|--------|-------|
| Crossref returned | **85** |
| OpenAlex returned | **15** (passed: 3, manual: 0, excluded: 12) |
| Semantic Scholar returned | **0** |
| API failures | 0 |
| Total before dedup | **88** |
| Duplicates removed | 1 |
| Strict exclusion filtered | 0 |
| Final after all filters | **87** |
| Sample data count | **0** (all real) |

### Query Strategy

**Logic**: (Group A: Industrial/Product Design) AND (Group B: Sustainable Design OR Group C: Circular Design)

**OpenAlex**: `("industrial design" OR "product design" OR "eco-design" OR "ecodesign" OR "design for sustainability" OR "design engineering") AND ("sustainable design" OR "life cycle assessment"...`
**Crossref**: OR-based, relevance-sorted, 85 results
**S2**: Phrase-based, 20 results (optional)

---

## 3. Relevance Summary

| Metric | Value |
|--------|-------|
| **High** | 35 (40.2%) |
| **Medium** | 18 (20.7%) |
| **Low** | 32 (36.8%) |
| **Exclude** | 2 (2.3%) |
| **High + Medium** | **53** (60.9%) |
| **Final candidate pool** | **53** |
| **AI reading pool** | **50** |
| **Borderline candidate pool** | **46** |

---

## 4. Source Quality Assessment

| Source | Total | ON_TOPIC | DRIFT | UNCLEAR | Precision | Recommendation |
|--------|-------|----------|-------|---------|-----------|----------------|
| **Crossref** | 84 | 56 | 2 | 17 | **77.4%** | Primary source — good precision |
| **OpenAlex** | 3 | 0 | 0 | 1 | **66.7%** | Supplementary |
| **Semantic Scholar** | 0 | 0 | 0 | 0 | — | No data — API key needed |

---

## 5. Direction Drift

| Category | Count | Percentage |
|----------|-------|------------|
| **ON_TOPIC** | **56** | 64.4% |
| MIXED | 11 | 12.6% |
| DRIFT | **2** | **2.3%** |
| UNCLEAR | 18 | 20.7% |
| **Drift rate** | **2.3%** | Threshold: ≤ 15% |

### Drift by Sub-Category

| Sub-Category | Count | Description |
|--------------|-------|-------------|
| Architecture / Urban drift | 6 | Building, construction, urban planning |
| Medical / Nutrition drift | 2 | Clinical, patient, food, disease |
| Business / Management CE drift | 9 | Supply chain, business models, consumer behaviour |
| Pure Materials / Engineering drift | 2 | Battery, catalysis, agriculture, water |

---

## 6. Full-Text Acquisition (Legal OA Only)

| Metric | Value |
|--------|-------|
| Full text downloaded | 0 |
| Full text URL available (OA) | **65** |
| Abstract only | 0 |
| Metadata only | 22 |
| Inaccessible full text | 0 |

---

## 7. Top 50 Candidate Records

| # | Title | Year | Journal | Source | DOI | Relevance | Theme | FT | Direction | Reason |
|---|-------|------|---------|--------|-----|-----------|-------|----|-----------|--------|
| 1 | Circular Product Design. A Multiple Loops Life Cycle Design Approach f | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.135 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 2 | Design for environmentally sustainable furniture systems – the knowled | 2023 | The Design Journal | Crossref | 10.1080/14606925.2023.217 | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 3 | Metal Product Design Strategy According to the Principles of Circular  | 2024 | Journal of Design Sciences and | Crossref | 10.21608/jdsaa.2023.22247 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 4 | EXAMINING THE ROLE AND FUTURE POTENTIAL OF DESIGN FOR DISASSEMBLY METH | 2023 | Proceedings of the Design Soci | Crossref | 10.1017/pds.2023.174 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 5 | The impact of Eco-Design strategies in improving Industrial Product Li | 2024 | International Design Journal | Crossref | 10.21608/idj.2024.329320 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 6 | Product Eco-Design in the Era of the Circular Economy | 2024 | Sustainability | Crossref | 10.3390/su17010213 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 7 | Product Design and Consumer Behaviour in a Circular Economy | 2018 | Sustainability | Crossref | 10.3390/su10103704 | high | Unclassified | full_text_url_available | MIXED | Core — high relevance to sustainable industrial de |
| 8 | Evolution of design for sustainability: From product design to design  | 2016 | Design Studies | Crossref | 10.1016/j.destud.2016.09. | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 9 | From an Ecodesign Guide to a Sustainable Design Guide : Complementing  | 2017 | Archives of Design Research | Crossref | 10.15187/adr.2017.05.30.2 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 10 | Makigami in the Product Development Process – Using a Lean Methodology | 2023 | Industry 4.0 Science | Crossref | 10.30844/i4se.23.1.64 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 11 | Collaborative Circular Design. Incorporating Life Cycle Thinking into  | 2019 | The Design Journal | Crossref | 10.1080/14606925.2019.159 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 12 | Methodology of Eco-Design and Software Development for Sustainable Pro | 2024 | Sustainability | Crossref | 10.3390/su16072626 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 13 | A Design Method to Improve End-of-Use Product Value Recovery for Circu | 2019 | Journal of Mechanical Design | Crossref | 10.1115/1.4041574 | high | Unclassified | full_text_url_available | MIXED | Core — high relevance to sustainable industrial de |
| 14 | Routledge Handbook of Sustainable Product Design | 2018 | The Design Journal | Crossref | 10.1080/14606925.2018.146 | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 15 | A Study on the Senior Men’s Hair Care Product-Service Design Utilizing | 2022 | Korea Institute of Design Rese | Crossref | 10.46248/kidrs.2022.1.59 | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 16 | PRODUCT CIRCULARITY INDICATORS: WHAT CONTRIBUTIONS IN DESIGNING FOR A  | 2020 | Proceedings of the Design Soci | Crossref | 10.1017/dsd.2020.76 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 17 | Avoid Service Design Trap by Guiding Product/Service System Design wit | 2022 | Proceedings of the Design Soci | Crossref | 10.1017/pds.2022.198 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 18 | A BP Neural Network Product Design Optimization Model Based on Emotion | 2024 | Applied Sciences | Crossref | 10.3390/app14146225 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 19 | Data-driven smart product design, smart service design, and smart prod | 2026 | Advanced Engineering Informati | Crossref | 10.1016/j.aei.2026.104534 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 20 | Sustainable Product Design Enabling Circular Economy | 2025 | MTZ worldwide | Crossref | 10.1007/s38313-025-2131-5 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 21 | Circular product design strategies in the apparel industry: toward the | 2024 | Discover Sustainability | Crossref | 10.1007/s43621-024-00654- | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 22 | Circular economy product-service system design: A systematic literatur | 2026 | Procedia CIRP | Crossref | 10.1016/j.procir.2026.05. | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 23 | Integrating Repair into Product Design Education: Insights on Repair,  | 2021 | Sustainability | Crossref | 10.3390/su131810067 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 24 | Life cycle assessment and eco-design of smart textiles: The importance | 2015 | Materials &amp; Design | Crossref | 10.1016/j.matdes.2015.06. | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 25 | Low-carbon product design for product life cycle | 2015 | Journal of Engineering Design | Crossref | 10.1080/09544828.2015.105 | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 26 | Sustainable product design through fire themes: A case study of concep | 2022 | International Journal of Susta | Crossref | 10.1504/ijsdes.2022.10046 | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 27 | Research associated with fusion and acceptance of Eco-Transformers des | 2015 | Journal of Digital Design | Crossref | 10.17280/jdd.2015.15.2.05 | high | Unclassified | full_text_url_available | MIXED | Core — high relevance to sustainable industrial de |
| 28 | AUTOMATED PRODUCT FUNCTIONALITY AND DESIGN OPTIMIZATION INSTANCING A P | 2020 | Proceedings of the Design Soci | Crossref | 10.1017/dsd.2020.323 | high | Unclassified | full_text_url_available | MIXED | Core — high relevance to sustainable industrial de |
| 29 | CIRCULAR PRODUCT DESIGN AS A TOOL FOR RISK REDUCTION IN CIRCULAR ECONO | 2026 | Agriculture Economics Review | Crossref | 10.66843/jsco7654 | high | Unclassified | metadata_only | MIXED | Core — high relevance to sustainable industrial de |
| 30 | Designing with bio-based plastics: guidance for circular product devel | 2026 | Journal of Engineering Design | Crossref | 10.1080/09544828.2026.268 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 31 | Sustainable Product Design Powered by Artificial Intelligence in Light | 2026 | Journal of Art, Design and Mus | Crossref | 10.55554/2785-9649.1090 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 32 | Product-Service System (PSS) design: Using Design Thinking and Busines | 2016 | Procedia CIRP | Crossref | 10.1016/j.procir.2016.03. | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 33 | Eco-design Design Strategy: Case Study Biomimicry Approach in  Design  | 2023 | Asian Journal of Environment & | Crossref | 10.9734/ajee/2023/v21i346 | high | Unclassified | full_text_url_available | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 34 | A CIRCULAR PRODUCT DESIGN TOOLKIT: METHODOLOGICAL BACKGROUND, BASIC PR | 2023 | Proceedings of the Design Soci | Crossref | 10.1017/pds.2023.7 | high | Unclassified | full_text_url_available | MIXED | Core — high relevance to sustainable industrial de |
| 35 | Sustainable product design through water themes: a case study of conce | 2020 | International Journal of Susta | Crossref | 10.1504/ijsdes.2020.11210 | high | Unclassified | metadata_only | ON_TOPIC | Core — high relevance to sustainable industrial de |
| 36 | Product sustainable design for carbon footprint during product life cy | 2021 | Journal of Engineering Design | Crossref | 10.1080/09544828.2021.192 | medium | Unclassified | metadata_only | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 37 | "The technological innovation and Sustainable product manufacturing &a | 2015 | International Design Journal | Crossref | 10.21608/idj.2015.92612 | medium | Unclassified | full_text_url_available | UNCLEAR | Supporting — relevant design+sustainability contex |
| 38 | Spimes and speculative design: Sustainable product futures today | 2017 | Strategic Design Research Jour | Crossref | 10.4013/sdrj.2017.101.02 | medium | Unclassified | full_text_url_available | UNCLEAR | Supporting — relevant design+sustainability contex |
| 39 | HOW CAN INFORMATION AND COMMUNICATIONS TECHNOLOGY SUPPORT THE LINK BET | 2020 | Proceedings of the Design Soci | Crossref | 10.1017/dsd.2020.299 | medium | Unclassified | full_text_url_available | MIXED | Supporting — relevant design+sustainability contex |
| 40 | A framework for total quality product in life cycle assessment (TQLCA) | 2025 | Research in Engineering Design | Crossref | 10.1007/s00163-025-00457- | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 41 | Development Strategy of Cultural and Creative Product Design for Gener | 2024 | Tourism Management and Technol | Crossref | 10.23977/tmte.2024.070101 | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 42 | Sustainable Design: Circular Economy in Fashion and Textiles | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.135 | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 43 | Re-Envisioning Material Circulation and Designing Process in Upcycling | 2018 | Archives of Design Research | Crossref | 10.15187/adr.2018.11.31.4 | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 44 | Presenting a Consolidated Model of Bionic Product Design Engineering a | 2018 | International Academic Journal | Crossref | 10.9756/iajse/v5i1/181003 | medium | Unclassified | metadata_only | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 45 | Circular Material Library. An Innovative Tool to Design Circular Econo | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.135 | medium | Unclassified | full_text_url_available | UNCLEAR | Supporting — relevant design+sustainability contex |
| 46 | Resilient Product Design: Effective Product Development for the Circul | 2025 | Swiss Journal of Business | Crossref | 10.5771/2944-3741-2025-3- | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 47 | IMPACT OF MATERIAL SELECTION ON CONSUMER
      ELECTRONIC PRODUCT DESI | 2018 | i-manager's Journal on Materia | Crossref | 10.26634/jms.6.2.14330 | medium | Unclassified | metadata_only | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 48 | Design issues concerning circular economy assessment methods at the pr | 2024 | Design Science | Crossref | 10.1017/dsj.2024.12 | medium | Unclassified | full_text_url_available | DRIFT | Supporting — relevant design+sustainability contex |
| 49 | The significance of product design in the circular economy: A sustaina | 2022 | Materials Today: Proceedings | Crossref | 10.1016/j.matpr.2022.04.1 | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |
| 50 | Computer-Aided Design and Engineering for Product Design and Manufactu | 2023 | Turkish Online Journal of Qual | Crossref | 10.52783/tojqi.v11i3.1000 | medium | Unclassified | full_text_url_available | ON_TOPIC | Supporting — relevant design+sustainability contex |

---

## 8. Borderline Records

| # | Title | Year | Journal | Reason | Manual Check |
|---|-------|------|---------|--------|--------------|
| 1 | OPPORTUNITIES FOR PRODUCT SERVICE SYSTEM DESIGN IN THE PROCESS OF TRAN | 2021 | Innovation in Woodworking Indu | Sustainability/circular context present but design signal we | Yes |
| 2 | Collaborative product design processes of industrial design and engine | 2016 | Design Studies | Design context present but sustainability signal weak | Yes |
| 3 | Product sustainable design for carbon footprint during product life cy | 2021 | Journal of Engineering Design | Sustainability/circular context present but design signal we | Yes |
| 4 | Concurrent Design Strategy in Product Design and Development | 2023 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 5 | A Design Management and Design Thinking Approach for Developing Smart  | 2021 | Journal of Design Studio | Design context present but sustainability signal weak | Yes |
| 6 | A methodology for Product redesign and design refresh | 2022 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 7 | Literature Review: 3D Print on Design Thinking in The Design Process | 2022 | Journal of Industrial Product  | Design context present but sustainability signal weak | Yes |
| 8 | "The technological innovation and Sustainable product manufacturing &a | 2015 | International Design Journal | Sustainability/circular context present but design signal we | Yes |
| 9 | Spimes and speculative design: Sustainable product futures today | 2017 | Strategic Design Research Jour | Sustainability/circular context present but design signal we | Yes |
| 10 | HOW CAN INFORMATION AND COMMUNICATIONS TECHNOLOGY SUPPORT THE LINK BET | 2020 | Proceedings of the Design Soci | Sustainability/circular context present but design signal we | Yes |
| 11 | Design for Product Care—Development of Design Strategies and a Toolkit | 2021 | Journal of Sustainability Rese | Sustainability/circular context present but design signal we | Yes |
| 12 | Identification of the optimal original design configuration, adapted d | 2025 | Journal of Engineering Design | Unclear direction but no off-topic keywords detected | Yes |
| 13 | Cultural Design in Relation to Consumer Product Design | 2024 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 14 | A framework for total quality product in life cycle assessment (TQLCA) | 2025 | Research in Engineering Design | Sustainability/circular context present but design signal we | Yes |
| 15 | Design heuristics set for X: A design aid for assistive product concep | 2018 | Design Studies | Unclear direction but no off-topic keywords detected | Yes |
| 16 | User-Centered Caring Design for Amblyopic Children to Achieve Life Equ | 2024 | Journal of Design Service and  | Unclear direction but no off-topic keywords detected | Yes |
| 17 | Development of Domain Knowledge-Based Design-Supporting Tool for Produ | 2017 | Journal of Integrated Design R | Unclear direction but no off-topic keywords detected | Yes |
| 18 | Integrating User Experience in Practices of Human-Centered Design Proc | 2023 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 19 | Development Strategy of Cultural and Creative Product Design for Gener | 2024 | Tourism Management and Technol | Design context present but sustainability signal weak | Yes |
| 20 | Analysis of product design characteristics for remanufacturing using F | 2017 | Journal of Engineering Design | Design context present but sustainability signal weak | Yes |
| 21 | Research on Product Design Education Methodology Using UX Design Proce | 2025 | Journal of Cultural Product &a | Design context present but sustainability signal weak | Yes |
| 22 | A Study of Notebook Design Based on Universal Design | 2020 | Journal of Cultural Product &a | Unclear direction but no off-topic keywords detected | Yes |
| 23 | a Design Management Methodology Through Design Thinking for Developing | 2022 | Journal of Design Sciences and | Unclear direction but no off-topic keywords detected | Yes |
| 24 | Sustainable Design: Circular Economy in Fashion and Textiles | 2017 | The Design Journal | Sustainability/circular context present but design signal we | Yes |
| 25 | Product life-cycle cost estimation: a focus on the multi-generation ma | 2015 | Research in Engineering Design | Unclear direction but no off-topic keywords detected | Yes |
| 26 | Re-Envisioning Material Circulation and Designing Process in Upcycling | 2018 | Archives of Design Research | Sustainability/circular context present but design signal we | Yes |
| 27 | A Consideration Study on Functionalism of the Perspective Economy and  | 2020 | Journal of Cultural Product &a | Design context present but sustainability signal weak | Yes |
| 28 | Presenting a Consolidated Model of Bionic Product Design Engineering a | 2018 | International Academic Journal | Design context present but sustainability signal weak | Yes |
| 29 | Circular Material Library. An Innovative Tool to Design Circular Econo | 2017 | The Design Journal | Sustainability/circular context present but design signal we | Yes |
| 30 | Design Research as competitive advantage in product design | 2021 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 31 | Smart design engineering: leveraging product design and development to | 2020 | Design Science | Design context present but sustainability signal weak | Yes |
| 32 | IMPACT OF MATERIAL SELECTION ON CONSUMER
      ELECTRONIC PRODUCT DESI | 2018 | i-manager's Journal on Materia | Design context present but sustainability signal weak | Yes |
| 33 | Design issues concerning circular economy assessment methods at the pr | 2024 | Design Science | Sustainability/circular context present but design signal we | Yes |
| 34 | Computer-Aided Design and Engineering for Product Design and Manufactu | 2023 | Turkish Online Journal of Qual | Design context present but sustainability signal weak | Yes |
| 35 | The green light of circular economy in e-labeling for sustainable prod | 2026 | Environmental Research and Tec | Sustainability/circular context present but design signal we | Yes |
| 36 | The Utilization of Generative Design to Ideate Industrial Design Produ | 2022 | Journal of Design Sciences and | Design context present but sustainability signal weak | Yes |
| 37 | Sustainable Design Futures: An open design vision for the circular eco | 2017 | The Design Journal | Sustainability/circular context present but design signal we | Yes |
| 38 | A Study on Capstone Design Subjects Using Creative Problem Solving Mod | 2020 | Journal of Cultural Product &a | Design context present but sustainability signal weak | Yes |
| 39 | Sustainable design synthesis for product environmental footprints | 2016 | Design Studies | Sustainability/circular context present but design signal we | Yes |
| 40 | Chemical Recycling of Polyolefins Waste Materials Using Supercritical  | 2022 | Polymers | Unclear direction but no off-topic keywords detected | Yes |
| 41 | A Proposed Model of the Industrial Product Design Process Based on the | 2025 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 42 | Felicitous Design Concept. Harmonising marketing and design on product | 2019 | The Design Journal | Unclear direction but no off-topic keywords detected | Yes |
| 43 | Transition design and its role in developing living design products du | 2020 | International Design Journal | Design context present but sustainability signal weak | Yes |
| 44 | CEF-DPP: A Circular Economy Framework Integrating Digital Product Pass | 2025 | Circular Economy and Sustainab | Sustainability/circular context present but design signal we | Yes |
| 45 | Designing the Business Models for Circular Economy—Towards the Concept | 2016 | Sustainability | Sustainability/circular context present but design signal we | Yes |
| 46 | A Survey on Digital Twin: Definitions, Characteristics, Applications,  | 2019 | IEEE Access | Sustainability/circular context present but design signal we | Yes |

---

## 9. Crossref Results (All)

| # | Title | Year | Journal | Source | DOI | Relevance | Direction | FT |
|---|-------|------|---------|--------|-----|-----------|-----------|----|
| 1 | Circular Product Design. A Multiple Loops Life Cycle Design Approach for the Cir | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.1352686 | high | ON_TOPIC | full_text_url_available |
| 2 | Design for environmentally sustainable furniture systems – the knowledge and kno | 2023 | The Design Journal | Crossref | 10.1080/14606925.2023.2178717 | high | ON_TOPIC | metadata_only |
| 3 | OPPORTUNITIES FOR PRODUCT SERVICE SYSTEM DESIGN IN THE PROCESS OF TRANSITION TO  | 2021 | Innovation in Woodworking Industry and E | Crossref | 10.66211/inno.2021.1.335 | low | UNCLEAR | full_text_url_available |
| 4 | Collaborative product design processes of industrial design and engineering desi | 2016 | Design Studies | Crossref | 10.1016/j.destud.2016.06.003 | low | ON_TOPIC | full_text_url_available |
| 5 | Metal Product Design Strategy According to the Principles of Circular Economy | 2024 | Journal of Design Sciences and Applied A | Crossref | 10.21608/jdsaa.2023.222472.134 | high | ON_TOPIC | full_text_url_available |
| 6 | EXAMINING THE ROLE AND FUTURE POTENTIAL OF DESIGN FOR DISASSEMBLY METHODS TO SUP | 2023 | Proceedings of the Design Society | Crossref | 10.1017/pds.2023.174 | high | ON_TOPIC | full_text_url_available |
| 7 | The impact of Eco-Design strategies in improving Industrial Product Lifecycle | 2024 | International Design Journal | Crossref | 10.21608/idj.2024.329320 | high | ON_TOPIC | full_text_url_available |
| 8 | Product Eco-Design in the Era of the Circular Economy | 2024 | Sustainability | Crossref | 10.3390/su17010213 | high | ON_TOPIC | full_text_url_available |
| 9 | Product Design and Consumer Behaviour in a Circular Economy | 2018 | Sustainability | Crossref | 10.3390/su10103704 | high | MIXED | full_text_url_available |
| 10 | Evolution of design for sustainability: From product design to design for system | 2016 | Design Studies | Crossref | 10.1016/j.destud.2016.09.002 | high | ON_TOPIC | full_text_url_available |
| 11 | Product sustainable design for carbon footprint during product life cycle | 2021 | Journal of Engineering Design | Crossref | 10.1080/09544828.2021.1921130 | medium | ON_TOPIC | metadata_only |
| 12 | From an Ecodesign Guide to a Sustainable Design Guide : Complementing Social Asp | 2017 | Archives of Design Research | Crossref | 10.15187/adr.2017.05.30.2.47 | high | ON_TOPIC | full_text_url_available |
| 13 | Makigami in the Product Development Process – Using a Lean Methodology to Integr | 2023 | Industry 4.0 Science | Crossref | 10.30844/i4se.23.1.64 | high | ON_TOPIC | full_text_url_available |
| 14 | Collaborative Circular Design. Incorporating Life Cycle Thinking into an Interdi | 2019 | The Design Journal | Crossref | 10.1080/14606925.2019.1595416 | high | ON_TOPIC | full_text_url_available |
| 15 | Concurrent Design Strategy in Product Design and Development | 2023 | International Design Journal | Crossref | 10.21608/idj.2023.227991.1088 | low | ON_TOPIC | full_text_url_available |
| 16 | Methodology of Eco-Design and Software Development for Sustainable Product Desig | 2024 | Sustainability | Crossref | 10.3390/su16072626 | high | ON_TOPIC | full_text_url_available |
| 17 | A Design Management and Design Thinking Approach for Developing Smart Product Se | 2021 | Journal of Design Studio | Crossref | 10.46474/jds.933488 | low | ON_TOPIC | full_text_url_available |
| 18 | EXTENDING PRODUCT FAMILY DESIGN METHODS TO PRODUCT-SERVICE-SYSTEM FAMILY DESIGN | 2021 | Proceedings of the Design Society | Crossref | 10.1017/pds.2021.417 | exclude | MIXED | full_text_url_available |
| 19 | A methodology for Product redesign and design refresh | 2022 | International Design Journal | Crossref | 10.21608/idj.2023.149994.1051 | low | UNCLEAR | full_text_url_available |
| 20 | A Design Method to Improve End-of-Use Product Value Recovery for Circular Econom | 2019 | Journal of Mechanical Design | Crossref | 10.1115/1.4041574 | high | MIXED | full_text_url_available |
| 21 | Literature Review: 3D Print on Design Thinking in The Design Process | 2022 | Journal of Industrial Product Design Res | Crossref | 10.17509/jipdrs.v1i1.47469 | low | ON_TOPIC | full_text_url_available |
| 22 | "The technological innovation and Sustainable product manufacturing &amp; design | 2015 | International Design Journal | Crossref | 10.21608/idj.2015.92612 | medium | UNCLEAR | full_text_url_available |
| 23 | Product family architecture design with predictive, data-driven product family d | 2015 | Research in Engineering Design | Crossref | 10.1007/s00163-015-0201-4 | exclude | DRIFT | full_text_url_available |
| 24 | Spimes and speculative design: Sustainable product futures today | 2017 | Strategic Design Research Journal | Crossref | 10.4013/sdrj.2017.101.02 | medium | UNCLEAR | full_text_url_available |
| 25 | Routledge Handbook of Sustainable Product Design | 2018 | The Design Journal | Crossref | 10.1080/14606925.2018.1467661 | high | ON_TOPIC | metadata_only |
| 26 | HOW CAN INFORMATION AND COMMUNICATIONS TECHNOLOGY SUPPORT THE LINK BETWEEN CIRCU | 2020 | Proceedings of the Design Society: DESIG | Crossref | 10.1017/dsd.2020.299 | medium | MIXED | full_text_url_available |
| 27 | Design for Product Care—Development of Design Strategies and a Toolkit for Susta | 2021 | Journal of Sustainability Research | Crossref | 10.20900/jsr20210013 | low | UNCLEAR | full_text_url_available |
| 28 | Identification of the optimal original design configuration, adapted design conf | 2025 | Journal of Engineering Design | Crossref | 10.1080/09544828.2025.2518908 | low | UNCLEAR | metadata_only |
| 29 | A Study on the Senior Men’s Hair Care Product-Service Design Utilizing Product-S | 2022 | Korea Institute of Design Research Socie | Crossref | 10.46248/kidrs.2022.1.59 | high | ON_TOPIC | metadata_only |
| 30 | Cultural Design in Relation to Consumer Product Design | 2024 | International Design Journal | Crossref | 10.21608/idj.2024.381120 | low | ON_TOPIC | metadata_only |
| 31 | A framework for total quality product in life cycle assessment (TQLCA) | 2025 | Research in Engineering Design | Crossref | 10.1007/s00163-025-00457-x | medium | ON_TOPIC | full_text_url_available |
| 32 | Design heuristics set for X: A design aid for assistive product concept generati | 2018 | Design Studies | Crossref | 10.1016/j.destud.2018.04.003 | low | UNCLEAR | metadata_only |
| 33 | PRODUCT CIRCULARITY INDICATORS: WHAT CONTRIBUTIONS IN DESIGNING FOR A CIRCULAR E | 2020 | Proceedings of the Design Society: DESIG | Crossref | 10.1017/dsd.2020.76 | high | ON_TOPIC | full_text_url_available |
| 34 | Avoid Service Design Trap by Guiding Product/Service System Design with Product- | 2022 | Proceedings of the Design Society | Crossref | 10.1017/pds.2022.198 | high | ON_TOPIC | full_text_url_available |
| 35 | User-Centered Caring Design for Amblyopic Children to Achieve Life Equality and  | 2024 | Journal of Design Service and Social Inn | Crossref | 10.59528/ms.jdssi2024.0820a19 | low | UNCLEAR | full_text_url_available |
| 36 | A BP Neural Network Product Design Optimization Model Based on Emotional Design  | 2024 | Applied Sciences | Crossref | 10.3390/app14146225 | high | ON_TOPIC | full_text_url_available |
| 37 | Development of Domain Knowledge-Based Design-Supporting Tool for Product/System  | 2017 | Journal of Integrated Design Research | Crossref | 10.21195/jidr.2017.16.3.011 | low | UNCLEAR | full_text_url_available |
| 38 | Integrating User Experience in Practices of Human-Centered Design Process in Pro | 2023 | International Design Journal | Crossref | 10.21608/idj.2023.380528 | low | ON_TOPIC | full_text_url_available |
| 39 | Development Strategy of Cultural and Creative Product Design for Generation Z Co | 2024 | Tourism Management and Technology Econom | Crossref | 10.23977/tmte.2024.070101 | medium | ON_TOPIC | full_text_url_available |
| 40 | Analysis of product design characteristics for remanufacturing using Fuzzy AHP a | 2017 | Journal of Engineering Design | Crossref | 10.1080/09544828.2017.1316014 | low | ON_TOPIC | metadata_only |
| 41 | Data-driven smart product design, smart service design, and smart product-servic | 2026 | Advanced Engineering Informatics | Crossref | 10.1016/j.aei.2026.104534 | high | ON_TOPIC | full_text_url_available |
| 42 | Scalable product platform design based on design structure matrix and axiomatic  | 2015 | International Journal of Product Develop | Crossref | 10.1504/ijpd.2015.068962 | low | ON_TOPIC | metadata_only |
| 43 | Research on Product Design Education Methodology Using UX Design Process | 2025 | Journal of Cultural Product &amp; Design | Crossref | 10.18555/kicpd.2025.81.024 | low | ON_TOPIC | metadata_only |
| 44 | A Study of Notebook Design Based on Universal Design | 2020 | Journal of Cultural Product &amp; Design | Crossref | 10.18555/kicpd.2020.60.23 | low | UNCLEAR | metadata_only |
| 45 | a Design Management Methodology Through Design Thinking for Developing Smart Pro | 2022 | Journal of Design Sciences and Applied A | Crossref | 10.21608/jdsaa.2022.127800.116 | low | UNCLEAR | full_text_url_available |
| 46 | Sustainable Design: Circular Economy in Fashion and Textiles | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.1352713 | medium | ON_TOPIC | full_text_url_available |
| 47 | Sustainable Product Design Enabling Circular Economy | 2025 | MTZ worldwide | Crossref | 10.1007/s38313-025-2131-5 | high | ON_TOPIC | full_text_url_available |
| 48 | Product life-cycle cost estimation: a focus on the multi-generation manufacturin | 2015 | Research in Engineering Design | Crossref | 10.1007/s00163-015-0196-x | low | UNCLEAR | full_text_url_available |
| 49 | Re-Envisioning Material Circulation and Designing Process in Upcycling Design Pr | 2018 | Archives of Design Research | Crossref | 10.15187/adr.2018.11.31.4.5 | medium | ON_TOPIC | full_text_url_available |
| 50 | A Consideration Study on Functionalism of the Perspective Economy and Culture, a | 2020 | Journal of Cultural Product &amp; Design | Crossref | 10.18555/kicpd.2020.60.18 | low | ON_TOPIC | metadata_only |
| 51 | Presenting a Consolidated Model of Bionic Product Design Engineering and Systems | 2018 | International Academic Journal of Scienc | Crossref | 10.9756/iajse/v5i1/1810030 | medium | ON_TOPIC | metadata_only |
| 52 | Circular product design strategies in the apparel industry: toward the circular  | 2024 | Discover Sustainability | Crossref | 10.1007/s43621-024-00654-z | high | ON_TOPIC | full_text_url_available |
| 53 | Circular Material Library. An Innovative Tool to Design Circular Economy | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.1352685 | medium | UNCLEAR | full_text_url_available |
| 54 | Design Research as competitive advantage in product design | 2021 | International Design Journal | Crossref | 10.21608/idj.2021.132963 | low | ON_TOPIC | full_text_url_available |
| 55 | Resilient Product Design: Effective Product Development for the Circular Economy | 2025 | Swiss Journal of Business | Crossref | 10.5771/2944-3741-2025-3-328 | medium | ON_TOPIC | full_text_url_available |
| 56 | Circular economy product-service system design: A systematic literature review | 2026 | Procedia CIRP | Crossref | 10.1016/j.procir.2026.05.319 | high | ON_TOPIC | full_text_url_available |
| 57 | Smart design engineering: leveraging product design and development to exploit t | 2020 | Design Science | Crossref | 10.1017/dsj.2020.24 | low | MIXED | full_text_url_available |
| 58 | Integrating Repair into Product Design Education: Insights on Repair, Design and | 2021 | Sustainability | Crossref | 10.3390/su131810067 | high | ON_TOPIC | full_text_url_available |
| 59 | IMPACT OF MATERIAL SELECTION ON CONSUMER
      ELECTRONIC PRODUCT DESIGN | 2018 | i-manager's Journal on Material Science | Crossref | 10.26634/jms.6.2.14330 | medium | ON_TOPIC | metadata_only |
| 60 | Design issues concerning circular economy assessment methods at the product leve | 2024 | Design Science | Crossref | 10.1017/dsj.2024.12 | medium | DRIFT | full_text_url_available |
| 61 | Life cycle assessment and eco-design of smart textiles: The importance of materi | 2015 | Materials &amp; Design | Crossref | 10.1016/j.matdes.2015.06.129 | high | ON_TOPIC | metadata_only |
| 62 | The significance of product design in the circular economy: A sustainable approa | 2022 | Materials Today: Proceedings | Crossref | 10.1016/j.matpr.2022.04.105 | medium | ON_TOPIC | full_text_url_available |
| 63 | Low-carbon product design for product life cycle | 2015 | Journal of Engineering Design | Crossref | 10.1080/09544828.2015.1053437 | high | ON_TOPIC | metadata_only |
| 64 | Sustainable product design through fire themes: A case study of concepts of the  | 2022 | International Journal of Sustainable Des | Crossref | 10.1504/ijsdes.2022.10046947 | high | ON_TOPIC | metadata_only |
| 65 | Computer-Aided Design and Engineering for Product Design and Manufacturing | 2023 | Turkish Online Journal of Qualitative In | Crossref | 10.52783/tojqi.v11i3.10003 | medium | ON_TOPIC | full_text_url_available |
| 66 | Research associated with fusion and acceptance of Eco-Transformers design that i | 2015 | Journal of Digital Design | Crossref | 10.17280/jdd.2015.15.2.052 | high | MIXED | full_text_url_available |
| 67 | The green light of circular economy in e-labeling for sustainable product packag | 2026 | Environmental Research and Technology | Crossref | 10.35208/ert.1670080 | low | UNCLEAR | full_text_url_available |
| 68 | AUTOMATED PRODUCT FUNCTIONALITY AND DESIGN OPTIMIZATION INSTANCING A PRODUCT-SER | 2020 | Proceedings of the Design Society: DESIG | Crossref | 10.1017/dsd.2020.323 | high | MIXED | full_text_url_available |
| 69 | CIRCULAR PRODUCT DESIGN AS A TOOL FOR RISK REDUCTION IN CIRCULAR ECONOMY | 2026 | Agriculture Economics Review | Crossref | 10.66843/jsco7654 | high | MIXED | metadata_only |
| 70 | The Utilization of Generative Design to Ideate Industrial Design Product | 2022 | Journal of Design Sciences and Applied A | Crossref | 10.21608/jdsaa.2021.103473.114 | low | ON_TOPIC | full_text_url_available |
| 71 | Sustainable Design Futures: An open design vision for the circular economy in fa | 2017 | The Design Journal | Crossref | 10.1080/14606925.2017.1352712 | medium | ON_TOPIC | full_text_url_available |
| 72 | Designing with bio-based plastics: guidance for circular product development | 2026 | Journal of Engineering Design | Crossref | 10.1080/09544828.2026.2683731 | high | ON_TOPIC | full_text_url_available |
| 73 | Sustainable Product Design Powered by Artificial Intelligence in Light of the Fu | 2026 | Journal of Art, Design and Music | Crossref | 10.55554/2785-9649.1090 | high | ON_TOPIC | full_text_url_available |
| 74 | A Study on Capstone Design Subjects Using Creative Problem Solving Model (CPS) - | 2020 | Journal of Cultural Product &amp; Design | Crossref | 10.18555/kicpd.2020.61.12 | low | ON_TOPIC | metadata_only |
| 75 | Product-Service System (PSS) design: Using Design Thinking and Business Analytic | 2016 | Procedia CIRP | Crossref | 10.1016/j.procir.2016.03.062 | high | ON_TOPIC | full_text_url_available |
| 76 | Eco-design Design Strategy: Case Study Biomimicry Approach in  Design Product Ma | 2023 | Asian Journal of Environment &amp; Ecolo | Crossref | 10.9734/ajee/2023/v21i3460 | high | ON_TOPIC | full_text_url_available |
| 77 | A CIRCULAR PRODUCT DESIGN TOOLKIT: METHODOLOGICAL BACKGROUND, BASIC PRINCIPLES A | 2023 | Proceedings of the Design Society | Crossref | 10.1017/pds.2023.7 | high | MIXED | full_text_url_available |
| 78 | Sustainable design synthesis for product environmental footprints | 2016 | Design Studies | Crossref | 10.1016/j.destud.2016.04.001 | medium | ON_TOPIC | metadata_only |
| 79 | Chemical Recycling of Polyolefins Waste Materials Using Supercritical Water | 2022 | Polymers | Crossref | 10.3390/polym14204415 | low | UNCLEAR | full_text_url_available |
| 80 | A Proposed Model of the Industrial Product Design Process Based on the User Expe | 2025 | International Design Journal | Crossref | 10.21608/idj.2025.327258.1200 | low | ON_TOPIC | metadata_only |
| 81 | Felicitous Design Concept. Harmonising marketing and design on product, process  | 2019 | The Design Journal | Crossref | 10.1080/14606925.2019.1595021 | low | UNCLEAR | full_text_url_available |
| 82 | Sustainable product design through water themes: a case study of concepts of the | 2020 | International Journal of Sustainable Des | Crossref | 10.1504/ijsdes.2020.112107 | high | ON_TOPIC | metadata_only |
| 83 | Transition design and its role in developing living design products during Crise | 2020 | International Design Journal | Crossref | 10.21608/idj.2020.114459 | low | ON_TOPIC | full_text_url_available |
| 84 | CEF-DPP: A Circular Economy Framework Integrating Digital Product Passport for I | 2025 | Circular Economy and Sustainability | Crossref | 10.1007/s43615-025-00550-2 | low | UNCLEAR | full_text_url_available |

---

## 10. OpenAlex Results (Post-Filter)

| # | Title | Year | Journal | Source | DOI | Relevance | Direction | FT |
|---|-------|------|---------|--------|-----|-----------|-----------|----|
| 85 | Product design and business model strategies for a circular economy | 2016 | Journal of Industrial and Production Eng | OpenAlex | 10.1080/21681015.2016.1172124 | medium | MIXED | full_text_url_available |
| 86 | Designing the Business Models for Circular Economy—Towards the Conceptual Framew | 2016 | Sustainability | OpenAlex | 10.3390/su8010043 | low | UNCLEAR | full_text_url_available |
| 87 | A Survey on Digital Twin: Definitions, Characteristics, Applications, and Design | 2019 | IEEE Access | OpenAlex | 10.1109/access.2019.2953499 | low | MIXED | full_text_url_available |

---

## 11. Decision

**ADJUST_QUERY_FIRST**

**Reason**: Medical/nutrition/architecture drift too high (medical=2, arch=6)

### Criteria Check

| Criterion | Value | Threshold | Pass |
|-----------|-------|-----------|------|
| Sample data = 0 | 0 | = 0 | ✓ |
| Year range | 2015–2026 | 2015–2026 | ✓ |
| Final pool ≥ 50 | 53 | ≥ 50 | ✓ |
| AI pool ≥ 45 | 50 | ≥ 45 | ✓ |
| Borderline ≥ 10 | 46 | ≥ 10 | ✓ |
| H+M ≥ 50 | 53 | ≥ 50 | ✓ |
| Drift rate ≤ 15% | 2.3% | ≤ 15% | ✓ |
| Medical/arch drift low | med=2 arch=6 | ≤ 3 combined | ✗ |

### Next Actions

1. Adjust query strategy before proceeding to AI reading.
2. Final pool (53) needs to reach ≥50.
3. Borderline pool (46) can supplement with manual spot-checking.
4. Consider: further source allocation tuning, exclusion refinements, or manual review.

---

*Generated by Design Review Workflow v0.4.9 — 120-Record Trial Runner*
*Crossref-Dominant allocation: 85/15/20*
*Real API calls on 2026-06-28 15:34:32*
