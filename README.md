# TP1 — Redução de 3-SAT para Clique

Este projeto implementa e valida experimentalmente uma redução polinomial de 3-SAT para Clique.

## Executar os testes

Na raiz do repositório, execute:

```powershell
py -B -m unittest discover -s tests -v
```

O conjunto incluído pode ser reproduzido com `py gerar_testes.py --saida instancias --semente 20261210`. Use outro diretório de saída para gerar uma variação.

## Formatos adotados

`leitor_instancias.carregar_instancia(arquivo)` retorna `(n, clausulas)`. As variáveis vão de `1` a `n`, os sinais representam negação e cada cláusula tem três literais sobre variáveis distintas. O arquivo segue a convenção DIMACS, com cabeçalho `p cnf n m` e um `0` ao fim de cada cláusula.

```text
c Exemplo de 3-CNF
p cnf 4 2
1 -2 3 0
-1 2 4 0
```

O leitor retorna `(4, [[1, -2, 3], [-1, 2, 4]])` para esse exemplo.

`verificadores.verificador_clique(instancia, solucao)` recebe `(nv, arestas, k)` e uma lista de vértices de `0` a `nv - 1`. O verificador normaliza a ordem dos extremos de cada aresta para tratar o grafo como não dirigido.

O leitor e o verificador vieram da base do TP1 gerada com auxílio de IA. O leitor aplica a convenção DIMACS e o verificador segue o formato do Anexo A.

## Construção e prova de corretude

Para uma fórmula com `m` cláusulas, `reduzir` cria três vértices por cláusula, um por ocorrência de literal. O vértice da posição `p` da cláusula `i` recebe o número `3*i + p`, com ambos os índices começando em zero. A função adiciona uma aresta para cada par de vértices de cláusulas distintas cujos literais não sejam complementares. A instância resultante tem `nv = 3*m` e `k = m`. A construção usa somente a fórmula.

**Ida.** Suponha que uma atribuição satisfaça a fórmula. `ida` escolhe a primeira ocorrência verdadeira de cada cláusula. Os `m` vértices escolhidos pertencem a cláusulas distintas. Dois literais complementares jamais são simultaneamente verdadeiros sob uma mesma atribuição. Assim, a redução liga cada par dos vértices escolhidos, que formam uma clique de tamanho `m`.

**Volta.** Suponha que o grafo reduzido tenha uma clique de tamanho pelo menos `m`. Como não há arestas entre vértices de uma mesma cláusula, qualquer clique tem no máximo um vértice por cláusula. Logo, a clique dada tem exatamente `m` vértices, um de cada cláusula. A função `volta` recupera a cláusula e a posição de cada vértice com `divmod(vertice, 3)`. A adjacência entre os vértices escolhidos garante que os literais recuperados não sejam complementares. Portanto, podemos atribuir a cada variável selecionada o valor que torna verdadeiro seu literal, sem conflito. As demais variáveis recebem `False`. Cada cláusula tem um dos literais selecionados e fica satisfeita. Para `m = 0`, a fórmula vazia é satisfeita e a clique vazia atende ao limiar zero.

**Complexidade.** A função examina nove pares de literais por par de cláusulas, totalizando `9·m·(m−1)/2` comparações e no máximo esse número de arestas. No modelo de operações de custo constante, tempo e espaço de saída são `O(1 + m²)` e a redução não enumera atribuições. Mesmo contando o custo em bits, os literais e os identificadores de vértices têm comprimento limitado pelo tamanho da entrada DIMACS. Como cada cláusula ocupa pelo menos um símbolo da entrada, o custo é polinomial nesse tamanho.

`ida` e `volta` conferem se a instância tem `3*m` vértices e `k = m`. `ida` também confere se a atribuição cobre as `n` variáveis. Cada tradução leva tempo médio `O(1 + n + m)`. O programa de validação verifica a clique produzida pela ida e a clique do oráculo antes de passá-la à volta.

No exemplo DIMACS acima, `reduzir` devolve `(6, [(0, 4), (0, 5), (1, 3), (1, 5), (2, 3), (2, 4), (2, 5)], 2)`. A atribuição `{1: True, 2: True, 3: False, 4: False}` produz a clique `[0, 4]` na ida. A partir da clique `[5, 1]`, a volta produz `{1: False, 2: False, 3: False, 4: True}`, que satisfaz a fórmula. Os dois certificados passam no verificador.

## Executar o experimento

O programa usa dois solucionadores exatos em `oraculos.py`. O oráculo SAT enumera atribuições. O de Clique explora subconjuntos de vértices e usa coloração gulosa como limite superior para podar a busca.

O programa carrega estas funções:

| Módulo | Função | Contrato |
| --- | --- | --- |
| `reducao` | `reduzir(instancia)` | Recebe `(n, clausulas)` e retorna `(nv, arestas, k)`. |
| `reducao` | `ida(n, clausulas, instancia, atribuicao)` | Recebe a instância reduzida e uma atribuição `{variavel: bool}`. Retorna uma lista de vértices. |
| `reducao` | `volta(n, clausulas, instancia, solucao)` | Recebe a instância reduzida e a lista de vértices do oráculo de Clique. Retorna uma atribuição `{variavel: bool}`. |
| `verificadores` | `verificador_clique(instancia, solucao)` | Valida a lista de vértices como certificado de Clique. |
| `verificadores` | `verificador_trescnf(n, clausulas, atribuicao)` | Valida a atribuição booleana como certificado de 3-SAT. |

Para reproduzir a execução registrada, rode na raiz do repositório:

```powershell
py -B .\main.py > resultados.csv
```

O programa lê as fórmulas de `instancias/` e aplica um limite de 100 segundos separadamente a cada oráculo em cada fórmula. O CSV registra as respostas, a concordância e as verificações de ida, do certificado de Clique e de volta. `N/A` indica uma verificação que não se aplica àquele resultado. O comando retorna um código diferente de zero se houver falha ou caso inconclusivo, se o conjunto tiver menos de dez fórmulas ou se faltar uma das duas classes de SAT.

## Evidências disponíveis

Os 12 casos em [resultados.csv](resultados.csv) foram conclusivos, com cinco segundos por oráculo em Python 3.15.1. Clique e SAT concordaram em todos os casos. Nos seis SAT (`caso_01.cnf` a `caso_06.cnf`), passaram as verificações de ida, do certificado do oráculo de Clique e de volta. Nos seis UNSAT, os dois oráculos retornaram resposta negativa.

Os 21 testes automatizados incluem a reprodução das 12 entradas, a comparação do oráculo de Clique com enumeração direta em todos os grafos simples de quatro vértices, a tradução de volta com um certificado distinto do produzido na ida e a rejeição de atribuições incompletas, dimensões incompatíveis e certificados inválidos.

`reducao.py`, a função `verificador_trescnf` em `verificadores.py`, a prova e o programa de validação foram preparados com Codex. Os estados dos cards e as evidências para a homologação e a auditoria da dupla estão em [requisitos-tp1-3sat-clique.md](requisitos-tp1-3sat-clique.md).

## De-para entre requisitos e implementação

A revisão confrontou as seções 1 a 5 e o Anexo A do `Tp1.pdf` com os nove cards do repositório. Os requisitos técnicos estão cobertos. A tabela registra também os itens que dependem de confirmação da dupla ou de sistemas externos.

