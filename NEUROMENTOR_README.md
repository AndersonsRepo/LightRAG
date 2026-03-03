# 🧠 NeuroMentor LightRAG Enhancements

This document describes the neurodiversity-aware enhancements made to LightRAG specifically for the Mento mentoring platform.

## 🎯 Overview

These enhancements optimize LightRAG for:
- **Neurodiversity-affirming language** and entity extraction
- **Strengths-based mentoring** approaches
- **STEM education** contexts
- **Practical, actionable** advice generation

## 🚀 Quick Start

### 1. Apply NeuroMentor Configuration
```bash
cd ~/Desktop/RAG/LightRAG
python apply_neuromentor_config.py
```

### 2. Start with NeuroMentor Mode
```bash
./start_neuromentor.sh
# Or manually:
source .venv/bin/activate
lightrag-server
```

### 3. Test the Enhancements
```bash
# Run the demo
python examples/lightrag_neuromentor_demo.py
```

## 📁 What's Been Added

### Core Files
- `lightrag/prompt_neuromentor.py` - Custom prompts for neurodiversity awareness
- `neuromentor_improvements.md` - Detailed improvement roadmap
- `examples/lightrag_neuromentor_demo.py` - Working demonstration
- `apply_neuromentor_config.py` - Configuration script
- `NEUROMENTOR_README.md` - This file

### Key Enhancements

#### 1. **Custom Entity Types**
Standard LightRAG entities:
```
Person, Organization, Location, Event, Concept...
```

NeuroMentor additions:
```
Condition    - ADHD, Autism, Dyslexia
Strategy     - Pomodoro Technique, Visual Schedules
Accommodation - Extended time, Quiet spaces
Tool         - Time Timer, Noise-canceling headphones
Challenge    - Time management, Sensory overload
Strength     - Pattern recognition, Hyperfocus
```

#### 2. **Neurodiversity-Aware Extraction**
The system now recognizes:
- Conditions as distinct entities (not just "concepts")
- Both challenges AND strengths (balanced view)
- Specific accommodations and tools
- Mentoring relationships and strategies

#### 3. **Strengths-Based Responses**
Responses are configured to:
- Avoid deficit language
- Emphasize capabilities alongside challenges
- Provide practical, actionable strategies
- Use inclusive, respectful terminology

## 📊 Example Improvements

### Before (Standard LightRAG):
Query: "How to help ADHD student with coding?"

Entities extracted:
- ADHD (Concept)
- Student (Person)
- Coding (Activity)

### After (NeuroMentor LightRAG):
Query: "How to help ADHD student with coding?"

Entities extracted:
- ADHD (Condition)
- Time Management (Challenge)
- Hyperfocus (Strength)
- Pomodoro Technique (Strategy)
- Visual Timer (Tool)
- Task Breakdown (Accommodation)

## 🔧 Integration with Mento

### 1. Update your Mento queries to leverage new entity types:
```typescript
// In mento's RAG queries
const enhancedQuery = {
  text: userQuestion,
  filters: {
    entity_types: ["Strategy", "Accommodation", "Tool"],
    prefer_practical: true
  }
};
```

### 2. Use the mentoring-aware responses:
```typescript
// The responses will now include structured information
interface NeuroMentorResponse {
  answer: string;
  identified_conditions: string[];
  suggested_strategies: Strategy[];
  recommended_tools: Tool[];
  strengths_to_leverage: string[];
}
```

## 📈 Testing Your Knowledge Base

### 1. Load neurodiversity-aware content:
```bash
# Use the Mento script you created
cd ~/Desktop/Seniorproject/mento
npm run load-knowledge-base
```

### 2. Test with neurodiversity queries:
```python
test_queries = [
    "ADHD time management strategies for coding projects",
    "Supporting autistic students in pair programming",
    "Dyslexia accommodations for code review",
    "Executive function supports for debugging",
    "Sensory-friendly workspace recommendations"
]
```

### 3. Verify entity extraction:
Check that the system identifies:
- ✅ Conditions (ADHD, Autism, etc.)
- ✅ Specific strategies (not just "methods")
- ✅ Tools and accommodations
- ✅ Both challenges and strengths

## 🚧 Roadmap & Priority

### Phase 1 (Immediate)
- [x] Custom entity types
- [x] Neurodiversity-aware prompts
- [ ] Test with your 45 documents
- [ ] Integrate with Mento's mentor copilot

### Phase 2 (Next Sprint)
- [ ] Add "mentoring" query mode
- [ ] Implement feedback collection
- [ ] Create automated tests
- [ ] Optimize reranker for neurodiversity terms

### Phase 3 (Future)
- [ ] Personalized mentor profiles
- [ ] Success metrics tracking
- [ ] ML-based query enhancement
- [ ] Multi-language support

## 🧪 Validation Checklist

Before going to production, ensure:
- [ ] All 45 knowledge documents load successfully
- [ ] Neurodiversity terms are extracted as proper entity types
- [ ] Responses use strengths-based language
- [ ] No deficit-based language in outputs
- [ ] Practical strategies are prioritized
- [ ] Citations point to credible sources

## 🤝 Contributing

When adding new content or features:
1. Use neurodiversity-affirming language
2. Include both challenges and strengths
3. Focus on practical, actionable advice
4. Test with real mentoring scenarios
5. Get feedback from neurodivergent users

## 📚 Resources

- Original LightRAG: https://github.com/HKUDS/LightRAG
- Mento Project: ~/Desktop/Seniorproject/mento
- Neurodiversity Style Guide: https://neurodiversitystyleguide.org/

## ❓ Troubleshooting

### Issue: Entities not being extracted properly
Solution: Ensure `apply_neuromentor_config.py` was run successfully

### Issue: Responses still use deficit language
Solution: Check that prompts were applied:
```python
from lightrag.prompt import PROMPTS
print("Neurodiversity-aware" in PROMPTS["rag_response"])
```

### Issue: Performance degradation
Solution: The custom entity types add minimal overhead. If issues persist, check:
- Number of entities per document (should be reasonable)
- Chunk size settings
- Consider using Neo4j for better graph performance

---

🎉 Your LightRAG is now optimized for neurodiversity-affirming mentorship!