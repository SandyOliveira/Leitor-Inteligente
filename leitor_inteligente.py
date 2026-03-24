import re
import faiss
import fitz
import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import pipeline

# Modelo para embeddings
modelo_emb = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# Modelo gerador de resposta
modelo_gerador = pipeline(
    "text2text-generation",
    model="google/flan-t5-large",
    device=-1  # CPU
)

index = None
blocos = None


def ler_pdf(caminho):
    doc = fitz.open(caminho)
    texto = ""
    for pagina in doc:
        texto += pagina.get_text()
    return texto


def limpar_texto(texto):
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def dividir_em_blocos(texto, tamanho=600, sobreposicao=150):
    blocos_locais = []
    inicio = 0

    while inicio < len(texto):
        fim = inicio + tamanho
        bloco = texto[inicio:fim]
        blocos_locais.append(bloco.strip())
        inicio += tamanho - sobreposicao

    return blocos_locais


def criar_indice(novos_blocos):
    global index, blocos

    blocos = novos_blocos

    embeddings = modelo_emb.encode(blocos, convert_to_numpy=True)
    embeddings = np.array(embeddings).astype("float32")

    faiss.normalize_L2(embeddings)

    dimension = embeddings.shape[1]
    index = faiss.IndexFlatIP(dimension)
    index.add(embeddings)


def buscar_contexto(pergunta, top_k=3):
    global index, blocos

    if index is None or blocos is None:
        return None

    pergunta_emb = modelo_emb.encode([pergunta], convert_to_numpy=True)
    pergunta_emb = np.array(pergunta_emb).astype("float32")

    faiss.normalize_L2(pergunta_emb)

    distancias, indices = index.search(pergunta_emb, top_k)

    trechos = []
    for i in indices[0]:
        if 0 <= i < len(blocos):
            trechos.append(blocos[i])

    return "\n\n".join(trechos)


def responder(pergunta):
    contexto = buscar_contexto(pergunta)

    if contexto is None:
        return "Nenhum PDF foi carregado ainda. Anexe um arquivo PDF primeiro."

    prompt = f"""
Você é um assistente técnico.
Responda SOMENTE com base no texto fornecido.
Se não houver informação suficiente, diga exatamente:
"Essa informação não está descrita no manual."

TEXTO:
{contexto}

PERGUNTA:
{pergunta}
"""

    resposta = modelo_gerador(
        prompt,
        max_length=180,
        do_sample=False
    )[0]["generated_text"]

    return resposta.strip()
