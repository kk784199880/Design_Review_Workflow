# AI Writing Strategy

## Philosophy

AI should **assist, not replace** the researcher. All AI-generated content must be based on real literature data that the researcher has verified through reading cards and matrix analysis.

## Human-in-the-Loop Design

```
Researcher reads papers
       │
       ▼
Fills reading cards (human)
       │
       ▼
Researcher identifies themes (human)
       │
       ▼
AI helps draft sections (assisted)
       │
       ▼
Researcher reviews & edits (human)
       │
       ▼
AI polishes language (assisted)
       │
       ▼
Researcher finalizes (human)
```

## AI Capabilities

### v0.1: Prompt Export Mode (Current)
- All AI functions work without API keys
- Prompts are exported to markdown files
- User copies prompts to Claude/ChatGPT/DeepSeek
- User pastes responses back

### v0.2+: Live API Mode (Planned)
- Direct Claude API integration
- DeepSeek API for Chinese academic writing
- OpenAI-compatible API for flexibility
- Cost tracking and token counting

## Prompt Design Principles

### 1. Paper Summarization
```
Input: Title, authors, year, journal, abstract
Output: Structured summary (aim, method, findings, relevance)
```

### 2. Theme Classification
```
Input: Paper data + theme list
Output: Primary theme, secondary theme, confidence, rationale
```

### 3. Methodology Extraction
```
Input: Abstract + keywords
Output: Research design, sample, data collection, analysis approach
```

### 4. Section Drafting
```
Input: Section name, topic, key papers with findings
Output: Academic prose synthesizing multiple papers
```

### 5. Academic Language Polish
```
Input: Raw draft text
Output: Polished text with improved clarity and academic tone
```

## Ethical Guidelines

1. **Always verify** AI outputs against original papers
2. **Never fabricate** citations or findings
3. **Disclose AI assistance** in methodology section
4. **Human review required** before any AI output goes into final paper
5. **Track AI usage** in the project log
