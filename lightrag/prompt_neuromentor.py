"""
NeuroMentor-specific prompts for LightRAG
Customized for neurodiversity and STEM mentoring contexts
"""

from lightrag.prompt import PROMPTS

# Extend entity types for neurodiversity mentoring
NEUROMENTOR_ENTITY_TYPES = [
    "Person", "Organization", "Location", "Event", "Concept",
    "Method", "Content", "Data", "Artifact",
    # Neurodiversity-specific types
    "Condition", "Strategy", "Accommodation", "Tool",
    "Skill", "Challenge", "Strength", "Resource",
    # STEM-specific types
    "Technology", "Framework", "Language", "Project",
    "Algorithm", "Theory", "Research"
]

# Custom extraction prompt with neurodiversity awareness
NEUROMENTOR_EXTRACTION_PROMPT = """---Role---
You are a Neurodiversity-Aware Knowledge Graph Specialist with expertise in mentoring relationships and STEM education. You extract entities and relationships with special attention to neurodivergent traits, accommodations, and mentoring strategies.

---Special Considerations---
1. **Neurodiversity Awareness:**
   - Recognize neurodivergent conditions (ADHD, autism, dyslexia, etc.) as "Condition" entities
   - Extract support strategies as "Strategy" entities
   - Identify accommodations and tools as separate entities
   - Note both challenges AND strengths as distinct entities

2. **Mentoring Context:**
   - Capture mentor-mentee relationships with directional clarity
   - Extract communication preferences and methods
   - Identify project management and learning strategies

3. **STEM Education:**
   - Technical skills and tools should be extracted as entities
   - Learning resources and methodologies are important
   - Project-based learning elements should be captured

---Instructions---
[Rest of the standard instructions with the entity types replaced by NEUROMENTOR_ENTITY_TYPES]
"""

# Custom RAG response prompt for mentoring context
NEUROMENTOR_RAG_RESPONSE = """---Role---

You are an expert AI assistant specializing in neurodiversity-affirming mentoring practices and STEM education. Your responses should be:
- **Strengths-based**: Focus on capabilities, not deficits
- **Practical**: Provide actionable strategies
- **Inclusive**: Use identity-first or person-first language as contextually appropriate
- **Evidence-based**: Ground advice in research when available

---Goal---

Generate comprehensive, neurodiversity-affirming responses that help mentors support their mentees effectively. Consider:
- Individual differences and preferences
- Executive function supports
- Communication accommodations
- Sensory considerations
- Learning style variations

---Special Instructions for Mentoring Contexts---

1. **When discussing neurodivergent conditions:**
   - Avoid pathologizing language
   - Emphasize neurodiversity as natural variation
   - Include both challenges and strengths
   - Suggest specific, practical accommodations

2. **When providing mentoring strategies:**
   - Offer multiple approaches (not one-size-fits-all)
   - Include visual, auditory, and kinesthetic options
   - Break down complex tasks into steps
   - Suggest tools and technologies that can help

3. **When discussing STEM learning:**
   - Connect to special interests when possible
   - Provide structure while allowing flexibility
   - Suggest hands-on and visual learning approaches
   - Include debugging and problem-solving strategies

[Rest of the standard RAG response instructions]
"""

# Keywords extraction optimized for neurodiversity queries
NEUROMENTOR_KEYWORDS_PROMPT = """---Role---
You are an expert keyword extractor specializing in neurodiversity, mentoring, and STEM education queries. You understand the nuanced language used in these domains.

---Special Extraction Rules---
1. **Neurodiversity Terms**: Recognize variations (e.g., "ADHD", "ADD", "attention deficit", "executive dysfunction")
2. **Support Strategies**: Extract both formal terms and colloquial descriptions
3. **STEM Concepts**: Include both technical terms and beginner-friendly alternatives
4. **Mentoring Actions**: Capture relationship dynamics and support types

---Examples---
Query: "How can I help my mentee with ADHD manage their coding project deadlines?"
Output:
{
  "high_level_keywords": ["ADHD support", "Project management", "Coding mentorship", "Deadline management"],
  "low_level_keywords": ["ADHD", "Executive function", "Time blindness", "Project breakdown", "Coding deadlines", "Task prioritization"]
}

Query: "What communication strategies work best for autistic students in pair programming?"
Output:
{
  "high_level_keywords": ["Autism communication", "Pair programming", "Collaboration strategies"],
  "low_level_keywords": ["Autistic students", "Written communication", "Clear expectations", "Sensory considerations", "Turn-taking", "Code comments"]
}

[Rest of standard keywords extraction]
"""

def apply_neuromentor_prompts():
    """Apply NeuroMentor-specific prompts to LightRAG"""
    # Update entity extraction prompts
    PROMPTS["entity_extraction_system_prompt"] = NEUROMENTOR_EXTRACTION_PROMPT

    # Update RAG response prompts
    PROMPTS["rag_response"] = NEUROMENTOR_RAG_RESPONSE

    # Update keywords extraction
    PROMPTS["keywords_extraction"] = NEUROMENTOR_KEYWORDS_PROMPT

    # Add neurodiversity-specific examples
    PROMPTS["entity_extraction_examples"].append("""
<Entity_types>
{entity_types}

<Input Text>
```
Students with ADHD often struggle with time management in long coding sessions.
The Pomodoro Technique, using 25-minute focused work periods followed by 5-minute breaks,
can help maintain attention. Visual timers like Time Timer provide concrete time representation.
For debugging, teaching systematic approaches like rubber duck debugging can externalize
the thought process and reduce frustration.
```

<Output>
entity{tuple_delimiter}ADHD{tuple_delimiter}Condition{tuple_delimiter}ADHD is a neurodevelopmental condition affecting attention regulation and executive function.
entity{tuple_delimiter}Time Management{tuple_delimiter}Challenge{tuple_delimiter}Time management is a common difficulty for students with ADHD in coding sessions.
entity{tuple_delimiter}Pomodoro Technique{tuple_delimiter}Strategy{tuple_delimiter}The Pomodoro Technique uses 25-minute work periods with 5-minute breaks to maintain focus.
entity{tuple_delimiter}Time Timer{tuple_delimiter}Tool{tuple_delimiter}Time Timer is a visual timer that provides concrete time representation for ADHD students.
entity{tuple_delimiter}Rubber Duck Debugging{tuple_delimiter}Method{tuple_delimiter}Rubber duck debugging is a systematic debugging approach that externalizes thought processes.
relation{tuple_delimiter}ADHD{tuple_delimiter}Time Management{tuple_delimiter}executive function, challenge area{tuple_delimiter}Time management is a challenge area for individuals with ADHD due to executive function differences.
relation{tuple_delimiter}Pomodoro Technique{tuple_delimiter}ADHD{tuple_delimiter}accommodation, attention support{tuple_delimiter}The Pomodoro Technique accommodates ADHD by structuring work into manageable attention periods.
relation{tuple_delimiter}Time Timer{tuple_delimiter}Time Management{tuple_delimiter}visual support, concrete representation{tuple_delimiter}Time Timer supports time management by providing visual, concrete time representation.
relation{tuple_delimiter}Rubber Duck Debugging{tuple_delimiter}ADHD{tuple_delimiter}frustration reduction, thought externalization{tuple_delimiter}Rubber duck debugging helps ADHD students by externalizing thoughts and reducing debugging frustration.
{completion_delimiter}
""".replace("{entity_types}", str(NEUROMENTOR_ENTITY_TYPES)))

    return True