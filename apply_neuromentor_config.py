#!/usr/bin/env python3
"""
Quick script to apply NeuroMentor configuration to your LightRAG instance
Run this to enable all neurodiversity-aware features
"""

import sys
import os
from pathlib import Path

# Add LightRAG to path
sys.path.insert(0, str(Path(__file__).parent))

def apply_neuromentor_config():
    """Apply all NeuroMentor customizations"""

    # 1. Check if prompt_neuromentor.py exists
    neuromentor_prompt_file = Path(__file__).parent / "lightrag" / "prompt_neuromentor.py"
    if not neuromentor_prompt_file.exists():
        print("❌ prompt_neuromentor.py not found!")
        return False

    # 2. Update the main prompt.py to use neuromentor prompts
    print("🔧 Configuring LightRAG for NeuroMentor...")

    # Import and apply the prompts
    try:
        from lightrag.prompt_neuromentor import apply_neuromentor_prompts
        apply_neuromentor_prompts()
        print("✅ Applied neurodiversity-aware prompts")
    except ImportError as e:
        print(f"❌ Failed to import neuromentor prompts: {e}")
        return False

    # 3. Update .env for neuromentor
    env_file = Path(__file__).parent / ".env"
    if env_file.exists():
        with open(env_file, 'r') as f:
            content = f.read()

        # Add neuromentor-specific settings if not present
        additions = []

        if "NEUROMENTOR_MODE" not in content:
            additions.append("\n### NeuroMentor Specific Settings")
            additions.append("NEUROMENTOR_MODE=true")

        if "ENTITY_TYPES_EXTENDED" not in content:
            additions.append("ENTITY_TYPES_EXTENDED=true")

        if "STRENGTHS_BASED_RESPONSES" not in content:
            additions.append("STRENGTHS_BASED_RESPONSES=true")

        if additions:
            with open(env_file, 'a') as f:
                f.write('\n' + '\n'.join(additions))
            print("✅ Updated .env with NeuroMentor settings")

    # 4. Create startup script
    startup_script = Path(__file__).parent / "start_neuromentor.sh"
    with open(startup_script, 'w') as f:
        f.write("""#!/bin/bash
# Start LightRAG with NeuroMentor configuration

echo "🧠 Starting LightRAG with NeuroMentor configuration..."

# Apply neuromentor config
python apply_neuromentor_config.py

# Start the server
echo "🚀 Launching NeuroMentor RAG server..."
lightrag-server

""")
    os.chmod(startup_script, 0o755)
    print("✅ Created start_neuromentor.sh script")

    # 5. Show configuration summary
    print("\n" + "="*60)
    print("🎉 NeuroMentor Configuration Applied Successfully!")
    print("="*60)
    print("\nEnhancements enabled:")
    print("✅ Neurodiversity-aware entity extraction")
    print("✅ Strengths-based response generation")
    print("✅ Specialized mentoring query patterns")
    print("✅ Custom entity types for conditions, strategies, and accommodations")

    print("\n📚 Next steps:")
    print("1. Start the server: ./start_neuromentor.sh")
    print("2. Load your knowledge base with neurodiversity content")
    print("3. Test with mentoring-specific queries")

    return True

if __name__ == "__main__":
    success = apply_neuromentor_config()
    sys.exit(0 if success else 1)