import os
from dotenv import load_dotenv
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential

load_dotenv()

client = SearchClient(
    endpoint=os.getenv("SEARCH_ENDPOINT"),
    index_name=os.getenv("SEARCH_INDEX"),
    credential=AzureKeyCredential(os.getenv("SEARCH_KEY"))
)

results = list(client.search("*"))

print(f"Found {len(results)} results")

for result in results:
    print("TITLE:", result["title"])
    print("CATEGORY:", result["category"])
    print("CONTENT:", result["content"][:300])
    print("-" * 50)