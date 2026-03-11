"""
Main Pipeline - Orchestrates the full analysis workflow.

This script runs the complete pipeline:
1. Download 10 open-access papers from PubMed Central
2. Process them using GROBID to extract structured data
3. Generate visualizations (word cloud, figures chart, links report)

Prerequisites:
    - GROBID server running: docker run --rm -p 8070:8070 lfoppiano/grobid:0.8.1
    - Python dependencies installed: pip install -r requirements.txt

Usage:
    python main.py [--skip-download] [--grobid-url URL]

Options:
    --skip-download    Skip paper download (if PDFs already exist in papers/)
    --grobid-url URL   GROBID server URL (default: http://localhost:8070)
"""

import os
import sys
import argparse


def main():
    """Run the full analysis pipeline."""
    parser = argparse.ArgumentParser(
        description="Analyze open-access papers using GROBID"
    )
    parser.add_argument(
        "--skip-download",
        action="store_true",
        help="Skip downloading papers (use existing PDFs in papers/)",
    )
    parser.add_argument(
        "--grobid-url",
        default="http://localhost:8070",
        help="URL of the GROBID server (default: http://localhost:8070)",
    )
    args = parser.parse_args()

    # Set GROBID URL environment variable
    os.environ["GROBID_URL"] = args.grobid_url

    # Import project modules
    from scripts.download_papers import download_papers
    from scripts.grobid_client import process_papers
    from scripts.visualizations import generate_all_visualizations

    project_root = os.path.dirname(os.path.abspath(__file__))
    papers_dir = os.path.join(project_root, "papers")
    output_dir = os.path.join(project_root, "output")

    # Step 1: Download papers
    print("=" * 60)
    print("STEP 1: DOWNLOAD PAPERS")
    print("=" * 60)
    if args.skip_download:
        print("Skipping download (--skip-download flag set).\n")
    else:
        downloaded = download_papers(papers_dir)
        if not downloaded:
            print("ERROR: No papers were downloaded. Exiting.")
            sys.exit(1)
        print()

    # Step 2: Process with GROBID
    print("=" * 60)
    print("STEP 2: PROCESS PAPERS WITH GROBID")
    print("=" * 60)
    results = process_papers(papers_dir)
    if not results:
        print("ERROR: No papers were processed. Is GROBID running?")
        print(f"Start GROBID: docker run --rm -p 8070:8070 lfoppiano/grobid:0.8.1")
        sys.exit(1)
    print()

    # Step 3: Generate visualizations
    print("=" * 60)
    print("STEP 3: GENERATE VISUALIZATIONS")
    print("=" * 60)
    outputs = generate_all_visualizations(results, output_dir)
    
    # Final summary
    print("\n" + "=" * 60)
    print("PIPELINE COMPLETE")
    print("=" * 60)
    print(f"\nProcessed {len(results)} papers.")
    print(f"\nOutput files:")
    for key, path in outputs.items():
        if path:
            print(f"  - {key}: {path}")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
