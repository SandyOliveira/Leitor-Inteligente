import os
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

from leitor_inteligente import (
    ler_pdf,
    limpar_texto,
    dividir_em_blocos,
    criar_indice,
    responder
)

app = Flask(__name__)

UPLOAD_FOLDER = "upload"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"status": "Nenhum arquivo enviado."}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"status": "Nenhum arquivo selecionado."}), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({"status": "Apenas arquivos PDF são permitidos."}), 400

    # Deixa o nome do arquivo seguro
    filename = secure_filename(file.filename)
    path = os.path.join(UPLOAD_FOLDER, filename)

    # Salva o arquivo
    file.save(path)

    try:
        # Processa o PDF
        text = ler_pdf(path)
        text = limpar_texto(text)
        blocks = dividir_em_blocos(text)
        criar_indice(blocks)

        return jsonify({"status": f"PDF '{filename}' carregado com sucesso!"})

    except Exception as e:
        return jsonify({"status": f"Erro ao processar o PDF: {str(e)}"}), 500


@app.route("/question", methods=["POST"])
def questions():
    try:
        data = request.get_json()

        if not data or "question" not in data:
            return jsonify({"resposta": "Pergunta não enviada corretamente."}), 400

        text_question = data["question"].strip()

        if not text_question:
            return jsonify({"resposta": "Digite uma pergunta válida."}), 400

        answer = responder(text_question)
        return jsonify({"resposta": answer})

    except Exception as e:
        return jsonify({"resposta": f"Erro ao responder a pergunta: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True)
