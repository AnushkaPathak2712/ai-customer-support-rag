import frontmatter
from pathlib import Path
from typing import List, Dict, Any
import re

def parse_markdown_file(filepath: Path) -> List[Dict[str, Any]]:
    """
    Parse a markdown file with frontmatter and split into sections by headings.
    Return a list of chunks, each with text, filename, heading path, and metadata.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        post = frontmatter.load(f)
    
    metadata = post.metadata
    content = post.content
    filename = filepath.name

    # Split by headings (lines starting with #)
    heading_pattern = re.compile(r'^(#{1,3})\s+(.*)$', re.MULTILINE)
    lines = content.split('\n')
    chunks = []
    current_heading = "Root"
    current_text = []
    
    for line in lines:
        match = heading_pattern.match(line)
        if match:
            # Save previous chunk if any
            if current_text:
                chunks.append({
                    "text": "\n".join(current_text).strip(),
                    "filename": filename,
                    "heading": current_heading,
                    "metadata": metadata
                })
            # Start new chunk
            current_heading = match.group(2)  # heading text
            current_text = [line]  # include heading line
        else:
            current_text.append(line)
    # Save last chunk
    if current_text:
        chunks.append({
            "text": "\n".join(current_text).strip(),
            "filename": filename,
            "heading": current_heading,
            "metadata": metadata
        })
    return chunks