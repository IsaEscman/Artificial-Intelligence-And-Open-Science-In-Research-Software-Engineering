"""
GROBID Client - Processes PDF articles using GROBID's TEI XML extraction.

This module sends PDF files to a running GROBID server and parses the
resulting TEI XML to extract structured information:
- Article titles
- Abstracts
- Figures and their captions
- URLs/links found in the text

GROBID (GeneRation Of BIbliographic Data) is a machine learning library
for extracting structured information from scholarly documents.

Requirements:
    A running GROBID server (default: http://localhost:8070)
    Start with Docker: docker run --rm -p 8070:8070 lfoppiano/grobid:0.8.1

Usage:
    from scripts.grobid_client import process_papers
    results = process_papers("papers/")
"""

import os
import re
import requests
from lxml import etree

# GROBID server URL (can be overridden via environment variable)
GROBID_URL = os.environ.get("GROBID_URL", "http://localhost:8070")

# TEI XML namespace
TEI_NS = {"tei": "http://www.tei-c.org/ns/1.0"}


def call_grobid(pdf_path, service="processFulltextDocument"):
    """Send a PDF to GROBID and return the TEI XML response.
    
    Args:
        pdf_path (str): Path to the PDF file.
        service (str): GROBID service endpoint to use.
        
    Returns:
        str: TEI XML string returned by GROBID, or None on failure.
    """
    url = f"{GROBID_URL}/api/{service}"
    
    with open(pdf_path, "rb") as f:
        files = {"input": (os.path.basename(pdf_path), f, "application/pdf")}
        params = {
            "consolidateHeader": "1",
            "includeRawAffiliations": "1",
        }
        try:
            response = requests.post(url, files=files, data=params, timeout=120)
            if response.status_code == 200:
                return response.text
            else:
                print(f"  GROBID error for {pdf_path}: HTTP {response.status_code}")
                return None
        except requests.exceptions.ConnectionError:
            print(f"  ERROR: Cannot connect to GROBID at {GROBID_URL}.")
            print(f"  Please start GROBID: docker run --rm -p 8070:8070 lfoppiano/grobid:0.8.1")
            return None
        except Exception as e:
            print(f"  ERROR processing {pdf_path}: {e}")
            return None


def parse_title(root):
    """Extract paper title from TEI XML.
    
    Args:
        root: lxml Element root of the TEI XML.
        
    Returns:
        str: The paper title, or "Unknown Title" if not found.
    """
    title_elem = root.find(".//tei:titleStmt/tei:title[@type='main']", TEI_NS)
    if title_elem is None:
        title_elem = root.find(".//tei:titleStmt/tei:title", TEI_NS)
    if title_elem is not None and title_elem.text:
        return title_elem.text.strip()
    return "Unknown Title"


def parse_abstract(root):
    """Extract abstract text from TEI XML.
    
    Args:
        root: lxml Element root of the TEI XML.
        
    Returns:
        str: The abstract text, or empty string if not found.
    """
    abstract_elem = root.find(".//tei:profileDesc/tei:abstract", TEI_NS)
    if abstract_elem is not None:
        # Get all text content within the abstract element
        text_parts = abstract_elem.itertext()
        abstract = " ".join(t.strip() for t in text_parts if t.strip())
        return abstract
    return ""


def count_figures(root):
    """Count the number of figures in the TEI XML.
    
    Args:
        root: lxml Element root of the TEI XML.
        
    Returns:
        int: Number of figures found.
    """
    figures = root.findall(".//tei:figure", TEI_NS)
    # Filter to only include actual figures (not tables)
    figure_count = 0
    for fig in figures:
        fig_type = fig.get("type", "")
        if fig_type != "table":
            figure_count += 1
    return figure_count


def extract_links(root, tei_xml_text=""):
    """Extract URLs/links from TEI XML.
    
    Looks for:
    - ptr elements with target attributes
    - ref elements with target attributes containing URLs
    - URLs found in the raw text via regex
    
    Args:
        root: lxml Element root of the TEI XML.
        tei_xml_text (str): Raw TEI XML text for regex-based URL extraction.
        
    Returns:
        list[str]: Deduplicated list of URLs found.
    """
    links = set()

    # 1. Extract from <ptr> elements
    for ptr in root.findall(".//tei:ptr", TEI_NS):
        target = ptr.get("target", "")
        if target and (target.startswith("http") or target.startswith("ftp")):
            links.add(target)

    # 2. Extract from <ref> elements
    for ref in root.findall(".//tei:ref", TEI_NS):
        target = ref.get("target", "")
        if target and (target.startswith("http") or target.startswith("ftp")):
            links.add(target)

    # 3. Regex fallback on raw XML text
    if tei_xml_text:
        url_pattern = r'https?://[^\s<>"\')\]},;]+'
        for match in re.findall(url_pattern, tei_xml_text):
            # Clean trailing punctuation
            clean = match.rstrip(".")
            links.add(clean)

    return sorted(links)


def process_single_paper(pdf_path):
    """Process a single PDF through GROBID and extract structured data.
    
    Args:
        pdf_path (str): Path to the PDF file.
        
    Returns:
        dict or None: Dictionary with keys: filename, title, abstract,
                      num_figures, links. Returns None on failure.
    """
    print(f"Processing: {os.path.basename(pdf_path)}")
    tei_xml = call_grobid(pdf_path)
    
    if tei_xml is None:
        return None

    try:
        root = etree.fromstring(tei_xml.encode("utf-8"))
    except etree.XMLSyntaxError as e:
        print(f"  XML parsing error: {e}")
        return None

    title = parse_title(root)
    abstract = parse_abstract(root)
    num_figures = count_figures(root)
    links = extract_links(root, tei_xml)

    result = {
        "filename": os.path.basename(pdf_path),
        "title": title,
        "abstract": abstract,
        "num_figures": num_figures,
        "links": links,
    }

    print(f"  Title: {title}")
    print(f"  Abstract length: {len(abstract)} chars")
    print(f"  Figures: {num_figures}")
    print(f"  Links: {len(links)}")

    return result


def process_papers(papers_dir="papers"):
    """Process all PDF files in a directory through GROBID.
    
    Args:
        papers_dir (str): Directory containing PDF files.
        
    Returns:
        list[dict]: List of result dictionaries from process_single_paper.
    """
    if not os.path.isdir(papers_dir):
        print(f"ERROR: Directory '{papers_dir}' does not exist.")
        print("Run 'python scripts/download_papers.py' first.")
        return []

    pdf_files = sorted([
        os.path.join(papers_dir, f)
        for f in os.listdir(papers_dir)
        if f.lower().endswith(".pdf")
    ])

    if not pdf_files:
        print(f"No PDF files found in '{papers_dir}'.")
        return []

    print(f"Found {len(pdf_files)} PDF files. Processing with GROBID...\n")

    results = []
    for pdf_path in pdf_files:
        result = process_single_paper(pdf_path)
        if result:
            results.append(result)

    print(f"\nSuccessfully processed {len(results)}/{len(pdf_files)} papers.")
    return results


if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    papers_dir = os.path.join(project_root, "papers")
    results = process_papers(papers_dir)
    
    if results:
        print("\n=== SUMMARY ===")
        for r in results:
            print(f"\n{r['title']}")
            print(f"  Figures: {r['num_figures']}")
            print(f"  Links: {len(r['links'])}")
