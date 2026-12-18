# Projeto Dirigido – estado do projeto

Última atualização: 2026-11-15 (4.1, 4.2 e 5 redigidos; próximo: validar o relatório contra results/, Resumo final e Agradecimentos; envio ao orientador em 16/11)

## 1. Identificação
- Autor: Victor Torres Silva (Vitão), Bacharelado em Ciência e Tecnologia, UFABC. Santo André, 2026.
- Orientador: Prof. Dr. Francisco de Assis Zampirolli (Ciência da Computação). Responde em 1 a 2 dias. Depois das correções dele, o texto vai ao professor da matéria.
- Título: Reconhecimento de Padrões em Imagens Radiográficas de Tórax para Triagem Automatizada de Pneumonia.
- Formato: ABNT, template Word em duas colunas. Estrutura: Resumo, Introdução, Objetivos, Metodologia, Resultados, Discussão, Agradecimentos (antes da Bibliografia, pedido do orientador), Bibliografia. Sem Conclusão (o professor da disciplina não pediu; decidido em 2026-11-14). CNN como trabalho futuro no último parágrafo da Discussão.
- Prazos fixos: 23/11 = entrega do relatório; 30/11 = apresentação oral (confirmados em 2026-11-14).

## 2. Regras de trabalho
- Antes de gerar texto de uma seção, listar em poucas linhas as decisões que dependem do usuário, cada uma com proposta padrão que ele aceita com "ok".
- Respostas curtas. Edições pontuais ("trocar X por Y"), não reescrita de seções. O orientador classificou Introdução e Metodologia como "excelentes": evitar mudanças bruscas.
- Fontes: últimos 5 anos, exceto definições e conceitos clássicos. Só referências verificáveis; dúvida vira [?]. Nunca inventar dado, página ou citação. O `references.txt` só diz o que já foi verificado: não usá-lo para afirmar o conteúdo de artigos.
- `references.txt` é só de consulta (referência ABNT final, seção onde é usada, status). Ao usar uma fonte que não está lá, ou ao corrigir uma, avisar o usuário e dar a linha pronta: `SOBRENOME (ano) | referência ABNT | seção | status`.
- Ao fim de cada etapa, devolver só o bloco deste md que mudou (e as linhas novas do txt, se houver). Exceção: revisão geral do md a pedido do usuário, quando se devolve o arquivo inteiro.
- O chat não grava nos arquivos do usuário: ele atualiza o Word e substitui este md pelo que o chat devolver.
- Estilo do relatório (2026-11-15): o usuário precisa conseguir explicar cada frase. Evitar "discrepância", "perfil", "valor pontual" e frases longas. Quando ele não entender um trecho, explicar com exemplo simples e reescrever em linguagem direta.
- Chats: este chat (de 2026-11-14 a 2026-11-15) ficou longo; o próximo começa por este md e pela seção 11. Para estudo (módulos 1 a 7 da seção 10): um módulo por vez, com explicação (teoria com exemplo simples, depois o código), tentativa do usuário e correção; antes de avançar, perguntar se há dúvidas.
- Código: Metodologia (3.1 a 3.5) está fechada, então o código segue o plano. O chat não roda o código (as imagens estão só no computador do usuário): ele roda e devolve a saída resumida, não o código de volta. Um passo de cada vez; explicar o código linha por linha, sem analogias; nomes de arquivos em inglês, comentários em português.

