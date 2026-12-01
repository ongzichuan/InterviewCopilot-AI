import sqlite3

from services.rag_service import (
    DB_PATH,
    search_knowledge
)


def main():

    if not DB_PATH.exists():

        print("Knowledge database not found.")
        print("Run the indexing script first.")

        return

    connection = sqlite3.connect(DB_PATH)

    try:

        total_chunks = connection.execute(
            "SELECT COUNT(*) FROM knowledge"
        ).fetchone()[0]

        total_documents = connection.execute(
            """
            SELECT COUNT(DISTINCT source)
            FROM knowledge
            """
        ).fetchone()[0]

    finally:

        connection.close()

    print("LOCAL RAG SEARCH TEST")
    print("=" * 60)

    print(f"Database: {DB_PATH}")
    print(f"Total documents: {total_documents}")
    print(f"Total chunks: {total_chunks}")

    while True:

        question = input(
            "\nEnter a question (or exit): "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        results = search_knowledge(question)

        if not results:

            print("No matching knowledge found.")
            continue

        for number, result in enumerate(
            results,
            start=1
        ):

            print("\n" + "=" * 60)

            print(f"Result: {number}")
            print(f"Source: {result['source']}")
            print(f"Section: {result['heading']}")
            print(f"Category: {result['category']}")
            print(f"Score: {result['score']:.4f}")

            print("\nContent:")
            print(result["content"][:500])


if __name__ == "__main__":

    main()