#  Extrator Jurídico Inteligente (Privacy-First OCR + IA Local)

Se você já precisou extrair dados de PDFs escaneados de tribunais ou delegacias, sabe que é um pesadelo. Cada escrivão escreve de um jeito, o OCR traz "lixo" no meio do texto, rodapés se misturam com endereços e as tabelas raramente seguem um padrão.

Eu construí este projeto para resolver exatamente isso. 

Ele é um **Pipeline de Engenharia de Dados Híbrido** que lê Ofícios Judiciais, Sentenças e Inquéritos, extrai 24 entidades diferentes (como CPF, Tipos Penais, Vara, Data do Fato) e cospe um relatório PDF perfeitamente alinhado. 

E o detalhe mais importante: **Tudo isso rodando 100% offline na sua máquina.**

---

##  Por que não usar o ChatGPT? (O grande diferencial)
Lidar com dados da Justiça (CPFs de réus, nomes de mães, históricos criminais) exige sigilo absoluto. Enviar esses dados via API para os servidores da OpenAI, Google ou Anthropic é um risco gigantesco de violação da **LGPD** e das regras de segurança de instituições públicas.

Por isso, este projeto é **Privacy-First**. Ele utiliza o modelo `Llama 3.1` (da Meta) rodando localmente via **Ollama**. Os dados entram no seu computador e nunca saem dele.

##  Como funciona a Arquitetura do projeto

Eu desisti de tentar resolver tudo só com Inteligência Artificial ou só com código tradicional. A solução aqui é uma união do melhor dos dois mundos:

1. **PaddleOCR:** Lê os PDFs e imagens extraindo o texto bruto, não importa o quão bagunçado esteja.
2. **Llama 3.1 8B:** A IA atua como um leitor semântico. Ela entende "Juridiquês" (sabe que "Dispositivo Legal Infringido" é a mesma coisa que "Tipos Penais"), conserta erros humanos (como o escrivão que digitou a data no campo de local) e separa dados misturados (como RG e CPF na mesma linha).
3. **Python + Regex:** LLMs são péssimos em manter formatações estritas. Por isso, criei uma "Muralha de Sanitização" em Python. Ela intercepta a resposta da IA, destrói alucinações, padroniza respostas vazias para `"Não encontrado"` e garante que 100% das 24 chaves existam e estejam limpas.
4. **O ReportLab:** Um gerador de PDFs inteligente. Se a descrição de um crime tiver 400 letras, ele calcula matematicamente a largura da frase e *estica o tamanho do papel* dinamicamente para não cortar nenhuma palavra.

##  Tecnologias Utilizadas
* **Python 3.10+**
* **PaddleOCR** (Extração de texto de imagens)
* **Ollama** (Para rodar o LLM Llama 3.1 localmente)
* **ReportLab** (Para geração matemática de PDFs dinâmicos)

##  Como rodar o projeto

### 1.
Você vai precisar do [Ollama](https://ollama.com/) instalado na sua máquina. Após instalar, abra o terminal e baixe o modelo:
ollama run llama3.1

### 2.
Crie um ambiente virtual (recomendado) e instale as bibliotecas necessárias:
pip install paddlepaddle paddleocr reportlab ollama
(Nota para usuários de Windows: Se o seu Windows Defender bloquear as DLLs do Python por políticas de segurança, desative temporariamente o "Controle de Aplicativos Inteligente" ou adicione a pasta do projeto à lista de exclusões do antivírus).

### 3.
Coloque seus documentos de teste na pasta configurada no código.
Rode o extrator:
python extracao.py
Isso vai gerar um arquivo textos_extraidos.txt contendo toda a leitura bruta

### 4.
Agora, rode o organizar_dados.py. O script vai pegar o texto sujo, acionar a IA local para estruturar os dados, passar pelo filtro de sanitização e desenhar o relatório:
python organizar_dados.py
O sistema vai logar no terminal o processo de pensamento para cada documento e, ao final, gerar um arquivo chamado Dados_Organizados.pdf com todos os processos estruturados de forma limpa.