## 3. Estado das seções
| Seção | Estado |
|---|---|
Aprovado pelo orientador na versão prospectiva. Atualizado em 2026-11-15 com resultados reais (três edições pontuais; sem CNN). Falta aplicar no Word.
| 1 Introdução | Retorno do orientador (2026-11-04): "excelente". Sem correções. |
| 2 Objetivos | Escrita; b) e d) conferidos (2026-11-07). |
| 3.1 Base de Dados | Validada contra o artigo do Cell e o código; edições aplicadas no Word (2026-11-07). "Procedimento semelhante" a Ignat e Găină restrito à unificação das pastas (aplicado em 2026-11-14). |
| 3.2 Pré-processamento | Aplicadas no Word (2026-11-07): 283 imagens com três canais; 58 ampliadas e proporção não preservada; interpolação por área (OpenCV); Figura 1 (2 × 3) com legenda, título acima e chamada "(Figura 1)". Na revisão final: conferir a citação "Seção 5" (= Discussão) e o que ela promete. |
| 3.3 a 3.5 | Editadas no Word (2026-11-07 e 2026-11-09): "divisão inteira por 8" em 3.3; "semente aleatória (42)" em 3.4; bootstrap "dos pacientes do teste, cada paciente leva todas as suas imagens" e "da AUC" em 3.5. Metodologia ainda no futuro ("será"). |
| 4.1 Características e validação cruzada | Redigido e aplicado no Word (2026-11-14). Tabela 2 incluída. |
| 4.2 Desempenho no teste | Redigido em 2026-11-14 (Tabelas 3 e 4, Figura 2). Confirmar se já foi aplicado no Word. |
| 5 Discussão | Redigida em 2026-11-15 (sete parágrafos). Revisada em 2026-11-15 a pedido do usuário (trechos reescritos; ver seção 4). Falta passar o filtro de jargão e aplicar no Word. |
| Agradecimentos | Redigido em 2026-11-15 (orientador; Gemini: links originais das fontes; Copilot: ajuste ABNT; Claude: códigos, decisões, rascunhos de trechos e conferência de números). Falta aplicar no Word.

