"""
LightRAG NeuroMentor Demo
Shows how to use LightRAG with neurodiversity-aware customizations
"""

import asyncio
import os
from pathlib import Path
import sys

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from lightrag import LightRAG, QueryParam
from lightrag.llm.openai import openai_complete_if_cache, openai_embed
from lightrag.utils import wrap_embedding_func_with_attrs, setup_logger
from lightrag.prompt_neuromentor import apply_neuromentor_prompts, NEUROMENTOR_ENTITY_TYPES

# Setup logging
setup_logger("neuromentor_demo", level="INFO")

# Working directory for storage
WORKING_DIR = "./neuromentor_demo_storage"
if not os.path.exists(WORKING_DIR):
    os.makedirs(WORKING_DIR)


async def llm_model_func(prompt, system_prompt=None, history_messages=[], **kwargs):
    """LLM function using GPT-4o"""
    return await openai_complete_if_cache(
        "gpt-4o",
        prompt,
        system_prompt=system_prompt,
        history_messages=history_messages,
        api_key=os.getenv("OPENAI_API_KEY"),
        **kwargs,
    )


@wrap_embedding_func_with_attrs(
    embedding_dim=3072,
    send_dimensions=False,
    max_token_size=8192,
    model_name="text-embedding-3-large",
)
async def embedding_func(texts: list[str]) -> np.ndarray:
    """Embedding function using OpenAI text-embedding-3-large"""
    return await openai_embed.func(
        texts,
        model="text-embedding-3-large",
        api_key=os.getenv("OPENAI_API_KEY")
    )


# Sample neurodiversity-focused documents
NEUROMENTOR_DOCUMENTS = [
    """
    Executive Function Support for ADHD Students in Programming

    Students with ADHD often experience challenges with executive function, particularly
    in managing complex programming projects. The following evidence-based strategies
    have shown success:

    1. **Task Decomposition**: Break large programming assignments into smaller,
       manageable chunks with clear, concrete deliverables. Each chunk should be
       completable in 25-45 minutes to align with attention spans.

    2. **Visual Project Management**: Use Kanban boards (Trello, GitHub Projects)
       to provide visual representation of task progress. Color-coding by priority
       or type helps with quick visual processing.

    3. **Time Awareness Tools**:
       - Time Timer: Visual countdown timer showing time as a disappearing red disk
       - Pomodoro apps with ADHD-friendly features (customizable work/break intervals)
       - Calendar blocking with buffer time between tasks

    4. **Code Organization Strategies**:
       - Consistent file naming conventions with dates (YYYY-MM-DD format)
       - Clear commenting practices as external working memory
       - Git commits as checkpoint system for progress tracking

    5. **Debugging Approaches**:
       - Rubber duck debugging to externalize thought process
       - Systematic debugging checklist to prevent hyperfocus on wrong areas
       - Paired debugging sessions for accountability and focus
    """,

    """
    Communication Strategies for Autistic Mentees in Tech

    Autistic individuals often have unique communication preferences that, when
    accommodated, can lead to highly effective mentoring relationships:

    1. **Clear, Direct Communication**:
       - Avoid idioms, metaphors, and implied meanings
       - State expectations explicitly with concrete examples
       - Provide meeting agendas in advance with time allocations

    2. **Written Communication Options**:
       - Offer chat/email alternatives to verbal communication
       - Document discussions in shared notes for reference
       - Use structured templates for regular check-ins

    3. **Sensory Considerations**:
       - Ask about lighting, sound, and environment preferences
       - Consider remote options if office environment is overwhelming
       - Allow use of noise-canceling headphones or other sensory tools

    4. **Routine and Predictability**:
       - Establish consistent meeting times and formats
       - Provide advance notice of any changes
       - Create predictable patterns in project workflows

    5. **Special Interests as Strengths**:
       - Identify and leverage deep interests in specific technologies
       - Connect new concepts to existing special interests
       - Allow deep dives into topics of particular interest
    """,

    """
    Supporting Dyslexic Students in Code Review and Documentation

    Dyslexia affects reading and writing but often comes with strengths in
    visual-spatial processing and creative problem-solving:

    1. **Code Review Accommodations**:
       - Use syntax highlighting and color-coded diffs
       - Larger font sizes and dyslexia-friendly fonts (OpenDyslexic, Lexend)
       - Audio code review options using screen readers
       - Focus on logic and structure over spelling in comments

    2. **Documentation Strategies**:
       - Encourage diagram-first documentation (flowcharts, architecture diagrams)
       - Use documentation generators to reduce writing burden
       - Provide templates with clear structure
       - Allow voice-to-text for initial drafts

    3. **Reading Code Effectively**:
       - Use IDE features like code folding to reduce visual complexity
       - Encourage use of semantic variable names over abbreviations
       - Implement consistent code formatting standards
       - Utilize visual debugging tools over text-based debuggers

    4. **Learning Resources**:
       - Prioritize video tutorials and interactive learning
       - Recommend podcasts and audio resources for concepts
       - Use pair programming for knowledge transfer
       - Create visual cheat sheets for common patterns
    """
]


