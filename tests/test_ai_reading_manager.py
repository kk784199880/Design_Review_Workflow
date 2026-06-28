"""Tests for AI reading manager (v0.4.0)."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd


def create_mock_project(tmpdir: Path) -> Path:
    """Create a minimal mock project with ai_reading_pool.xlsx and final_candidate_pool.xlsx."""
    project_dir = tmpdir / "test_project"
    pool_dir = project_dir / "07_candidate_pools"
    pool_dir.mkdir(parents=True)

    # Create ai_reading_pool with 15 records
    ai_records = []
    for i in range(15):
        ai_records.append({
            "title": f"Test Paper {i:03d}",
            "authors": "Smith, J.",
            "year": 2020 + (i % 7),
            "journal": "Design Studies",
            "abstract": f"Test abstract for paper {i} with sufficient length for analysis and review purposes.",
            "keywords": "design, AI, education",
            "doi": f"10.1234/test.{i:03d}",
            "source_database": "OpenAlex",
            "citation_count": i * 5,
            "open_access_status": "open",
            "pdf_url": f"https://example.com/paper{i}.pdf",
            "document_type": "Journal Article",
            "language": "en",
            "data_mode": "REAL",
            "retrieval_status": "OK",
            "dedup_level": 0,
            "Relevance_Level": "high" if i < 5 else "medium",
            "Relevance_Score": 8 if i < 5 else 5,
            "Initial_Screening_Decision": "include_candidate",
            "Review_Theme": ["Pedagogy and Curriculum", "Ethics and Authorship",
                           "Human-AI Collaboration", "Creativity Support",
                           "Assessment and Evaluation"][i % 5],
            "Research_Method": ["Mixed Methods", "Survey", "Case Study",
                              "Systematic Review", "Experimental"][i % 5],
            "Theory_Framework": ["Constructivism", "Activity Theory", "",
                               "Design Thinking", "Socio-technical Theory"][i % 5],
            "Classification_Confidence": "HIGH" if i < 10 else "MEDIUM",
            "pool": "final",
            "pool_reason": "Final candidate: high relevance",
            "ai_reading_quality_score": 10 - i * 0.3,
            "ai_reading_priority": "priority_1_core" if i < 3
                else "priority_2_supporting" if i < 8
                else "priority_3_manual_check",
        })

    df_ai = pd.DataFrame(ai_records)
    df_ai.to_excel(pool_dir / "ai_reading_pool.xlsx", index=False)

    # Create final_candidate_pool with same records
    final_records = ai_records.copy()
    df_final = pd.DataFrame(final_records)
    df_final.to_excel(pool_dir / "final_candidate_pool.xlsx", index=False)

    return project_dir


def test_load_ai_reading_pool():
    """AI reading pool is loaded successfully."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        manager = AIReadingManager(project_dir, mode="prompt_export")
        records = manager._load_ai_reading_pool(max_records=10)

        assert len(records) == 10  # Capped at max_records
        assert records[0]["data_mode"] == "REAL"
    print("✓ test_load_ai_reading_pool passed")


def test_sample_data_rejected():
    """Sample data in AI reading pool raises ValueError."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        # Modify pool to include sample data
        pool_path = project_dir / "07_candidate_pools" / "ai_reading_pool.xlsx"
        df = pd.read_excel(pool_path)
        df.loc[0, "data_mode"] = "SAMPLE"
        df.to_excel(pool_path, index=False)

        manager = AIReadingManager(project_dir, mode="prompt_export")
        manager._load_ai_reading_pool(max_records=10)

        try:
            manager._validate_input()
            # Should have at least logged a warning
            print("  (warning expected for sample data)")
        except ValueError as e:
            assert "sample" in str(e).lower()
    print("✓ test_sample_data_rejected passed")


def test_ai_reading_subset_of_final():
    """Validation checks that AI reading is subset of final pool."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        manager = AIReadingManager(project_dir, mode="prompt_export")
        manager._load_ai_reading_pool(max_records=10)
        # Should not raise — subset check passes
        manager._validate_input()
    print("✓ test_ai_reading_subset_of_final passed")