## 4. Decisões fechadas
- Escopo: abordagem clássica (descritores de textura + classificador raso). CNN só como trabalho futuro. Comparação com/sem CLAHE só como trabalho futuro.
- Dados: base Kaggle "Chest X-Ray Images (Pneumonia)" (Paul Mooney), originada em Kermany et al. (2018), Guangzhou Women and Children's Medical Center, pacientes de 1 a 5 anos. Link da base: só nas referências (Mooney, 2018), sem nota de rodapé.
- Divisão: unir treino e validação (a validação tem só 16 imagens); validação cruzada com StratifiedGroupKFold, 5 partições, agrupada por paciente (ID no nome do arquivo); teste original intocado até o fim, avaliado uma vez por modelo. Kohavi (1995) indica 10 partições; usamos 5 por custo da busca em grade e para manter cerca de mil imagens por partição. Implementação (2026-11-09, `03`): usa treino + validação (5.232 imagens), sem carregar o teste; `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)` com y = label e groups = patient_id; partições gravadas em `results/cv/folds.csv` (path, fold) e usadas por todos os modelos; teste de fumaça com SVM RBF (C=1, gamma=0,01), sem valor como resultado.
- ID de paciente (regra única em `src/patient_ids.py`, copiada do `01_verify_dataset.py`; `re.search` no nome do arquivo): pneumonia = `PNEUMONIA-{bacteria|virus}-{N}` a partir de `person{N}_{subtipo}_`; normais = `NORMAL-{série}-{N}`, com série `IM` ou `NORMAL\d*` (na base só aparece `NORMAL2`), a partir de `[NORMAL2-]IM-{N}`. O subtipo e a série entram na chave (IM-0117 e NORMAL2-IM-0117 não são o mesmo ID). Nome sem ID levanta erro no `patient_id()`.
- Pré-processamento (ordem): escala de cinza, redimensionar para 256×256 (interpolação por área; proporção não preservada = limitação), CLAHE (limite 2,0; grade 8×8; sem otimizar). Sem segmentação pulmonar (limitação a discutir).
- Características: GLCM (32 níveis, distância 1, ângulos 0/45/90/135 com média, 5 medidas: contraste, dissimilaridade, homogeneidade, energia, correlação = 5 valores) e LBP (8 vizinhos, raio 1, uniforme invariante a rotação, histograma normalizado = 10 valores). Conjuntos: GLCM, LBP, combinado (15). Bibliotecas: scikit-image (GLCM, LBP), OpenCV (leitura, redimensionamento, CLAHE), scikit-learn. Implementação (2026-11-07, `02`): INTER_AREA; GLCM com quantização por divisão inteira (`img // 8`, 32 níveis), simétrica e normalizada, média dos 4 ângulos; LBP `uniform` (P=8, R=1), histograma de 10 bins normalizado. Saída: `results/features/features.csv` (path, split, label, patient_id + 15 características).
- Classificadores: SVM (RBF; padronização z-score ajustada só no treino de cada partição; grade C ∈ {0,1; 1; 10; 100}, gamma ∈ {0,001; 0,01; 0,1; 1}) e Random Forest (árvores {100; 300; 500}; profundidade {5; 10; sem limite}; sem padronização). 6 modelos no total.
- Desbalanceamento: pesos por classe (`class_weight="balanced"`); sem reamostragem; teste mantém a distribuição original.
- Seleção: AUC média na validação cruzada (escolhe hiperparâmetros e o melhor modelo; o teste não escolhe nada). Retreino no conjunto unificado, limiar padrão. Implementação (2026-11-09, `03b_grid_search.py`): laço manual sobre `results/cv/folds.csv` (sem GridSearchCV); 75 configurações (3 conjuntos × (16 SVM + 9 RF)) × 5 partições; SVM em Pipeline com StandardScaler (AUC por `decision_function`); RF com `random_state=42` (AUC por `predict_proba`); melhor por AUC média, empate para a combinação mais simples. Saídas: `results/cv/grid_all.csv`, `grid_best.csv`, `grid_summary.txt`.
- Métricas: pneumonia = positiva; sensibilidade, especificidade, AUC, matriz de confusão; acurácia só complementar (62,5% do teste é pneumonia). Validação: média ± desvio-padrão da AUC nas 5 partições (sensibilidade e especificidade só no teste). Teste: IC de 95% por bootstrap (1.000 reamostragens, por paciente: reamostrar os 428 pacientes do teste e levar todas as imagens de cada um; decidido em 2026-11-07). Comparação descritiva, sem teste estatístico.
- Teste final (2026-11-09, `04_final_test.py`, rodado): os 6 modelos, com a melhor configuração de `results/cv/grid_best.csv`, retreinados em treino + validação (5.232 imagens; `class_weight="balanced"`; SVM em Pipeline com StandardScaler; RF com `random_state=42`) e aplicados ao teste (624 imagens) uma única vez. Limiar padrão (0 no `decision_function` do SVM, 0,5 no `predict_proba` do RF). Bootstrap por paciente: 1.000 reamostragens dos 428 pacientes com `np.random.default_rng(42)`, IC de 95% pelos percentis 2,5 e 97,5 (0 reamostragens descartadas). Pneumonia (label 1) = positiva. Estimativa pontual vem do teste original, não da média do bootstrap. Os 6 modelos compartilham as mesmas reamostragens. Saídas em `results/test/`: `predictions.csv`, `test_point_metrics.csv`, `confusion_matrices.csv`, `test_metrics.csv`, `roc_curves.png`, `test_summary.txt`.
- Figura ROC (Figura 2): 8,5 × 7,5 cm, 600 dpi, 6 curvas, SVM-combinado em linha mais grossa, AUC pontual na legenda, diagonal tracejada, vírgula decimal nos eixos. Sem bandas de IC.
- Figura 1 (3.2): 2 linhas × 3 colunas (Normal/Pneumonia × Original/Cinza 256×256/CLAHE), rótulos (a) a (f) por linha, 8,5 × 6 cm, 300 dpi, escala fixa 0–255; 1 imagem por classe sorteada no treino com `np.random.default_rng(RANDOM_SEED)` sobre a lista ordenada do `features.csv`, sem escolha por aparência. Sorteadas: `train/NORMAL/IM-0297-0001.jpeg` (1415×1708, 1 canal) e `train/PNEUMONIA/person573_bacteria_2369.jpeg` (832×1168, 1 canal, bacteriana). Legenda com fonte (Mooney, 2018); nomes dos arquivos só no md/código. Já inserida no Word.
- Agradecimentos: antes da Bibliografia; texto escrito no fim, com o uso real de cada LLM.
- Texto de 4.1 (2026-11-14): passado; só contraste, dissimilaridade e homogeneidade (diferença > 1 dp) com números; energia, correlação e LBP descritos sem números; diferenças entre modelos sem valor numérico de subtração (evita divergência de arredondamento); "AUC de seleção" com 16 configurações por conjunto (SVM) e 9 (RF). Tabela 2 = hiperparâmetros e AUC média ± dp, em ordem decrescente.
- Texto de 4.2 (2026-11-14): passado; Tabela 3 (métricas com IC entre parênteses) e Tabela 4 (VN/FP/FN/VP), em ordem decrescente de AUC no teste; sem ranking (RF-combinado com AUC pontual maior que o SVM-combinado, IC sobrepostos, modelo escolhido não alterado); queda da AUC (validação cruzada → teste) só registrada, causa remetida à Seção 5; acurácia complementar (acima de 0,625 em todos); falsos positivos > falsos negativos em todos os modelos; Figura 2 com leitura mínima (curvas acima da diagonal, com cruzamentos).
- Texto de 5 (2026-11-15): sete parágrafos sem subseções: síntese; queda da AUC; tipos de erro e limiar; combinação dos descritores e SVM × RF; Ignat e Găină (qualitativo); limitações; trabalhos futuros com o CNN e frase de fecho. Revisado a pedido do usuário: "diferença" (nunca "discrepância"); queda da AUC com duas hipóteses; sem "Em uma triagem"; combinação: "não é possível afirmar que combinar os descritores melhora o resultado"; AUC "bem acima de 0,5". Frase de fecho com "antes de qualquer uso em triagem" (proposta padrão: manter).

