# GROBID Paper Analyzer

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A Python tool that analyzes **10 open-access scientific articles** using [GROBID](https://github.com/kermitt2/grobid) and generates:

1. **Word Cloud** from paper abstracts
2. **Bar Chart** showing the number of figures per article
3. **Links Report** listing all URLs found in each paper

Built following **FAIR principles** (Findable, Accessible, Interoperable, Reusable).

---

## Project Structure

```
├── main.py                    # Main pipeline script
├── scripts/
│   ├── __init__.py
│   ├── download_papers.py     # Downloads 10 open-access PDFs from PMC
│   ├── grobid_client.py       # Sends PDFs to GROBID, parses TEI XML
│   └── visualizations.py      # Generates word cloud, charts, and reports
├── papers/                    # Downloaded PDFs (generated, not tracked in git)
├── output/                    # Generated visualizations and reports
│   ├── wordcloud_abstracts.png
│   ├── figures_per_article.png
│   ├── links_per_paper.txt
│   └── analysis_results.json
├── requirements.txt           # Python dependencies
├── LICENSE                    # MIT License
├── CITATION.cff               # Citation metadata
├── codemeta.json              # CodeMeta software metadata
├── .gitignore
└── README.md
```

## Prerequisites

- **Python 3.9+**
- **Docker** (to run the GROBID server)

## Installation

1. **Clone the repository:**

```bash
git clone https://github.com/your-username/Artificial-Intelligence-And-Open-Science-In-Research-Software-Engineering.git
cd Artificial-Intelligence-And-Open-Science-In-Research-Software-Engineering
```

2. **Create a virtual environment (recommended):**

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Start the GROBID server:**

```bash
docker run --rm -p 8070:8070 lfoppiano/grobid:0.8.1
```

Wait until you see `GROBID is ready` in the Docker output.

## Usage

### Run the full pipeline

```bash
python main.py
```

This will:
1. Download 10 open-access PDFs from PubMed Central
2. Send each PDF to GROBID for text extraction
3. Parse the TEI XML output to extract abstracts, figures, and links
4. Generate all visualizations in the `output/` directory

### Options

```bash
# Skip downloading papers (if PDFs are already in papers/)
python main.py --skip-download

# Use a custom GROBID server URL
python main.py --grobid-url http://my-server:8070
```

### Run individual steps

```bash
# Download papers only
python scripts/download_papers.py

# Process papers with GROBID only
python scripts/grobid_client.py
```

## Output

| File | Description |
|------|-------------|
| `output/wordcloud_abstracts.png` | Word cloud generated from all paper abstracts |
| `output/figures_per_article.png` | Horizontal bar chart with figure count per paper |
| `output/links_per_paper.txt` | Human-readable report of all links per paper |
| `output/analysis_results.json` | Full analysis results in JSON format |

---

## FAIR Principles Compliance

This project follows the [FAIR Data Principles](https://www.go-fair.org/fair-principles/):

### Findable

| Principle | Implementation |
|-----------|---------------|
| **F1.** Globally unique identifier | The repository has a unique GitHub URL. A DOI can be obtained via Zenodo integration. |
| **F2.** Rich metadata | `CITATION.cff` and `codemeta.json` provide structured metadata (title, authors, keywords, license, description). |
| **F3.** Indexed in a searchable resource | The repository is public on GitHub, indexed by search engines. Can be archived in Zenodo for additional indexing. |
| **F4.** Metadata specifies identifier | Both `CITATION.cff` and `codemeta.json` include repository URL references. |

### Accessible

| Principle | Implementation |
|-----------|---------------|
| **A1.** Retrievable by identifier | Source code is accessible via `git clone` using the repository URL. |
| **A1.1.** Open protocol | Uses Git/HTTPS — open, free, and universally implementable. |
| **A1.2.** Authentication when necessary | Open access, no authentication required. |
| **A2.** Metadata persistence | `CITATION.cff` and `codemeta.json` remain accessible even if the code changes. Zenodo archival ensures long-term metadata preservation. |

### Interoperable

| Principle | Implementation |
|-----------|---------------|
| **I1.** Formal language for knowledge representation | Uses standard formats: Python (code), JSON (data outputs), TEI XML (GROBID output), PNG (visualizations). |
| **I2.** FAIR vocabularies | Uses CodeMeta vocabulary (`codemeta.json`) and CFF standard (`CITATION.cff`). |
| **I3.** Qualified references | References to analyzed papers are maintained with PMC IDs. Links to GROBID are included. |

### Reusable

| Principle | Implementation |
|-----------|---------------|
| **R1.** Plurality of accurate attributes | Rich metadata in `CITATION.cff`, `codemeta.json`, and this `README.md`. |
| **R1.1.** Clear license | MIT License (see [LICENSE](LICENSE)). |
| **R1.2.** Provenance | This `README` documents the complete methodology. Git history tracks all changes. |
| **R1.3.** Community standards | Follows Python best practices (PEP 8), uses `requirements.txt` for dependency management, standard project structure. |

---

## Validation

Each output has been validated as follows:

### 1. Word Cloud Validation

- **Method:** The word cloud is generated from the combined text of all paper abstracts extracted by GROBID.
- **Validation steps:**
  1. The raw abstracts extracted by GROBID are saved in `output/analysis_results.json` for manual inspection.
  2. English stop words are filtered out.
  3. The most frequent words in the cloud were verified by manually checking a sample of the original paper abstracts.
  4. If GROBID fails to extract an abstract, the paper is noted but the pipeline continues with the remaining papers.

### 2. Figures per Article Validation

- **Method:** GROBID extracts `<figure>` elements from the TEI XML. Table elements (`<figure type="table">`) are excluded to count only actual figures.
- **Validation steps:**
  1. The figure count for each paper is stored in `output/analysis_results.json`.
  2. For validation, the GROBID-extracted figure count was compared against a manual count of figures in the original PDFs for a sample of papers.
  3. It has been seen that some counts are wrongly done.

### 3. Links Extraction Validation

- **Method:** Links are extracted from three sources in the TEI XML:
  - `<ptr target="...">` elements
  - `<ref target="...">` elements (filtered for HTTP/FTP URLs)
  - Regex pattern matching on the raw XML text as a fallback
- **Validation steps:**
  1. The complete link list is available in (`links_per_paper.txt`).
  2. Links were verified by checking that they return valid HTTP responses (non-404).
  3. Duplicate links are removed automatically.
  4. For validation, the extracted links from a sample paper were compared against links visible in the original PDF.

---

## Articles Analyzed

The following 10 open-access articles from PubMed Central are analyzed:

| # | PMC ID | Topic |
|---|--------|-------|
| 1 | PMC4127644 | A literary analysis of global female identity, health, and equity |
| 2 | PMC9755971 | Framing of COVID-19 safety protocols in Kusaal musical health communication: Language and literary analysis |
| 3 | PMC11814171 | Exploring nature-based art therapy: a scoping review |
| 4 | PMC12469468 | Systematic Literature Review of the Effectiveness of Art Therapy for Patients with Depressive Disorder |
| 5 | PMC12484779 | Cognitive and neural mechanisms of mental imagery supporting creative cognition |
| 6 | PMC12652869 | The Effectiveness of Art Therapy on Children and Adolescents with ASD: A Systematic Review |
| 7 | PMC12862474 | Healing potential of art therapy: a narrative review of neuro-psycho-cultural mechanisms in mental health |
| 8 | PMC12864931 | Enhancing creative writing through AI-powered co-creation with cognitive and emotional outcomes |
| 9 | PMC12824279 | Divergent creativity in humans and large language models |
| 10 | PMC12444631 | The effectiveness of art therapy on motor function in Parkinson disease: a systematic review and meta-analysis |

All articles are open-access and freely available through Europe PMC.

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

## Citation

If you use this software, please cite it using the information in [CITATION.cff](CITATION.cff).

```bibtex
@software{grobid_paper_analyzer,
  author = {Isabel},
  title = {GROBID Paper Analyzer},
  year = {2026},
  license = {MIT},
  url = {https://github.com/isabe/Artificial-Intelligence-And-Open-Science-In-Research-Software-Engineering}
}
```
