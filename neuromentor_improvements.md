# NeuroMentor LightRAG Improvements

This document outlines specific improvements to LightRAG for the neurodiversity mentoring use case.

## 1. Custom Entity Types (✅ Implemented in prompt_neuromentor.py)

Added neurodiversity-specific entity types:
- **Condition**: ADHD, Autism, Dyslexia, etc.
- **Strategy**: Mentoring techniques, learning approaches
- **Accommodation**: Support tools and modifications
- **Challenge/Strength**: Paired recognition of difficulties and capabilities

## 2. Query Mode Optimization

### Add a "mentoring" query mode:

```python
# In lightrag/operate.py, add to query function:
async def mentoring_query(self, query: str, param: QueryParam):
    """
    Specialized query mode for mentoring contexts that:
    1. Prioritizes practical strategies
    2. Includes both challenges and strengths
    3. Returns accommodation suggestions
    """
    # First, get entities related to conditions mentioned
    condition_entities = await self._search_conditions(query)

    # Then find associated strategies and accommodations
    strategies = await self._get_related_strategies(condition_entities)

    # Combine with standard hybrid search
    hybrid_results = await self._hybrid_query(query, param)

    # Merge and prioritize mentoring-relevant content
    return self._merge_mentoring_results(strategies, hybrid_results)
```

## 3. Reranker Optimization for Mentoring

### Configure reranker with mentoring-specific criteria:

```python
# In lightrag/rerank.py or configuration
MENTORING_RERANK_CRITERIA = {
    "relevance_boost_terms": [
        "practical", "strategy", "approach", "support",
        "accommodation", "tool", "technique"
    ],
    "deprioritize_terms": [
        "deficit", "disorder", "problem", "issue"
    ],
    "prefer_content_with": [
        "examples", "steps", "how-to", "guide"
    ]
}
```

## 4. Citation Enhancement for Evidence-Based Practice

### Add source credibility metadata:

```python
# When inserting documents, include metadata
await rag.ainsert(
    texts=document_content,
    metadatas=[{
        "source_type": "peer_reviewed",  # or "practice_guide", "case_study"
        "expertise_level": "expert",      # or "practitioner", "general"
        "year": 2024,
        "neurodiversity_affirming": True
    }]
)
```

## 5. WebUI Improvements

### A. Add Mentor-Specific Interface

```typescript
// In lightrag_webui/src/components/MentorAssistant.tsx
export function MentorAssistant() {
  const queryTemplates = [
    "How can I support a mentee with [condition] who is struggling with [challenge]?",
    "What strategies help [condition] students with [STEM topic]?",
    "How do I create an inclusive environment for [situation]?"
  ];

  // Quick access buttons for common scenarios
  const quickScenarios = [
    { label: "ADHD + Time Management", query: "ADHD time management strategies" },
    { label: "Autism + Group Work", query: "Supporting autistic students in team projects" },
    { label: "Dyslexia + Code Review", query: "Code review accommodations for dyslexia" }
  ];
}
```

### B. Response Formatting

```typescript
// Format responses with clear sections
interface MentoringResponse {
  summary: string;
  challenges: string[];
  strengths: string[];
  strategies: StrategyItem[];
  tools: ToolRecommendation[];
  additionalResources: Resource[];
}
```

## 6. Performance Optimizations

### A. Caching Common Queries

```python
# In .env, add caching for frequent mentoring queries
ENABLE_MENTORING_CACHE=true
MENTORING_CACHE_TTL=86400  # 24 hours

# Common queries to pre-cache
PRECACHE_QUERIES = [
    "ADHD study strategies",
    "autism communication tips",
    "dyslexia coding support",
    "executive function tools"
]
```

### B. Batch Processing for Document Sets

```python
# For loading your 45 documents efficiently
async def load_neuromentor_knowledge_base():
    # Group documents by category for better graph construction
    categories = {
        "neurodiversity": glob.glob("knowledge-base/neurodiversity/*.md"),
        "stem": glob.glob("knowledge-base/stem/*.md"),
        "mentoring": glob.glob("knowledge-base/mentoring/*.md")
    }

    # Process each category with appropriate metadata
    for category, files in categories.items():
        await rag.ainsert(
            texts=[read_file(f) for f in files],
            metadatas=[{"category": category, "file": f} for f in files],
            chunk_size=1200,  # Optimal for mentoring content
            chunk_overlap=100
        )
```

## 7. Integration Improvements for Mento

### A. Contextual Query Enhancement

```typescript
// In mento's lightrag-client.ts, add context
async queryWithContext(
  query: string,
  context: {
    menteeConditions?: string[];
    currentProject?: string;
    previousChallenges?: string[];
  }
): Promise<any> {
  // Enhance query with context
  const enhancedQuery = this.buildContextualQuery(query, context);
  return this.query(enhancedQuery, 'mentoring');
}
```

### B. Feedback Loop

```python
# Add endpoint to track helpful responses
@app.post("/feedback")
async def record_feedback(
    query: str,
    response: str,
    helpful: bool,
    feedback_text: Optional[str] = None
):
    # Store feedback to improve future responses
    await feedback_storage.store({
        "query": query,
        "response_excerpt": response[:200],
        "helpful": helpful,
        "feedback": feedback_text,
        "timestamp": datetime.now()
    })
```

## 8. Testing & Validation

### Create neurodiversity-specific test cases:

```python
# tests/test_neuromentor_queries.py
test_queries = [
    {
        "query": "How do I help an ADHD student who keeps missing deadlines?",
        "must_include": ["executive function", "time management", "visual schedules"],
        "must_not_include": ["lazy", "careless", "unmotivated"]
    },
    {
        "query": "Supporting autistic student in group project",
        "must_include": ["clear communication", "role definition", "sensory considerations"],
        "must_not_include": ["force", "normal", "cure"]
    }
]
```

## 9. Monitoring & Analytics

### Track usage patterns:

```python
# Add analytics to understand what mentors need most
ANALYTICS_CONFIG = {
    "track_queries": True,
    "anonymize_pii": True,
    "aggregate_by": ["condition_type", "challenge_area", "stem_topic"],
    "export_insights_weekly": True
}
```

## 10. Quick Implementation Priority

1. **High Priority** (Do First):
   - Apply custom prompts (prompt_neuromentor.py)
   - Configure reranker for neurodiversity terms
   - Add mentoring query templates to WebUI

2. **Medium Priority** (Phase 2):
   - Implement mentoring query mode
   - Add feedback collection
   - Create test suite

3. **Low Priority** (Future Enhancement):
   - Advanced analytics
   - ML-based query enhancement
   - Personalized mentor profiles

## Usage Example

```python
# Initialize with neuromentor prompts
from lightrag import LightRAG
from lightrag.prompt_neuromentor import apply_neuromentor_prompts

# Apply custom prompts
apply_neuromentor_prompts()

# Create LightRAG instance
rag = LightRAG(
    working_dir="./neuromentor_rag_storage",
    llm_model_func=llm_model_func,
    embedding_func=embedding_func,
    graph_storage="Neo4JStorage",  # For production
    # Enable reranking for better results
    enable_rerank=True,
    rerank_model="BAAI/bge-reranker-v2-m3"
)

# Now queries will use neurodiversity-aware extraction
await rag.ainsert("""
Students with autism often benefit from structured pair programming sessions
with clear role definitions and written communication channels.
""")

result = await rag.aquery(
    "How to support autistic students in collaborative coding?",
    param=QueryParam(mode="hybrid")
)
```