## 5. Números que se repetem
- Pastas Kaggle (normal/pneumonia): treino 1.341/3.875 = 5.216; validação 8/8 = 16; teste 234/390 = 624. Soma 5.856 imagens (a descrição do Kaggle cita 5.863).
- Kermany et al. (2018a), treino: 3.883 pneumonia (2.538 bacteriana + 1.345 viral) e 1.349 normais = treino + validação do Kaggle. Teste: 234 normais e 390 pneumonia (242 bacteriana + 148 viral).
- Formato (verificado por código, 2026-11-07): todas .jpeg, uint8; 5.573 com 1 canal e 283 com 3 canais; altura 127–2.713 (mediana 888); largura 384–2.916 (mediana 1.281); 58 com lado menor que 256 px.
- Pacientes (ID pelo nome do arquivo): treino 3.654 (1.211 normal, 2.443 pneumonia); validação 15; teste 428; total 4.097 (1.444 normal, 2.653 pneumonia). Nenhum ID compartilhado entre as pastas. 5.856 imagens ÷ 4.097 = 1,43 imagem por ID.
- Imagens por paciente: treino, 643 de 3.654 pacientes (17,6%) têm mais de 1 imagem (máx. 30), somando 2.205 de 5.216 imagens (42,3%); teste, 82 de 428 (19,2%) (máx. 9), somando 278 de 624 imagens (44,6%).
- Treino + validação (usados na validação cruzada): 5.232 imagens e 3.669 pacientes (3.654 + 15); 74,2% pneumonia.
- Oferta e demanda (Christensen et al., 2025a, 2025b): radiologistas +25,7% (2023–2055, se as vagas de residência não crescerem); imagem +16,9% a +26,9% (radiografia e fluoroscopia 17,8%).
- OMS (11 nov 2022): pneumonia = 14% das mortes de menores de 5 anos em 2019; 740.180 óbitos.

