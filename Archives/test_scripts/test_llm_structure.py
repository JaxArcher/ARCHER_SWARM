#!/usr/bin/env python3
"""
Simple structure test for ARCHER LLM Integration
Tests file existence and syntax without running code
"""

import os
import sys
import ast

def test_file_structure():
    """Test that all required files exist and have valid syntax"""
    
    print("🧪 Testing ARCHER LLM Integration Structure...")
    print("=" * 60)
    
    files_to_check = [
        ("src/llm/parallel_verifier.py", "Parallel verifier"),
        ("src/llm/router.py", "LLM router"),
        ("src/llm/connectors/ollama_connector.py", "Ollama connector"),
        ("src/llm/connectors/lm_studio_connector.py", "LM Studio connector"),
        ("src/services/response_comparison.py", "Response comparison"),
        ("backend/main.py", "Backend API"),
    ]
    
    all_passed = True
    
    for file_path, description in files_to_check:
        full_path = f"/mnt/d/ARCHER_SWARM/{file_path}"
        
        print(f"\n📁 Checking {description}...")
        
        # Check file exists
        if not os.path.exists(full_path):
            print(f"   ❌ File not found: {file_path}")
            all_passed = False
            continue
        
        print(f"   ✅ File exists: {file_path}")
        
        # Check syntax
        try:
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Try to parse as Python
            try:
                ast.parse(content)
                print(f"   ✅ Valid Python syntax")
            except SyntaxError as e:
                print(f"   ❌ Syntax error: {e}")
                all_passed = False
        except Exception as e:
            print(f"   ❌ Error reading file: {e}")
            all_passed = False
    
    # Check for specific content in parallel_verifier.py
    print("\n🔍 Checking parallel_verifier.py content...")
    verifier_path = "/mnt/d/ARCHER_SWARM/src/llm/parallel_verifier.py"
    
    if os.path.exists(verifier_path):
        with open(verifier_path, 'r', encoding='utf-8') as f:
            verifier_content = f.read()
        
        required_elements = [
            ("class ParallelVerifier", "ParallelVerifier class"),
            ("class VerificationResult", "VerificationResult dataclass"),
            ("def categorize_query", "categorize_query function"),
            ("async def query_with_verification", "query_with_verification method"),
            ("async def _parallel_cpu_verification", "_parallel_cpu_verification method"),
            ("async def _dual_agent_verification", "_dual_agent_verification method"),
            ("def _check_contradiction", "_check_contradiction method"),
        ]
        
        for element, description in required_elements:
            if element in verifier_content:
                print(f"   ✅ Found {description}")
            else:
                print(f"   ❌ Missing {description}")
                all_passed = False
    
    # Check for specific content in backend/main.py
    print("\n🔍 Checking backend/main.py content...")
    backend_path = "/mnt/d/ARCHER_SWARM/backend/main.py"
    
    if os.path.exists(backend_path):
        with open(backend_path, 'r', encoding='utf-8') as f:
            backend_content = f.read()
        
        required_elements = [
            ("verification_status: Optional[dict] = None", "verification_status field"),
            ("from src.llm.parallel_verifier import ParallelVerifier", "ParallelVerifier import"),
            ("parallel_verifier = ParallelVerifier(llm_router)", "ParallelVerifier initialization"),
            ("async def agent_invoke", "agent_invoke endpoint"),
            ("result = await parallel_verifier.query_with_verification", "parallel verification call"),
        ]
        
        for element, description in required_elements:
            if element in backend_content:
                print(f"   ✅ Found {description}")
            else:
                print(f"   ❌ Missing {description}")
                all_passed = False
    
    # Check for categorization in router.py
    print("\n🔍 Checking router.py content...")
    router_path = "/mnt/d/ARCHER_SWARM/src/llm/router.py"
    
    if os.path.exists(router_path):
        with open(router_path, 'r', encoding='utf-8') as f:
            router_content = f.read()
        
        required_elements = [
            ("class VerificationStrategy", "VerificationStrategy enum"),
            ("class QueryCategory", "QueryCategory dataclass"),
            ("CATEGORY_RULES = {", "CATEGORY_RULES dictionary"),
            ("def categorize_query", "categorize_query function"),
            ("async def parallel_query", "parallel_query method"),
        ]
        
        for element, description in required_elements:
            if element in router_content:
                print(f"   ✅ Found {description}")
            else:
                print(f"   ❌ Missing {description}")
                all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 All Structure Tests Passed!")
        print("\n✅ All required files exist")
        print("✅ All files have valid Python syntax")
        print("✅ All required classes and functions present")
        print("✅ Integration structure complete")
        print("\n📋 Implementation Status: READY FOR TESTING")
        print("\n🚀 Next Steps:")
        print("  1. Install dependencies: pip install aiohttp pydantic")
        print("  2. Start Ollama: ollama serve")
        print("  3. Start LM Studio: GUI with port 1234")
        print("  4. Pull models: ollama pull llama3:8b")
        print("  5. Start backend: python backend/main.py")
        print("  6. Test with actual queries")
    else:
        print("❌ Some tests failed - check missing elements above")
    
    return all_passed

if __name__ == "__main__":
    success = test_file_structure()
    sys.exit(0 if success else 1)