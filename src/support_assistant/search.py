import argparse
from .config import load_settings
from .retrieval import Retriever

def main() -> None:
    parser = argparse.ArgumentParser(description="Buscar chunks de documentacion relevantes para la pregunta de soporte.")
    parser.add_argument("question", help="Pregunta de soporte del usuario")
    args = parser.parse_args()

    retriever = Retriever(load_settings())
    results = retriever.search(args.question)

    print(f"Pregunta: {args.question}")
    print(f"Resultados encontrados: {len(results)}")

    for index, result in enumerate(results, start=1):
        print(f"\n{index}. score={result.score:.4f} source={result.chunk.source}")
        print(result.chunk.text)


if __name__ == "__main__":
    main()
