import re
import sqlite3

from pathlib import Path
from docx import Document
from pypdf import PdfReader


BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge-base"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "knowledge.db"

CHUNK_SIZE = 1800
CHUNK_OVERLAP = 200


def read_document(filepath):

    extension = filepath.suffix.lower()

    if extension == ".md":

        return filepath.read_text(
            encoding="utf-8-sig"
        )

    elif extension == ".pdf":

        reader = PdfReader(filepath)

        pages = []

        for page in reader.pages:

            text = page.extract_text()

            if text:
                pages.append(text)

        return "\n\n".join(pages)

    elif extension == ".docx":

        document = Document(filepath)

        paragraphs = []

        for paragraph in document.paragraphs:

            text = paragraph.text.strip()

            if text:

                if paragraph.style.name.startswith("Heading"):
                    text = "## " + text

                paragraphs.append(text)

        for table in document.tables:

            for row in table.rows:

                values = [
                    cell.text.strip()
                    for cell in row.cells
                ]

                paragraphs.append(" | ".join(values))

        return "\n\n".join(paragraphs)

    return ""


def split_sections(text):

    sections = []

    heading = "Overview"
    lines = []

    for line in text.splitlines():

        if re.match(r"^#{1,6}\s+", line):

            if lines:

                content = "\n".join(lines).strip()

                if content:
                    sections.append((heading, content))

            heading = line.lstrip("#").strip()
            lines = []

        else:

            lines.append(line)

    if lines:

        content = "\n".join(lines).strip()

        if content:
            sections.append((heading, content))

    return sections


def split_chunks(text):

    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):

        end = min(
            start + CHUNK_SIZE,
            len(text)
        )

        if end < len(text):

            space = text.rfind(
                " ",
                start + CHUNK_SIZE // 2,
                end
            )

            if space > start:
                end = space

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(
            start + 1,
            end - CHUNK_OVERLAP
        )

    return chunks


def get_category(filename):

    personal_files = {
        "resume.docx",
        "career_story.md",
        "certifications.md",
        "homelab.md",
        "interview_profile.md",
        "linkedin_profile.md",
        "star_stories.md"
    }

    if filename.lower() in personal_files:
        return "personal"

    return "technical"


def build_index():

    if not KNOWLEDGE_DIR.exists():

        raise FileNotFoundError(
            "Knowledge base folder not found."
        )

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    records = []
    total_documents = 0

    for filepath in sorted(KNOWLEDGE_DIR.iterdir()):

        if not filepath.is_file():
            continue

        if filepath.suffix.lower() not in {
            ".md", ".pdf", ".docx"
        }:
            continue

        text = read_document(filepath)

        if not text.strip():

            raise ValueError(
                f"No readable content: {filepath.name}"
            )

        sections = split_sections(text)

        document_chunks = 0

        for heading, content in sections:

            chunks = split_chunks(content)

            for chunk in chunks:

                records.append(
                    (
                        filepath.name,
                        heading,
                        get_category(filepath.name),
                        chunk
                    )
                )

                document_chunks += 1

        if document_chunks == 0:

            raise ValueError(
                f"No chunks created: {filepath.name}"
            )

        total_documents += 1

        print(
            f"Indexed: {filepath.name} "
            f"({document_chunks} chunks)"
        )

    if not records:

        raise ValueError(
            "No documents available for indexing."
        )

    connection = sqlite3.connect(DB_PATH)

    try:

        with connection:

            connection.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS
                knowledge USING fts5(
                    source,
                    heading,
                    category UNINDEXED,
                    content,
                    tokenize='unicode61'
                )
                """
            )

            connection.execute(
                "DELETE FROM knowledge"
            )

            connection.executemany(
                """
                INSERT INTO knowledge
                (source, heading, category, content)
                VALUES (?, ?, ?, ?)
                """,
                records
            )

    finally:

        connection.close()

    print("\nIndexing completed.")
    print(f"Total documents: {total_documents}")
    print(f"Total chunks: {len(records)}")
    print(f"Database location: {DB_PATH}")


if __name__ == "__main__":

    build_index()