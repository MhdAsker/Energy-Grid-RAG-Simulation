#!/usr/bin/env python3
"""
System verification script for Energy Grid Simulation.
Tests all components to ensure proper installation and functionality.
"""

import sys
import time
import os

# Fix encoding on Windows
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_imports():
    """Test all required imports."""
    print("[*] Testing imports...")
    try:
        import numpy
        import pandas
        import dash
        import chromadb
        from sentence_transformers import SentenceTransformer
        import anthropic
        import plotly
        print("  [OK] All core dependencies imported successfully")
        return True
    except ImportError as e:
        print(f"  [FAIL] Import failed: {e}")
        return False

def test_simulation():
    """Test simulation module."""
    print("\n[*] Testing simulation...")
    try:
        from simulation.grid import GridSimulation
        print("  [OK] GridSimulation imported")

        sim = GridSimulation()
        print("  [OK] GridSimulation instantiated")

        # Run 12 quick steps (1 hour)
        print("  [~] Running 12-step test (1 hour)...")
        start = time.time()
        history = sim.run(steps=12)
        elapsed = time.time() - start

        assert len(history) == 12, f"Expected 12 steps, got {len(history)}"
        print(f"  [OK] Simulation ran 12 steps in {elapsed:.1f}s")

        # Check grid state
        state = history[0]
        assert hasattr(state, 'frequency_hz'), "GridState missing frequency_hz"
        assert hasattr(state, 'total_load_mw'), "GridState missing total_load_mw"
        print(f"  [OK] GridState valid (frequency: {state.frequency_hz:.3f} Hz)")

        return True
    except Exception as e:
        print(f"  [FAIL] Simulation test failed: {e}")
        return False

def test_rag():
    """Test RAG system."""
    print("\n[*] Testing RAG system...")
    try:
        # Check database
        from rag.ingest import ingest_documents
        import chromadb
        print("  [~] Checking RAG database...")

        client = chromadb.PersistentClient(path="./rag/db")
        collection = client.get_collection("grid_knowledge")
        count = collection.count()
        assert count > 0, "No documents in RAG database"
        print(f"  [OK] RAG database has {count} chunks")

        # Test retrieval
        print("  [~] Testing retrieval...")
        from rag.retriever import retrieve
        results = retrieve("frequency deviation", n_results=2)
        assert len(results) > 0, "Retrieval returned no results"
        print(f"  [OK] Retrieval working ({len(results)} results)")

        return True
    except Exception as e:
        print(f"  [FAIL] RAG test failed: {e}")
        return False

def test_advisor():
    """Test AI advisor."""
    print("\n[*] Testing AI Advisor...")
    try:
        from rag.advisor import GridAdvisorAgent
        from simulation.agents import GridState
        print("  [OK] GridAdvisorAgent imported")

        advisor = GridAdvisorAgent()
        print("  [OK] GridAdvisorAgent instantiated")

        # Create test state
        state = GridState(step=0, hour=12.0)
        state.frequency_hz = 49.8
        state.mismatch_mw = -50
        state.compute_derived()

        # Test advisor (may use fallback if API key missing)
        print("  [~] Testing explanation generation...")
        explanation = advisor.explain_event(state, "Test: Hydro dispatch")
        assert len(explanation) > 10, "Empty explanation"
        print(f"  [OK] Advisor generated explanation ({len(explanation)} chars)")

        return True
    except Exception as e:
        print(f"  [FAIL] Advisor test failed: {e}")
        return False

def test_dashboard():
    """Test dashboard module."""
    print("\n[*] Testing Dashboard...")
    try:
        from dashboard.app import app
        print("  [OK] Dashboard app imported")

        assert app is not None, "Dashboard app not created"
        assert app.layout is not None, "Dashboard layout not set"
        print("  [OK] Dashboard layout configured")

        return True
    except Exception as e:
        print(f"  [FAIL] Dashboard test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 50)
    print("Energy Grid Simulation - System Test")
    print("=" * 50)

    tests = [
        ("Imports", test_imports),
        ("Simulation", test_simulation),
        ("RAG System", test_rag),
        ("AI Advisor", test_advisor),
        ("Dashboard", test_dashboard),
    ]

    results = []
    for name, test_func in tests:
        try:
            results.append((name, test_func()))
        except Exception as e:
            print(f"\n[FAIL] Unexpected error in {name}: {e}")
            results.append((name, False))

    print("\n" + "=" * 50)
    print("TEST RESULTS")
    print("=" * 50)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {name}")

    print("=" * 50)
    print(f"Overall: {passed}/{total} tests passed")

    if passed == total:
        print("\n[SUCCESS] All systems operational!")
        print("\nRun 'python main.py' to start the full simulation.")
        return 0
    else:
        print(f"\n[WARNING] {total - passed} test(s) failed. See details above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
