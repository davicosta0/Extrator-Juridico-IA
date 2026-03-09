import os
import re
import json
import ollama #type:ignore
import time
from reportlab.pdfgen import canvas #type:ignore
from reportlab.lib.pagesizes import A3, landscape #type:ignore

def extrair_dados_com_ia(texto_documento, nome_arquivo):
    comando_para_ia = f"""
    Você é um assistente de extração de dados jurídicos.
    Leia o texto bruto de OCR e preencha o molde JSON abaixo.

    REGRAS DE EXTRAÇÃO E CONTEXTO:
    1. Retorne APENAS um objeto JSON válido.
    2. INVERSÃO DE CAMPOS: Se a data estiver no campo de local (e vice-versa), você deve corrigir a ordem.
    3. Ignore rodapés e cabeçalhos do tribunal. Junte frases quebradas em uma linha só.
    4. SINÔNIMOS: "Dispositivo Legal Infringido" = "Tipos Penais"; "Pena Aplicada" = "Pena"; "Nome do sentenciado", "Executado" ou "Devedor" = "Nome Completo"; "Órgão Julgador" = "Vara".
    5. DADOS MISTURADOS E CPF: Se RG e CPF estiverem juntos, separe-os. Extraia APENAS o CPF da pessoa/réu. NUNCA extraia o CNPJ do "Estado do Acre" ou da "Autoridade". Se o CPF do réu for "Não Cadastrado" ou "Não consta", deixe vazio.
    6. ENDEREÇO: NUNCA extraia o endereço do tribunal no rodapé. Encontre APENAS o endereço de moradia do réu.
    7. MOTIVO DA DECISÃO (MUITO IMPORTANTE): Responda APENAS com classificações padronizadas curtas (Ex: "Extinção da Punibilidade", "Condenação", "Arquivamento", "Recebimento de Denúncia"). Para isso, leia o TÍTULO do ofício (Ex: se o título for "COMUNICADO DE EXTINÇÃO DE PUNIBILIDADE", o motivo é "Extinção da Punibilidade"). NUNCA copie parágrafos longos ou frases como "declarou por sentença a extinção...".
    8. INQUÉRITO POLICIAL: Separe o número do inquérito e o ano em campos distintos.

    MOLDE JSON (PREENCHA TODOS OS CAMPOS):
    {{
        "Vara": "",
        "Motivo da Decisão": "",
        "CPF": "",
        "Número do processo penal": "",
        "Número do processo de execução": "",
        "Documento (RG)": "",
        "Data de Nascimento": "",
        "Data da decisão judicial": "",
        "Data/hora do início do fato": "",
        "Nome Completo": "",
        "Nome da Mãe": "",
        "Nome do Pai": "",
        "Profissão": "",
        "Município de Nascimento": "",
        "Regime de cumprimento da pena": "",
        "Escolaridade": "",
        "Data do trânsito em julgado": "",
        "Pena": "",
        "Multa": "",
        "Número do inquérito policial": "",
        "Ano do inquérito policial": "",
        "Tipos Penais": "",
        "Endereço": "",
        "Unidade do inquérito policial": "",
        "Meio Empregado": "",
        "Causas presumíveis": "",
        "Tipo do local": ""
    }}

    TEXTO BRUTO DO OCR:
    {texto_documento}
    """

    chaves_oficiais = [
        "Vara", "Motivo da Decisão", "CPF", "Número do processo penal", "Número do processo de execução",
        "Documento (RG)", "Data de Nascimento", "Data da decisão judicial",
        "Data/hora do início do fato", "Nome Completo", "Nome da Mãe", "Nome do Pai",
        "Profissão", "Município de Nascimento", "Regime de cumprimento da pena",
        "Escolaridade", "Data do trânsito em julgado", "Pena", "Multa",
        "Número do inquérito policial", "Ano do inquérito policial", "Tipos Penais", "Endereço",
        "Unidade do inquérito policial", "Meio Empregado", "Causas presumíveis", "Tipo do local"
    ]

    try:
        resposta = ollama.chat(
            model='llama3.1',
            messages=[{'role': 'user', 'content': comando_para_ia}],
            format='json'
        )
        
        resultado_bruto_ia = json.loads(resposta['message']['content'])
        
        # ==========================================
        # Limpeza de informações Desnecessarias
        # ==========================================
        dados_limpos = {}
        for chave in chaves_oficiais:
            valor = str(resultado_bruto_ia.get(chave, "")).strip()
            
            nucleo_do_texto = re.sub(r'[\(\)xX\.\s\-\/]', '', valor.lower())
            
            lixos_conhecidos = [
                "", "na", "none", "null", 
                "naoinformado", "nãoinformado", 
                "naoseaplica", "nãoseaplica", 
                "naoconsta", "nãoconsta"
            ]
            
            if nucleo_do_texto in lixos_conhecidos:
                valor = "Não encontrado"
            
            if "XXXX" in valor and chave not in ["Pena", "Regime de cumprimento da pena"]:
                valor = "Não encontrado"
            
            # substitui múltiplas quebras de linha e espaços por um espaço único
            valor = " ".join(valor.split())
            
            dados_limpos[chave] = valor if valor != "" else "Não encontrado"
            
        return dados_limpos
        
    except Exception as e:
        print(f"Erro ao processar o documento com a IA: {e}")
        return {chave: "Erro na Leitura" for chave in chaves_oficiais}


