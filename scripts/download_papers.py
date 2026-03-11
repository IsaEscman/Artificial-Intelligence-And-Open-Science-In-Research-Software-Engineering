"""
Paper Downloader - Downloads 10 open-access articles from PubMed Central (PMC).

This script downloads PDFs of open-access research articles from PMC's Open Access
subset via Europe PMC. The articles cover topics related to art, literature,
creative writing, and humanities.

Usage:
    python scripts/download_papers.py

Output:
    PDFs saved to the papers/ directory.
"""

import os
import requests
import time
import sys


# 10 open-access articles from PubMed Central (PMC) - Open Access subset
# Topics: art therapy, literature, creative writing, and humanities.
# All PDFs are served directly from Europe PMC (no SSL issues).
PAPERS = [
    {
        "pmcid": "PMC4127644",
        "title": "A literary analysis of global female identity, health, and equity",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC4127644&blobtype=pdf"
    },
    {
        "pmcid": "PMC9755971",
        "title": "Framing of COVID-19 safety protocols in Kusaal musical health communication: Language and literary analysis",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC9755971&blobtype=pdf"
    },
    {
        "pmcid": "PMC11814171",
        "title": "Exploring nature-based art therapy: a scoping review",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC11814171&blobtype=pdf"
    },
    {
        "pmcid": "PMC12469468",
        "title": "Systematic Literature Review of the Effectiveness of Art Therapy for Patients with Depressive Disorder",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12469468&blobtype=pdf"
    },
    {
        "pmcid": "PMC12484779",
        "title": "Cognitive and neural mechanisms of mental imagery supporting creative cognition",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12484779&blobtype=pdf"
    },
    {
        "pmcid": "PMC12652869",
        "title": "The Effectiveness of Art Therapy on Children and Adolescents with ASD: A Systematic Review",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12652869&blobtype=pdf"
    },
    {
        "pmcid": "PMC12862474",
        "title": "Healing potential of art therapy: a narrative review of neuro-psycho-cultural mechanisms in mental health",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12862474&blobtype=pdf"
    },
    {
        "pmcid": "PMC12864931",
        "title": "Enhancing creative writing through AI-powered co-creation with cognitive and emotional outcomes",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12864931&blobtype=pdf"
    },
    {
        "pmcid": "PMC12824279",
        "title": "Divergent creativity in humans and large language models",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12824279&blobtype=pdf"
    },
    {
        "pmcid": "PMC12444631",
        "title": "The effectiveness of art therapy on motor function in Parkinson disease: a systematic review and meta-analysis",
        "url": "https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC12444631&blobtype=pdf"
    },
]



def download_papers(output_dir="papers"):
    """Download the predefined open-access PDFs from Europe PMC.
    
    Args:
        output_dir (str): Directory to store the downloaded PDFs.
        
    Returns:
        list[str]: List of paths to successfully downloaded PDF files.
    """
    os.makedirs(output_dir, exist_ok=True)
    downloaded = []

    for paper in PAPERS:
        filename = f"{paper['pmcid']}.pdf"
        filepath = os.path.join(output_dir, filename)

        if os.path.exists(filepath) and os.path.getsize(filepath) > 10000:
            print(f"[SKIP] {filename} already exists.")
            downloaded.append(filepath)
            continue

        print(f"[DOWNLOADING] {paper['title']} ({paper['pmcid']})...")
        try:
            response = requests.get(paper["url"], timeout=60,
                                    headers={"User-Agent": "Mozilla/5.0 (academic research)"})
            if response.status_code == 200 and len(response.content) > 10000:
                with open(filepath, "wb") as f:
                    f.write(response.content)
                print(f"  -> Saved to {filepath} ({len(response.content)} bytes)")
                downloaded.append(filepath)
            else:
                print(f"  -> FAILED: status={response.status_code}, size={len(response.content)}")
        except Exception as e:
            print(f"  -> ERROR: {e}")

        time.sleep(2)  # Be polite to the server

    print(f"\nDownloaded {len(downloaded)}/{len(PAPERS)} papers.")
    return downloaded


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    output = os.path.join(project_root, "papers")
    download_papers(output)