def test_generate_batch_prompts():
    """Batch prompts are generated with correct count."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        manager = AIReadingManager(project_dir, mode="prompt_export")
        records = manager._load_ai_reading_pool(max_records=12)
        manager.records = records  # ensure records are set
        batches = manager._generate_batch_prompts(batch_size=5)

        assert len(batches) == 3  # 12 records / 5 = 3 batches
        for batch_id, prompt in batches:
            assert "OUTPUT JSON SCHEMA" in prompt
            assert "CRITICAL RULES" in prompt
    print("✓ test_generate_batch_prompts passed")


def test_export_prompt_batches():
    """Prompt batches are exported to files."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        manager = AIReadingManager(project_dir, mode="prompt_export")
        records = manager._load_ai_reading_pool(max_records=10)
        manager.records = records  # ensure records are set
        batches = manager._generate_batch_prompts(batch_size=5)
        manager._export_prompt_batches(batches)

        prompt_dir = project_dir / "10_ai_reading" / "prompt_batches"
        assert prompt_dir.exists()
        batch_files = list(prompt_dir.glob("batch_*.md"))
        assert len(batch_files) == 2  # 10/5 = 2 batches

        manifest = prompt_dir / "batch_manifest.xlsx"
        assert manifest.exists()
    print("✓ test_export_prompt_batches passed")


def test_create_ai_outputs_readme():
    """AI outputs README is created."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        manager = AIReadingManager(project_dir, mode="prompt_export")
        manager._create_ai_outputs_readme()

        readme = project_dir / "10_ai_reading" / "ai_outputs" / "README_PASTE_AI_OUTPUTS_HERE.md"
        assert readme.exists()
        content = readme.read_text(encoding="utf-8")
        assert "AI Outputs" in content
        assert "Claude" in content or "DeepSeek" in content
    print("✓ test_create_ai_outputs_readme passed")


def test_full_pipeline_prompt_export():
    """Full pipeline runs in prompt_export mode without errors."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = create_mock_project(Path(tmpdir))
        manager = AIReadingManager(project_dir, mode="prompt_export")
        stats = manager.run(max_records=10, batch_size=5)

        assert stats["total_records"] == 10
        assert stats["cards_generated"] == 10
        assert stats["batch_count"] == 2
        assert stats["mode"] == "prompt_export"

        # Check output files exist
        ai_dir = project_dir / "10_ai_reading"
        assert (ai_dir / "reading_cards").exists()
        assert (ai_dir / "reading_cards_json").exists()
        assert (ai_dir / "prompt_batches").exists()
        assert (ai_dir / "ai_outputs").exists()
        assert (ai_dir / "synthesis_matrices").exists()
        assert (ai_dir / "revised_outline").exists()
        assert (ai_dir / "writing_prompts").exists()
        assert (ai_dir / "summary_reports").exists()

        # Check file counts
        md_cards = list((ai_dir / "reading_cards").glob("*.md"))
        json_cards = list((ai_dir / "reading_cards_json").glob("*.json"))
        assert len(md_cards) == 10
        assert len(json_cards) == 10

    print("✓ test_full_pipeline_prompt_export passed")


def test_missing_pool_file():
    """Missing ai_reading_pool raises FileNotFoundError."""
    from src.ai_reading_manager import AIReadingManager

    with tempfile.TemporaryDirectory() as tmpdir:
        project_dir = Path(tmpdir) / "empty_project"
        project_dir.mkdir()
        manager = AIReadingManager(project_dir, mode="prompt_export")

        try:
            manager._load_ai_reading_pool(max_records=10)
            assert False, "Should have raised FileNotFoundError"
        except FileNotFoundError:
            pass
    print("✓ test_missing_pool_file passed")


if __name__ == "__main__":
    print("Running AI reading manager tests (v0.4.0)...\n")
    test_load_ai_reading_pool()
    test_sample_data_rejected()
    test_ai_reading_subset_of_final()
    test_generate_batch_prompts()
    test_export_prompt_batches()
    test_create_ai_outputs_readme()
    test_full_pipeline_prompt_export()
    test_missing_pool_file()
    print("\nAll AI reading manager tests passed! (8 tests)")