## 6. Afirmações a não errar (já corrigidas antes)
- Ignat e Găină (2023; autores Anca Ignat e Robert-Adrian Găină; evento VISIGRAPP): SVM linear e Random Forest rodam sobre vetores extraídos por CNN; não são abordagem clássica. Unificaram treino e validação (1.349 normais + 3.883 pneumonia) e mantiveram o teste original (234 + 390), como nós. Mas reportam tudo no teste e destacam os melhores por acurácia no teste (Tabelas 4–8); o foco do artigo é selecionar imagens de treino por clustering. Não escrever que escolheram modelos sem usar o teste. Sem pré-processamento. Sem validação cruzada nem agrupamento por paciente descritos; sem IC. Citam o registro Mendeley como v3, mas baixaram os dados do Kaggle.
- Comparação com Ignat e Găină (2023) é referência qualitativa, não controlada. Nas dez redes (Tabelas 1 e 2 do artigo): acurácia SVM 85,58–93,59%, RF 89,26–92,15%; AUC SVM 0,8470–0,9171, RF 0,8585–0,8970. Nossa acurácia (74,7–80,6%) abaixo de todas as deles; nossa AUC (0,8141–0,8752) sobrepõe só a parte inferior das deles. Não escrever que as AUC ficaram "abaixo". Sem comparação numérica com Rianti et al. (2025) (artigo não lido).
- Não afirmar "5.856 pacientes": o artigo do Cell escreve "patients" (5,856 no treino e 624 no teste), mas a conta bate com imagens. Pelos IDs nos nomes dos arquivos há 4.097 pacientes distintos; isso indica que o artigo conta imagens, mas é inferência (a base não traz metadados de paciente).
- Não afirmar independência de pacientes entre as pastas: só "nenhum ID compartilhado pelos nomes dos arquivos". Os 94 normais em comum da primeira checagem eram artefato do prefixo NORMAL2- (IM-0117 no treino, NORMAL2-IM-0117 no teste), não vazamento.
- Cell (STAR Methods): imagens de baixa qualidade ou ilegíveis removidas; diagnósticos por dois médicos; o "evaluation set" foi conferido por um terceiro. Não trocar "evaluation set" por "teste" sem ressalva. Radiografias anteroposteriores de crianças de 1 a 5 anos.
- Dissimilaridade não está em Haralick et al. (1973); é medida do scikit-image. Energia no scikit-image = raiz do segundo momento angular.
- Definição de Random Forest: Breiman (2001). Pedregosa et al. (2011) só para a implementação.
- Kohavi (1995): citar apenas a recomendação de validação cruzada estratificada; não atribuir a ele a definição de estratificação nem o agrupamento por paciente.
- AUC: "resume o desempenho ao longo de todos os limiares" (Fawcett, 2006), não "independe do limiar".
- Objetivos: b) "Kermany, Zhang e Goldbaum (2018b)"; d) "validação cruzada estratificada e agrupada por paciente". Kermany 2018a = artigo Cell; 2018b = registro Mendeley, V2 (a versão citada na página do Kaggle).
- AUC da validação cruzada é de seleção (máximo de 75 configurações; 16 por conjunto no SVM e 9 no RF) e tende a ser otimista; o desempenho que vale é o do teste. Não usar o teste de fumaça (0,9389) como resultado.
- Análise das características é descritiva: não afirmar que os descritores "detectam" pneumonia. Uma AUC alta tem mais de uma explicação possível (textura informativa ou diferenças de aquisição/contraste global entre as classes); discutir como limitação, sem concluir. A 4.1 diz que três características diferiram em mais de 1 dp: não escrever "diferenças pequenas" para as características em geral.
- Teste: o "melhor modelo" (SVM-combinado) foi definido pela validação cruzada; não trocar depois de ver o teste. No teste o RF-combinado tem AUC pontual maior (0,8752 × 0,8350), mas os IC se sobrepõem; reportar sem afirmar superioridade. Sobreposição de IC não prova igualdade.
- Queda da AUC (validação cruzada → teste; SVM-combinado 0,9658 → 0,8350): causa não estabelecida. No texto, duas hipóteses: AUC de seleção (máximo entre configurações) e ID de paciente inferido pelo nome do arquivo (pode ter deixado imagens do mesmo paciente em partições diferentes). Aquisição/contraste entra só como ressalva sobre o que a AUC significa, não como causa da queda (as médias das características são praticamente iguais entre treino e teste). Não usar o argumento do desvio-padrão entre partições.
- Não usar "discrepância", "perfil" nem "Em uma triagem" no relatório.

