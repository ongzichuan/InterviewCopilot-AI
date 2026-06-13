import os

from dotenv import load_dotenv
from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential

load_dotenv()

client = SearchClient(
    endpoint=os.getenv("SEARCH_ENDPOINT"),
    index_name=os.getenv("SEARCH_INDEX"),
    credential=AzureKeyCredential(
        os.getenv("SEARCH_KEY")
    )
)


def retrieve_context(question):

    results = client.search(
        search_text=question,
        top=3
    )

    context = ""

    for result in results:

        content = result.get(
            "content",
            ""
        )

        context += (
            "\n\n" +
            content[:1200]
        )

    return context