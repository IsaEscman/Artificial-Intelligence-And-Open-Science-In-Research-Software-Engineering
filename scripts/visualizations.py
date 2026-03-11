"""
Visualization Module - Generates word cloud, figures chart, and links report.

This module creates three outputs:
1. Word cloud from paper abstracts
2. Bar chart showing number of figures per article
3. Text report of links found in each paper

All outputs are saved in the output/ directory.

Usage:
    from scripts.visualizations import generate_all_visualizations
    generate_all_visualizations(results)
"""

import os
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from wordcloud import WordCloud


# English stop words to exclude from word cloud
STOP_WORDS = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for",
    "of", "with", "by", "from", "as", "is", "was", "are", "were", "been",
    "be", "have", "has", "had", "do", "does", "did", "will", "would",
    "could", "should", "may", "might", "shall", "can", "need", "must",
    "it", "its", "this", "that", "these", "those", "he", "she", "they",
    "we", "you", "i", "me", "my", "our", "your", "his", "her", "their",
    "which", "what", "who", "whom", "where", "when", "how", "why", "not",
    "no", "nor", "if", "then", "than", "so", "such", "both", "each",
    "all", "any", "few", "more", "most", "other", "some", "only", "same",
    "also", "into", "over", "after", "before", "between", "through",
    "during", "about", "up", "out", "off", "down", "very", "just",
    "even", "well", "back", "there", "here", "however", "although",
    "while", "since", "because", "et", "al", "fig", "figure", "table",
    "using", "used", "use", "based", "one", "two", "new", "many",
    "among", "across", "within", "without",
}


def generate_wordcloud(results, output_dir="output"):
    """Generate a word cloud from the abstracts of all papers.
    
    Args:
        results (list[dict]): List of paper analysis results, each with an 'abstract' key.
        output_dir (str): Directory to save the output image.
        
    Returns:
        str: Path to the saved word cloud image.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Combine all abstracts
    all_abstracts = " ".join(r["abstract"] for r in results if r.get("abstract"))
    
    if not all_abstracts.strip():
        print("WARNING: No abstract text found. Cannot generate word cloud.")
        return None

    wc = WordCloud(
        width=1200,
        height=600,
        max_words=100,
        background_color="white",
        colormap="jet",
        stopwords=STOP_WORDS,
        collocations=False,
        min_font_size=10,
    )
    wc.generate(all_abstracts)

    filepath = os.path.join(output_dir, "wordcloud_abstracts.png")
    
    fig, ax = plt.subplots(figsize=(14, 7))
    ax.imshow(wc, interpolation="bilinear")
    ax.set_title("Word Cloud from Paper Abstracts", fontsize=16, fontweight="bold", pad=15)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"Word cloud saved to: {filepath}")
    return filepath


def generate_figures_chart(results, output_dir="output"):
    """Generate a bar chart showing the number of figures per article.
    
    Args:
        results (list[dict]): List of paper analysis results, each with 
                              'title' and 'num_figures' keys.
        output_dir (str): Directory to save the output image.
        
    Returns:
        str: Path to the saved chart image.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Prepare data - shorten titles for readability
    titles = []
    for r in results:
        title = r["title"]
        if len(title) > 40:
            title = title[:37] + "..."
        titles.append(title)
    
    figures = [r["num_figures"] for r in results]

    # Create bar chart
    fig, ax = plt.subplots(figsize=(12, 7))
    bars = ax.barh(range(len(titles)), figures, color=plt.cm.winter(
        [i / max(len(titles) - 1, 1) for i in range(len(titles))]
    ))
    
    ax.set_yticks(range(len(titles)))
    ax.set_yticklabels(titles, fontsize=9)
    ax.set_xlabel("Number of Figures", fontsize=12)
    ax.set_title("Number of Figures per Article", fontsize=14, fontweight="bold", pad=15)
    ax.invert_yaxis()  # Top to bottom order

    # Add value labels on bars
    for i, (bar, val) in enumerate(zip(bars, figures)):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                str(val), va="center", fontsize=10, fontweight="bold")

    plt.tight_layout()
    filepath = os.path.join(output_dir, "figures_per_article.png")
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"Figures chart saved to: {filepath}")
    return filepath


def generate_links_report(results, output_dir="output"):
    """Generate a report listing all links found in each paper.
    
    Produces a text file.
    
    Args:
        results (list[dict]): List of paper analysis results, each with 
                              'title', 'filename', and 'links' keys.
        output_dir (str): Directory to save the output file.
    Returns:
        str: Path to the saved text file.
    """
    os.makedirs(output_dir, exist_ok=True)

    # Text report
    txt_path = os.path.join(output_dir, "links_per_paper.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("LINKS FOUND IN EACH PAPER\n")
        f.write("=" * 80 + "\n\n")
        
        total_links = 0
        for r in results:
            f.write(f"Paper: {r['title']}\n")
            f.write(f"File:  {r['filename']}\n")
            f.write(f"Links found: {len(r['links'])}\n")
            f.write("-" * 60 + "\n")
            
            if r["links"]:
                for i, link in enumerate(r["links"], 1):
                    f.write(f"  {i:3d}. {link}\n")
            else:
                f.write("  (No links found)\n")
            
            f.write("\n")
            total_links += len(r["links"])
        
        f.write("=" * 80 + "\n")
        f.write(f"TOTAL: {total_links} links across {len(results)} papers\n")
        f.write("=" * 80 + "\n")


    print(f"Links report (text) saved to: {txt_path}")
    return txt_path


def generate_all_visualizations(results, output_dir="output"):
    """Generate all visualizations and reports from paper analysis results.
    
    Args:
        results (list[dict]): List of paper analysis results from GROBID processing.
        output_dir (str): Directory to save all outputs.
        
    Returns:
        dict: Paths to all generated files.
    """
    print("\n" + "=" * 60)
    print("GENERATING VISUALIZATIONS")
    print("=" * 60 + "\n")

    outputs = {}
    
    outputs["wordcloud"] = generate_wordcloud(results, output_dir)
    outputs["figures_chart"] = generate_figures_chart(results, output_dir)
    txt_path = generate_links_report(results, output_dir)
    outputs["links_txt"] = txt_path

    # Also save the full results as JSON for reproducibility
    results_path = os.path.join(output_dir, "analysis_results.json")
    with open(results_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    outputs["full_results"] = results_path
    print(f"Full results saved to: {results_path}")

    print("\n" + "=" * 60)
    print("ALL VISUALIZATIONS GENERATED SUCCESSFULLY")
    print("=" * 60)
    
    return outputs
