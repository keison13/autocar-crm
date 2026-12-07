from sentence_transformers import SentenceTransformer

modelo_embedding = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
)


def gerar_embedding_veiculo(marca: str, modelo: str, detalhes: str) -> list[float]:
    texto = f"Carro {marca} {modelo}. Detalhes: {detalhes}"
    return modelo_embedding.encode(texto).tolist()


def gerar_embedding_texto(texto: str) -> list[float]:
    return modelo_embedding.encode(texto).tolist()
