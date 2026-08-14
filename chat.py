from src.retriever import retrieve


def main():
    while True:

        query = input(
            "\nQuestion: "
        ).strip()

        if query.lower() in {
            "exit",
            "quit",
        }:
            break

        results = retrieve(
            query,
            top_k=5,
        )

        print(
            "\nRETRIEVED CHUNKS"
        )

        print(
            "=" * 80
        )

        for rank, result in enumerate(
            results,
            start=1,
        ):

            payload = result.payload

            print(
                f"\nRank: {rank}"
            )

            print(
                f"Score: {result.score:.4f}"
            )

            print(
                f"Pages: "
                f"{payload['page_start']} - "
                f"{payload['page_end']}"
            )

            print(
                "Heading:",
                " > ".join(
                    payload["heading_path"]
                ),
            )

            print(
                "\nText:"
            )

            print(
                payload["text"][:1500]
            )

            print(
                "\n" + "-" * 80
            )


if __name__ == "__main__":
    main()