# --- PROCESSAMENTO EM LOTE E GERAÇÃO DO PDF ---
arquivo_txt = 'textos_extraidos.txt'
relatorio_saida_pdf = 'Dados_Organizados.pdf'

if not os.path.exists(arquivo_txt):
    print(f"Erro: Arquivo '{arquivo_txt}' não encontrado.")
else:
    with open(arquivo_txt, 'r', encoding='utf-8') as f:
        conteudo_total = f.read()

    documentos_brutos = re.split(r'#{20} INICIO_DOCUMENTO: (.*?) #{20}', conteudo_total)
    lista_de_resultados = []

    print("\nIniciando Processamento do Llama 3.1...")

    tempo_inicio = time.time()

    for i in range(1, len(documentos_brutos), 2):
        nome_arquivo = documentos_brutos[i]
        texto_do_documento = documentos_brutos[i+1]
        
        print(f"Estruturando Dados do Documento: {nome_arquivo}...")
        
        dados_organizados = extrair_dados_com_ia(texto_do_documento, nome_arquivo)
        dados_organizados['Arquivo Origem'] = nome_arquivo
        lista_de_resultados.append(dados_organizados)

    chaves_totais = [
        "Vara", "Motivo da Decisão", "CPF", "Número do processo penal", "Número do processo de execução",
        "Documento (RG)", "Data de Nascimento", "Data da decisão judicial",
        "Data/hora do início do fato", "Causas presumíveis", "Tipo do local", "Meio Empregado",
        "Nome Completo", "Nome da Mãe", "Nome do Pai",
        "Profissão", "Município de Nascimento", "Regime de cumprimento da pena",
        "Escolaridade", "Data do trânsito em julgado", "Pena", "Multa",
        "Número do inquérito policial", "Ano do inquérito policial", "Tipos Penais", "Endereço",
        "Unidade do inquérito policial"
    ]

    base_ja_cadastrada = [
        "Motivo da Decisão", "CPF", "Nome Completo", "Data de Nascimento", "Município de Nascimento",
        "Nome da Mãe", "Nome do Pai", "Documento (RG)", "Endereço", "Vara",
        "Tipos Penais", "Data/hora do início do fato", "Causas presumíveis", "Meio Empregado", "Tipo do local",
        "Número do inquérito policial", "Ano do inquérito policial", "Unidade do inquérito policial"
    ]
    
    ordem_ja_cadastrada = base_ja_cadastrada + [k for k in chaves_totais if k not in base_ja_cadastrada]

    if lista_de_resultados:
        print("\nA gerar PDF adaptável diretamente...")
        
        linhas_para_pdf = []
        linhas_para_pdf.append(f"Total de documentos processados: {len(lista_de_resultados)}")
        linhas_para_pdf.append("")

        for resultado in lista_de_resultados:
            nome_arq = resultado.get('Arquivo Origem', 'Desconhecido')
            linhas_para_pdf.append("="*120)
            linhas_para_pdf.append(f"DOCUMENTO: {nome_arq}")
            linhas_para_pdf.append("="*120)
            
            for chave in ordem_ja_cadastrada:
                valor = str(resultado.get(chave, "Não encontrado"))
                linhas_para_pdf.append(f"{chave.ljust(35)} | {valor}")
            
            # 5 linhas em branco para dar um respiro gigante entre os documentos
            linhas_para_pdf.extend(["", "", "", "", ""])

        tamanho_maximo_linha = max(len(linha) for linha in linhas_para_pdf)
        largura_necessaria = (tamanho_maximo_linha * 6) + 100
        
        altura_padrao = landscape(A3)[1]
        largura_final = max(largura_necessaria, landscape(A3)[0])
        tamanho_pagina_dinamico = (largura_final, altura_padrao)

        pdf = canvas.Canvas(relatorio_saida_pdf, pagesize=tamanho_pagina_dinamico)
        pdf.setFont("Courier", 10)
        
        margem_esquerda = 50
        margem_superior = altura_padrao - 50
        linha_atual_y = margem_superior
        espacamento_linha = 16 

        for linha in linhas_para_pdf:
            pdf.drawString(margem_esquerda, linha_atual_y, linha)
            linha_atual_y -= espacamento_linha
            
            if linha_atual_y < 40:
                pdf.showPage()
                pdf.setFont("Courier", 10)
                linha_atual_y = margem_superior

        pdf.save()

        tempo_fim = time.time()
        tempo_total_segundos = tempo_fim - tempo_inicio
        minutos = int(tempo_total_segundos // 60)
        segundos = int(tempo_total_segundos % 60)

        print("\n" + "="*60)
        print(f"Documentos processados: {len(lista_de_resultados)}")
        print(f"Tempo de execução: {minutos} minutos e {segundos} segundos")
        print(f"Relatório PDF gerado: {relatorio_saida_pdf}")
        print("="*60)