## 7. Pendências (só as abertas)
1. Aplicar no Word: 4.2 (Tabelas 3 e 4, Figura 2) e 5 Discussão (confirmar se 4.2 já foi aplicado).
2. Discussão: passar o filtro de jargão (usuário marca os trechos que não entende, ou pede a passagem completa, com a proposta padrão aceita em "ok"); decidir se a frase final mantém "uso em triagem" (padrão: manter).
3. Validação contra results/ feita em 2026-11-15: única divergência (parágrafo duplicado na Discussão, 2º parágrafo) com edição passada; falta conferir a legenda da Figura 2 quando roc_curves.png entrar no Word.
4. Aplicar o Resumo atualizado no Word. Conclusão: não entra.
5. Agradecimentos: usuário informa o que Gemini, Copilot e Claude fizeram (uma linha cada).
6. Revisão final feita em 2026-11-16 (citações 18/18, Sumário, verbos, numeração). Abertos: duas edições do Resumo, ponto dos Agradecimentos, largura da Tabela 4.
7. Enviar ao orientador (meta 16/11; limite 17/11), avisando que na Introdução só o tempo verbal mudou.
- Feitas: verificação do dataset; edições de 3.1 a 3.5; Figura 1; bootstrap por paciente; `patient_ids.py`; interpolação por área e quantização em 3.2/3.3; objetivos b) e d); referências (Kermany 2018b = V2; Ignat e Găină corrigido e "procedimento semelhante" aplicado em 3.1; Kohavi, Zuiderveld, Ojala, Breiman, Efron e Mooney verificados por busca em 2026-11-14); Tabela 1.

