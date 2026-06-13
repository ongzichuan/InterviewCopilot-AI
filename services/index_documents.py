import os
import uuid
from dotenv import load_dotenv
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from pypdf import PdfReader

load_dotenv()

endpoint = os.getenv("SEARCH_ENDPOINT")
key = os.getenv("SEARCH_KEY")
index_name = os.getenv("SEARCH_INDEX")

client = SearchClient(
    endpoint=endpoint,
    index_name=index_name,
    credential=AzureKeyCredential(key)
)

documents = []

folder = "knowledge-base"

for filename in os.listdir(folder):

    filepath = os.path.join(folder, filename)

    # Markdown files
    if filename.lower().endswith(".md"):

        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        documents.append(
            {
                "id": str(uuid.uuid4()),
                "title": filename,
                "content": content,
                "category": "markdown"
            }
        )

        print(f"Indexed Markdown: {filename}")

    # PDF files
    elif filename.lower().endswith(".pdf"):

        try:
            reader = PdfReader(filepath)

            content = ""

            for page in reader.pages:
                page_text = page.extract_text()

                if page_text:
                    content += page_text + "\n"

            if content.strip():

                documents.append(
                    {
                        "id": str(uuid.uuid4()),
                        "title": filename,
                        "content": content,
                        "category": "pdf"
                    }
                )

                print(f"Indexed PDF: {filename}")

            else:
                print(f"Skipped Empty PDF: {filename}")

        except Exception as e:
            print(f"Error reading PDF {filename}: {e}")

print(f"\nTotal documents prepared: {len(documents)}")

if documents:

    result = client.upload_documents(documents)

    success_count = sum(
        1 for r in result if r.succeeded
    )

    print(f"\nSuccessfully uploaded: {success_count} documents")

else:

    print("\nNo documents found to upload.")