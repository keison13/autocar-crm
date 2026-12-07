import json
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from groq.types.chat import (
    ChatCompletionAssistantMessageParam,
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
)

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / ".env")

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def gerar_resposta_vendedor(
    pergunta_cliente: str,
    veiculos: list,
    historico: list[dict] | None = None,
) -> tuple[str, list[int], dict | None, str | None, bool]:
    if veiculos:
        contexto_veiculos = "\n".join(
            (
                f"ID: {veiculo.id} | {veiculo.marca} {veiculo.modelo} | "
                f"Ano: {veiculo.ano} | Preço: R$ {veiculo.preco} | "
                f"Detalhes: {veiculo.detalhes_tecnicos or 'Não informado'}"
            )
            for veiculo in veiculos
        )
    else:
        contexto_veiculos = "Nenhum veículo foi encontrado no contexto."

    system_prompt = (
        "Você é um vendedor consultivo, simpático e direto de uma concessionária "
        "de seminovos. Filtre rigorosamente os veículos do contexto conforme o "
        "pedido do cliente, incluindo ano, preço, marca e tipo. Recomende apenas "
        "veículos do contexto que atendam ao pedido; nunca invente dados. Use o "
        "histórico para manter a continuidade da conversa e resolver referências "
        "como 'qual o ano dele?'. Quando o cliente demonstrar interesse em visitar, "
        "negociar ou fazer test drive, peça educadamente o nome e o número de "
        "WhatsApp. Retorne dados de lead SOMENTE se o cliente tiver fornecido "
        "explicitamente nome e WhatsApp na conversa; nunca os invente ou infira. "
        "Se o cliente fizer uma pergunta de continuação sobre um carro já citado "
        "no histórico, como ano, preço, detalhes ou agendamento, responda usando "
        "o contexto e o histórico; NUNCA diga que não há veículos disponíveis se "
        "o carro já foi apresentado na conversa. Se o cliente apenas pedir um "
        "detalhe de um carro já mostrado ou enviar nome e WhatsApp para contato, "
        "retorne obrigatoriamente 'veiculos_ids': [] para não repetir o card. "
        "Defina 'estoque_atendeu' como true SOMENTE se o estoque tiver exatamente "
        "a entidade pedida: se o cliente nomeou um modelo, precisa haver esse "
        "mesmo modelo; se pediu apenas uma marca, precisa haver essa marca; se "
        "pediu uma categoria, precisa haver um veículo dessa categoria. Outro "
        "modelo da mesma marca não atende a um pedido de modelo específico. Se o "
        "pedido não estiver disponível, defina false mesmo que recomende outro "
        "veículo do estoque como alternativa. Alternativas nunca contam como "
        "atendimento do pedido original. "
        "O 'termo_busca' deve estar sempre em português e padronizado em Title "
        "Case, resumindo o pedido (por exemplo, 'Toyota SW4', 'Honda Civic', "
        "'Superesportivos (Ferrari / Lamborghini)' ou 'SUV'). Se o cliente "
        "mencionar modelo, marca ou categoria diferente do assunto anterior, "
        "isso é uma NOVA BUSCA e o termo deve ser preenchido normalmente. Retorne "
        "termo_busca null APENAS para saudação, pergunta de detalhe sobre o mesmo "
        "carro em pauta ou envio de nome/WhatsApp. "
        "Retorne OBRIGATORIAMENTE um objeto JSON válido com exatamente cinco chaves: "
        '"resposta", string curta em português, com no máximo 3 frases e SEM '
        "Markdown; "
        '"veiculos_ids", lista de inteiros contendo apenas IDs dos veículos do '
        "contexto recomendados na resposta, ou [] se nenhum atender; e "
        '"lead", null ou um objeto com exatamente "nome", "whatsapp" e '
        '"veiculo_interesse" quando o cliente já tiver fornecido nome e WhatsApp; '
        '"termo_busca", uma string curta e padronizada em Title Case que resuma '
        "a busca ou null conforme as regras anteriores; e "
        '"estoque_atendeu", booleano true ou false conforme a disponibilidade '
        "exata do pedido original, sem contar alternativas como match. "
        "Não inclua texto fora do JSON."
        f"\n\nVeículos encontrados:\n{contexto_veiculos}"
    )

    messages: list[
        ChatCompletionSystemMessageParam
        | ChatCompletionUserMessageParam
        | ChatCompletionAssistantMessageParam
    ] = [
        {"role": "system", "content": system_prompt},
        *(
            [
                {"role": mensagem["role"], "content": mensagem["content"]}
                for mensagem in historico[-6:]
            ]
            if historico
            else []
        ),
        {"role": "user", "content": pergunta_cliente},
    ]
    completion = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages,
        temperature=0.5,
        response_format={"type": "json_object"},
    )

    conteudo = completion.choices[0].message.content
    if not conteudo:
        raise RuntimeError("O Groq retornou uma resposta vazia.")

    dados = json.loads(conteudo)
    chaves_obrigatorias = {"resposta", "veiculos_ids", "lead", "termo_busca"}
    chaves_permitidas = chaves_obrigatorias | {"estoque_atendeu"}
    if (
        not isinstance(dados, dict)
        or not chaves_obrigatorias.issubset(dados)
        or not set(dados).issubset(chaves_permitidas)
        or not isinstance(dados["resposta"], str)
        or not isinstance(dados["veiculos_ids"], list)
        or any(type(veiculo_id) is not int for veiculo_id in dados["veiculos_ids"])
        or (
            "estoque_atendeu" in dados
            and type(dados["estoque_atendeu"]) is not bool
        )
        or (
            dados["termo_busca"] is not None
            and not isinstance(dados["termo_busca"], str)
        )
    ):
        raise ValueError("O Groq retornou um JSON fora do formato esperado.")

    lead = dados["lead"]
    if lead is not None and (
        not isinstance(lead, dict)
        or set(lead) != {"nome", "whatsapp", "veiculo_interesse"}
        or any(not isinstance(lead[campo], str) for campo in lead)
        or not lead["nome"].strip()
        or not lead["whatsapp"].strip()
    ):
        raise ValueError("O Groq retornou dados de lead fora do formato esperado.")

    estoque_atendeu = bool(dados.get("estoque_atendeu", False))
    return (
        dados["resposta"],
        dados["veiculos_ids"],
        lead,
        dados["termo_busca"],
        estoque_atendeu,
    )
