from paddleocr import PaddleOCR #type: ignore
import os

print("Iniciando o motor OCR em Lote...")

# Inicializa o OCR
ocr = PaddleOCR(use_textline_orientation=True, lang='pt')

pasta_pdfs = r"caminho da pasta que contem os pdf"

if not os.path.exists(pasta_pdfs):
    print(f"Erro: A pasta '{pasta_pdfs}' não foi encontrada.")
else:
    arquivos_pdf = [f for f in os.listdir(pasta_pdfs) if f.lower().endswith('.pdf')]
    
    if len(arquivos_pdf) == 0:
        print(f"Nenhum arquivo PDF encontrado na pasta '{pasta_pdfs}'.")
    else:
        print(f"Encontrei {len(arquivos_pdf)} documento(s). Começando a extração...")
        
        arquivo_saida = 'textos_extraidos.txt'

        with open(arquivo_saida, 'w', encoding='utf-8') as arquivo_txt:
            
            for nome_arquivo in arquivos_pdf:
                caminho_completo = os.path.join(pasta_pdfs, nome_arquivo)
                print(f"-> Lendo o documento: {nome_arquivo}...")
                
                arquivo_txt.write(f"\n{'#'*20} INICIO_DOCUMENTO: {nome_arquivo} {'#'*20}\n")
                
                resultados = ocr.predict(caminho_completo)

                for numero_pagina, resultado_pagina in enumerate(resultados):
                    arquivo_txt.write(f"\n{'='*20} PÁGINA {numero_pagina + 1} {'='*20}\n\n")
                    
                    if 'rec_texts' in resultado_pagina:
                        for texto in resultado_pagina['rec_texts']:
                            arquivo_txt.write(texto + '\n')

        print("\n" + "="*50)
        print(f"PROCESSAMENTO EM LOTE CONCLUÍDO COM SUCESSO")
        print(f"Todos os {len(arquivos_pdf)} PDFs foram unidos no '{arquivo_saida}'.")
        print("="*50)