async def demo_neuromentor_rag():
    """Demonstrate NeuroMentor-enhanced LightRAG"""

    print("🧠 NeuroMentor LightRAG Demo")
    print("=" * 50)

    # Apply neurodiversity-aware prompts
    print("✅ Applying neurodiversity-aware prompts...")
    apply_neuromentor_prompts()

    # Show custom entity types
    print(f"\n📋 Custom entity types for neurodiversity context:")
    for entity_type in NEUROMENTOR_ENTITY_TYPES:
        if entity_type not in ["Person", "Organization", "Location", "Event", "Concept", "Method", "Content", "Data", "Artifact"]:
            print(f"   - {entity_type}")

    # Initialize LightRAG
    print("\n🚀 Initializing LightRAG with NeuroMentor configuration...")
    rag = LightRAG(
        working_dir=WORKING_DIR,
        llm_model_func=llm_model_func,
        embedding_func=embedding_func,
        # Use custom entity types
        entity_types=NEUROMENTOR_ENTITY_TYPES,
    )

    await rag.initialize_storages()
    print("   ✅ Storage initialized")

    # Insert neurodiversity-focused documents
    print("\n📄 Inserting neurodiversity mentoring documents...")
    for i, doc in enumerate(NEUROMENTOR_DOCUMENTS, 1):
        print(f"   📝 Document {i}: {doc.split('\n')[1].strip()}")
        await rag.ainsert(doc)
    print("   ✅ Documents indexed with neurodiversity-aware extraction")

    # Test queries
    test_queries = [
        {
            "question": "What tools help ADHD students with time management in coding?",
            "mode": "hybrid",
            "expected_entities": ["ADHD", "Time Timer", "Pomodoro"]
        },
        {
            "question": "How should I communicate with an autistic mentee?",
            "mode": "hybrid",
            "expected_entities": ["Clear Communication", "Written Options", "Routine"]
        },
        {
            "question": "What code review accommodations work for dyslexia?",
            "mode": "local",
            "expected_entities": ["Syntax Highlighting", "Font Size", "Visual Tools"]
        }
    ]

    print("\n🔍 Testing neurodiversity-aware queries...")
    for i, test in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"Query {i}: {test['question']}")
        print(f"Mode: {test['mode']}")
        print(f"Expected concepts: {', '.join(test['expected_entities'])}")
        print("-" * 60)

        result = await rag.aquery(
            test["question"],
            param=QueryParam(mode=test["mode"])
        )

        # Show first 500 characters of response
        print("Response preview:")
        print(result[:500] + "..." if len(result) > 500 else result)

    # Show extracted knowledge graph stats
    print(f"\n📊 Knowledge Graph Statistics:")
    print("   - Entity types in use: Check graph storage for details")
    print("   - Relationships extracted: Neurodiversity-aware connections")
    print("   - Ready for mentoring queries!")

    # Cleanup
    await rag.finalize_storages()


async def main():
    """Main function"""
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ Please set OPENAI_API_KEY environment variable")
        return

    try:
        await demo_neuromentor_rag()
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # For missing imports
    try:
        import numpy as np
    except ImportError:
        print("Installing numpy...")
        os.system("pip install numpy")
        import numpy as np

    asyncio.run(main())