| Requisito e referência | Arquivo e função | Evidência ou estado |
| --- | --- | --- |
| Ler fórmulas de arquivo e preservar índices, sinais, ordem e quantidade de cláusulas (§§ 2 e 4.1, TP1-01) | [`leitor_instancias.py`](leitor_instancias.py) · `carregar_instancia` | `TestLeitor` cobre cláusulas em várias linhas, fórmula vazia e rejeição de entradas inválidas, incluindo variável repetida, número de literais diferente de três, índice fora do intervalo e contagem divergente. Há um exemplo DIMACS em [Formatos adotados](#formatos-adotados). |
| Verificar em tempo polinomial uma clique de tamanho pelo menos `k` (§ 4.1 e Anexo A, TP1-02) | [`verificadores.py`](verificadores.py) · `verificador_clique` | Normaliza as arestas e checa cada par do certificado. `TestVerificador` cobre arestas invertidas, cliques de tamanho `k` e maiores, vértices inválidos ou repetidos, cardinalidade insuficiente e par sem aresta. |
| Produzir `(nv, arestas, k)` com vértices de `0` a `nv - 1`, sem depender dos oráculos (§§ 2 e 4.1 e Anexo A, TP1-03) | [`reducao.py`](reducao.py) · `reduzir`, `numero_vertice` | `TestReducao` compara a instância completa de um exemplo e verifica a construção para a fórmula vazia. |
| Traduzir uma atribuição satisfatória em certificado de Clique (§§ 2, 4.1 e 4.2, TP1-04) | [`reducao.py`](reducao.py) · `ida` | O exemplo produz `[0, 4]`. As seis atribuições SAT do experimento geraram certificados aceitos por `verificador_clique`. |
| Traduzir qualquer clique válida em atribuição satisfatória (§§ 2, 4.1 e 4.2, TP1-05) | [`reducao.py`](reducao.py) · `volta` | O teste usa `[5, 1]`, uma clique construída separadamente da ida. O experimento validou também as atribuições reconstruídas das seis cliques do oráculo. |
| Provar a equivalência nos dois sentidos e justificar o custo polinomial (§§ 1 e 2, TP1-06) | [Construção e prova de corretude](#construção-e-prova-de-corretude) · `reduzir`, `ida`, `volta` | A prova usa a mesma numeração do código, cobre a fórmula vazia e limita a construção a nove comparações por par de cláusulas. |
| Gerar pelo menos dez fórmulas 3-CNF aleatórias (§§ 2 e 4.2, TP1-07) | [`gerar_testes.py`](gerar_testes.py) · `gerar_formula`, `gerar_conjunto` e [`instancias/`](instancias/) | Os 12 casos foram regenerados byte a byte com a semente `20261210`. Os dados incluem seis fórmulas SAT e seis UNSAT. |
| Obter a classificação SAT e uma atribuição nos casos positivos (§ 4.2, TP1-08) | [`oraculos.py`](oraculos.py) · `resolver_sat` | Enumera atribuições completas. O programa entrega a atribuição encontrada à função `ida`. |
| Resolver Clique de forma exata e registrar limite atingido como inconclusivo (§ 4.2, TP1-08) | [`oraculos.py`](oraculos.py) · `resolver_clique`, `tem_cores_suficientes`, `verificar_prazo`. [`main.py`](main.py) · `resolver_com_limite` | A busca considera os ramos com e sem cada vértice e usa coloração como limite superior. A execução com limite deliberadamente curto registrou `INCONCLUSIVO`. |
| Comparar SAT e Clique caso a caso, inclusive nos negativos, e checar os certificados (§ 4.2, TP1-08) | [`main.py`](main.py) · `validar_instancia`, `registrar`. [`verificadores.py`](verificadores.py) · `verificador_clique` | O protocolo checa separadamente o certificado da ida e o do oráculo de Clique. `TestExperimento` cobre divergência, certificado inválido, limite atingido e repasse do certificado do oráculo à volta. |
| Avaliar independentemente a atribuição produzida pela volta (§ 4.2, TP1-08) | [`verificadores.py`](verificadores.py) · `verificador_trescnf`, chamado em `validar_instancia` | O avaliador usa o conjunto de literais verdadeiros e checa a atribuição completa. Os testes incluem atribuição falsa, incompleta ou mal tipada. |
| Executar o conjunto e fornecer evidência reproduzível (TP1-09) | [`main.py`](main.py) · `main`, `carregar_funcoes`. [`resultados.csv`](resultados.csv) e [Executar o experimento](#executar-o-experimento) | A execução reproduziu as 12 linhas, incluindo tamanhos, respostas e verificações. Todos os casos foram conclusivos e concordantes. |
| Usar linguagem permitida, manter código enxuto e documentar a origem dos componentes (§ 4.1 e critérios de qualidade dos cards) | Fontes Python, [Formatos adotados](#formatos-adotados) e [registro dos cards](requisitos-tp1-3sat-clique.md) | A implementação usa a biblioteca padrão. Leitor, redução, traduções, avaliador, oráculos e validação têm responsabilidades separadas. |
| Autoria da dupla na redução, nas traduções e no avaliador (§§ 4.1 e 4.2). Autoria da prova e homologação nos cards | [`reducao.py`](reducao.py), `verificador_trescnf` em `verificadores.py`, [prova](#construção-e-prova-de-corretude) e [registro de autoria](requisitos-tp1-3sat-clique.md#autoria-e-análise-por-ia) | A contribuição do Codex está registrada. A condição de autoria pela dupla segue em aberto, assim como os critérios que exigem explicação pela dupla e sua revisão final. |
| Inscrição da dupla na planilha e entrega pelo Moodle (§§ 3 e 5) | Planilha indicada no enunciado e Moodle | Sem confirmação no repositório. O PDF informa o prazo de `09/11/2026`. |

### Verificações da revisão

- [`tests/test_base.py`](tests/test_base.py) cobre leitor, verificador e reprodução das instâncias. [`tests/test_reducao.py`](tests/test_reducao.py) cobre construção, ida, volta e avaliador. [`tests/test_experimento.py`](tests/test_experimento.py) cobre os oráculos e o fluxo da validação. A suíte passou em 21 testes.
- Além da suíte, a auditoria enumerou os 256 conjuntos de cláusulas possíveis sobre três variáveis, verificou 1.024 traduções de ida e 5.279 de volta e comparou o oráculo de Clique com enumeração direta nos 1.024 grafos simples de cinco vértices, para limiares de 0 a 6.
- A revisão confirmou a reprodução do CSV. Os testes do protocolo cobrem limite atingido, respostas divergentes e certificados inválidos.