## 8. Resultados e decisões novas
- Extração (2026-11-07): 5.856 imagens; 15 características (5 GLCM + 10 LBP); 0 NaN; soma LBP = 1; contagens por pasta e rótulo = Tabela 1; 291 s. GLCM (mín / média / máx): contraste 0,63 / 3,25 / 8,02; dissimilaridade 0,43 / 1,04 / 1,75; homogeneidade 0,47 / 0,63 / 0,80; energia 0,08 / 0,12 / 0,33; correlação 0,91 / 0,97 / 0,99. Saída em `results/features/features.csv`.
- Análise das features (2026-11-07, só treino para classes): contraste 4,03 (dp 0,69) normal × 2,98 (dp 0,87) pneumonia; dissimilaridade 1,20 × 0,98; homogeneidade 0,588 × 0,641 (diferenças > 1 dp); energia e correlação quase iguais entre classes; LBP com diferenças pequenas (lbp_4 maior em normais, lbp_9 e lbp_7 maiores em pneumonia). Distribuições se sobrepõem. Médias por pasta (treino/teste) praticamente iguais (ex.: contraste 3,25/3,25); validação (16 imagens) ruidosa. Diagnóstico apenas; não entra na seleção. Cautela: proporção de classes difere entre pastas (74% × 62,5% pneumonia), então a comparação por pasta é indício fraco. Saída em `results/features/feature_analysis.txt`.
- Partições (2026-11-09): 5.232 imagens, 3.669 pacientes; partições de 1.046–1.047 imagens, 732–735 pacientes e 74,2–74,3% de pneumonia; sem paciente em duas partições. Teste de fumaça (SVM RBF, C=1, gamma=0,01, 15 características, só para validar o fluxo): AUC 0,9326 / 0,9433 / 0,9401 / 0,9429 / 0,9358, média 0,9389 ± 0,0047. Não é resultado final. Saídas em `results/cv/folds.csv` e `folds_summary.txt`.
- Busca em grade (2026-11-09): 75 configurações × 5 partições, 244 s. Melhor de cada modelo (AUC média ± dp na validação cruzada): SVM-combinado 0,9658 ± 0,0049 (C=10, gamma=0,1); RF-combinado 0,9541 ± 0,0057 (500 árvores, sem limite); SVM-LBP 0,9512 ± 0,0030 (C=10, gamma=0,1); RF-LBP 0,9483 ± 0,0049 (500, sem limite); SVM-GLCM 0,9424 ± 0,0042 (C=100, gamma=0,1); RF-GLCM 0,9333 ± 0,0086 (500, sem limite). Melhor geral: SVM-combinado (C=10, gamma=0,1). Combinar GLCM+LBP melhora os dois classificadores; SVM > RF em todos os conjuntos (margem pequena no LBP, dentro do desvio). Borda da grade: RF (500 árvores, sem limite) e SVM-GLCM (C=100); o SVM-combinado é interior. Limitação: grade fixa. AUC de seleção, possivelmente otimista; vale o teste. Saídas em `results/cv/grid_all.csv`, `grid_best.csv`, `grid_summary.txt`.
- Teste final (2026-11-09; pneumonia = positiva; estimativa [IC 95%]; TN/FP/FN/TP):
  | Modelo | Sensibilidade | Especificidade | AUC | Acurácia | TN/FP/FN/TP |
  |---|---|---|---|---|---|
  | SVM-combinado | 0,8974 [0,8689–0,9249] | 0,6538 [0,5942–0,7117] | 0,8350 [0,8001–0,8678] | 0,8061 [0,7757–0,8348] | 153/81/40/350 |
  | RF-combinado | 0,9103 [0,8866–0,9354] | 0,6068 [0,5410–0,6707] | 0,8752 [0,8484–0,9005] | 0,7965 [0,7651–0,8276] | 142/92/35/355 |
  | SVM-LBP | 0,8744 [0,8429–0,9038] | 0,6282 [0,5636–0,6942] | 0,8266 [0,7925–0,8609] | 0,7821 [0,7487–0,8132] | 147/87/49/341 |
  | RF-LBP | 0,9128 [0,8844–0,9390] | 0,5812 [0,5164–0,6500] | 0,8541 [0,8240–0,8846] | 0,7885 [0,7537–0,8223] | 136/98/34/356 |
  | SVM-GLCM | 0,8615 [0,8279–0,8942] | 0,6368 [0,5746–0,7018] | 0,8141 [0,7765–0,8473] | 0,7772 [0,7437–0,8090] | 149/85/54/336 |
  | RF-GLCM | 0,8974 [0,8680–0,9251] | 0,4957 [0,4351–0,5628] | 0,8377 [0,8069–0,8661] | 0,7468 [0,7110–0,7825] | 116/118/40/350 |
  Leitura descritiva: sensibilidade 0,86–0,91 nos 6 modelos; especificidade 0,50–0,65 com IC mais largos (234 normais no teste); RF-GLCM tem IC de especificidade que inclui valores abaixo de 0,50; AUC do teste é bem menor que a da validação cruzada em todos os modelos.
- Queda da AUC validação cruzada → teste (2026-11-15): SVM-combinado 0,1308; RF-combinado 0,0789; SVM-LBP 0,1246; RF-LBP 0,0942; SVM-GLCM 0,1283; RF-GLCM 0,0956 (SVM 0,12–0,13; RF 0,08–0,10). No teste o RF tem AUC pontual maior que o SVM nos três conjuntos (na validação cruzada era o contrário); o conjunto combinado tem a maior AUC nos dois classificadores nos dois cenários; IC sobrepostos entre combinado e isolados.

