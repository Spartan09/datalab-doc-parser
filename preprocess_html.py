import os
from collections import Counter

from bs4 import BeautifulSoup
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


def detect_repetitive_headers(soup, threshold_count=2):
    """
    Automatically detect headers that appear too frequently in the document.

    Args:
        soup: BeautifulSoup object
        threshold_count: If a header appears more than this many times, flag it as repetitive

    Returns:
        List of repetitive header texts to remove
    """
    # Count all header occurrences in the entire document
    header_counter = Counter()

    # Look for all headers in the document
    headers = soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6"])

    for header in headers:
        text = header.get_text(strip=True)
        if text:  # Only count non-empty headers
            header_counter[text] += 1

    # Find headers that appear too frequently
    repetitive_headers = []
    for text, count in header_counter.items():
        if count > threshold_count:
            repetitive_headers.append(text)

    return repetitive_headers


def preprocess_html(
    input_html_path,
    output_html_path,
    auto_detect=True,
    threshold=0.5,
    custom_excludes=None,
    verbose=True,
):
    """
    Preprocess HTML to remove repetitive headers and unwanted content.

    Args:
        input_html_path: Path to input HTML file
        output_html_path: Path to save processed HTML
        auto_detect: Whether to auto-detect repetitive headers
        threshold: Threshold ratio for auto-detection (0.5 = appears on 50%+ of pages)
        custom_excludes: List of exact text matches to remove
        verbose: Print information about what was removed
    """
    # Read the HTML file
    with open(input_html_path, "r", encoding="utf-8") as file:
        html_content = file.read()

    soup = BeautifulSoup(html_content, "lxml")

    # Collect all texts to exclude
    exclude_texts = set()

    # Auto-detect repetitive headers
    if auto_detect:
        repetitive = detect_repetitive_headers(soup, threshold_count=int(threshold))
        exclude_texts.update(repetitive)

        if verbose and repetitive:
            print(f"\n🔍 Auto-detected {len(repetitive)} repetitive header(s):")
            for text in repetitive:
                print(f"  - '{text}'")

    # Add custom excludes
    if custom_excludes:
        exclude_texts.update(custom_excludes)
        if verbose:
            print(f"\n📋 Custom exclusions: {len(custom_excludes)}")
            for text in custom_excludes:
                print(f"  - '{text}'")

    # Remove the identified elements
    removed_count = 0
    if exclude_texts:
        for tag in soup.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p"]):
            text = tag.get_text(strip=True)
            if text in exclude_texts:
                tag.decompose()
                removed_count += 1

    if verbose:
        print(f"\n✨ Removed {removed_count} element(s)")

    # Save processed HTML
    with open(output_html_path, "w", encoding="utf-8") as file:
        file.write(str(soup))

    if verbose:
        print(f"✅ Preprocessed HTML saved to: {output_html_path}\n")

    return exclude_texts


def parse_env_list(env_value):
    """
    Parse a comma-separated list from environment variable.
    Supports formats like: "text1,text2,text3" or "text1|text2|text3"
    """
    if not env_value:
        return []

    # Support both comma and pipe separators
    separator = "|" if "|" in env_value else ","
    items = [item.strip() for item in env_value.split(separator)]
    return [item for item in items if item]  # Filter out empty strings


def main():
    # Load configuration from environment variables
    input_html = os.getenv("HTML_FILE_PATH", "output_folder/output.html")
    output_html = os.getenv(
        "PREPROCESSED_HTML_PATH", "output_folder/output_preprocessed.html"
    )

    # Auto-detection settings
    auto_detect = os.getenv("AUTO_DETECT_REPETITIVE", "true").lower() == "true"
    threshold = float(os.getenv("REPETITIVE_THRESHOLD", "0.5"))

    # Custom exclusions (comma or pipe separated)
    custom_excludes_str = os.getenv("EXCLUDE_TEXTS", "")
    custom_excludes = parse_env_list(custom_excludes_str)

    # Verbosity
    verbose = os.getenv("VERBOSE", "true").lower() == "true"

    if not os.path.exists(input_html):
        raise FileNotFoundError(f"HTML file not found: {input_html}")

    print(f"🔧 Preprocessing HTML file: {input_html}")
    print(f"   Auto-detect: {auto_detect} (threshold: {threshold})")

    preprocess_html(
        input_html_path=input_html,
        output_html_path=output_html,
        auto_detect=auto_detect,
        threshold=threshold,
        custom_excludes=custom_excludes,
        verbose=verbose,
    )


if __name__ == "__main__":
    main()