## 9. Código e estrutura
chest-xray-pneumonia-classical/
├── data/raw/{train,val,test}/{NORMAL,PNEUMONIA}/
├── docs/ project_state.md, references.txt
├── src/ config.py, patient_ids.py, preprocessing.py (preprocess + load_resized),
│ 01_verify_dataset.py, 02_extract_features.py, 03_cross_validation.py,
│ 03b_grid_search.py, 05_preprocessing_figure.py, 06_feature_analysis.py (todos rodados),
│ 04_final_test.py (rodado)
├── results/ dataset_verification.txt, features/, cv/, test/, figures/
├── requirements.txt, .gitignore (data/, results/features/, .venv/), .venv/

- `config.py`: caminhos (ROOT, DATA_DIR, RESULTS_DIR, FEATURES_DIR, CV_DIR), SPLITS, CLASSES, IMAGE_EXTENSIONS, RANDOM_SEED = 42, parâmetros de pré-processamento (IMG_SIZE, CLAHE_CLIP, CLAHE_GRID), de características (GLCM_*, LBP_*) e CV_FOLDS = 5.
- Ambiente: venv com opencv-python, scikit-image, scikit-learn, numpy, pandas, matplotlib.
- Cada script salva sua saída em `results/` e o usuário devolve ao chat só o resumo.

## 10. Plano diário (aceito em 2026-11-07, refeito em 2026-11-15; metas; marcar [x]; o que atrasar desliza para o dia seguinte; as datas fixas são só 23/11 e 30/11)
- [x] Até 14/11: dataset, características, validação cruzada, busca em grade, teste final, referências fechadas, 4.1 redigido.
- [x] 15/11: 4.2 e 5 Discussão redigidos; md revisado.
- [ ] 16/11: aplicar 4.2 e 5 no Word; validar o relatório contra `results/` (chat novo, seção 11); Resumo final e Agradecimentos; enviar a versão completa ao orientador (meta; limite 17/11).
- [ ] 17–18/11: orientador revisa (retorno em 1 a 2 dias); módulos de estudo 1 e 2.
- [ ] 18–20/11: correções do orientador; módulos 3 a 6.
- [ ] 21/11: formatação ABNT e revisão final (números, "Seção 5", posição das figuras, tempo verbal).
- [ ] 22/11: módulo 7 (simulação de banca); folga.
- [ ] 23/11: entrega do relatório.
- [ ] 24–29/11: slides e ensaio.
- [ ] 30/11: apresentação oral.
- Módulos de estudo (decisão de 2026-11-14): 1 problema e ideia geral, 2 pré-processamento, 3 características, 4 classificadores, 5 validação, 6 métricas, 7 simulação de banca.

## 11. Para o próximo chat
- Anexar: este md; `references.txt`; o relatório do Word (.docx ou PDF); de `results/`: `test/test_metrics.csv`, `test/confusion_matrices.csv`, `test/test_summary.txt`, `cv/grid_best.csv`, `cv/grid_summary.txt`, `cv/folds_summary.txt`, `features/feature_analysis.txt`, `dataset_verification.txt`.
- Primeira tarefa (pendência 3): validar o relatório. Montar a lista de cada número citado (Resumo a Discussão, Tabelas 1 a 4, legenda das figuras), com a fonte em `results/` ou na seção 5 deste md, e marcar "confere" ou "não confere". Devolver só as divergências, com a edição pontual (trocar X por Y). Não reescrever seções.
- Não conseguir verificar um número (arquivo ausente): marcar [?], nunca estimar.
- Depois: Resumo final e Agradecimentos (regra de decisões com padrão "ok"); conferências finais (pendência 6); módulos de estudo a partir de 17/11.