# Lastro

**As fontes citadas por buscadores com IA sustentam as respostas em todos os idiomas?**

[English](README.md) · [Español](README.es.md) · Português

O Lastro é um benchmark aberto sobre fidelidade de citações. Ele faz perguntas equivalentes em
português, espanhol e inglês e registra as fontes associadas a cada frase da resposta.
Qualquer pessoa pode testar um idioma, comparar execuções ou contribuir com traduções.

> [!NOTE]
> **Status: pesquisa em andamento (v0.0.1).** Duas coletas exploratórias pequenas já foram
> feitas e ainda não há resultado confirmatório. O protocolo, as perguntas e o plano de análise
> continuam sendo refinados, e comentários sobre o método são bem-vindos: veja
> [Ajude a melhorar o Lastro](#ajude-a-melhorar-o-lastro). O [rascunho do paper](paper/)
> acompanha a pesquisa.

## Primeiros resultados (exploratórios)

São resultados de trabalho com amostras pequenas. Servem para testar o sistema e ajustar o
método; não demonstram um efeito geral do idioma.

**Piloto (rodada 1).** Quatro perguntas paralelas em inglês, espanhol e português, enviadas ao
GPT-6 Luna com busca web em 18 de dezembro de 2026. Cada par frase–citação passou por uma única
revisão assistida por IA, sem cegamento nem anotação humana independente.

| Idioma | Pares sustentados / verificáveis | Precisão de citação |
|---|---:|---:|
| Inglês | 3 / 8 | 37,5% |
| Espanhol | 6 / 8 | 75,0% |
| Português | 10 / 12 | 83,3% |

A ordem é a oposta da hipótese principal (inglês na frente), mas 28 pares verificáveis de
quatro perguntas são poucos demais para conclusões. Um caso mostra o que o Lastro procura: as
respostas em inglês e em espanhol disseram que o teto de faturamento do MEI subiria para
R$ 110 mil em 2027. A resposta em espanhol citou uma página do governo que traz o novo teto; a
resposta em inglês citou uma página que ainda mostra o teto antigo de R$ 81 mil. Mesmo modelo,
mesma afirmação, lastro diferente.

**Rodada 2.** 24 novos conjuntos de perguntas paralelas ([benchmarks/round-2](benchmarks/round-2/)),
equilibrados entre temas globais, brasileiros e espanhóis, somando 72 respostas. A cobertura de
citações, isto é, a proporção de frases com pelo menos uma citação, é quase idêntica entre idiomas:

| Idioma | Respostas | Frases citadas | Cobertura |
|---|---:|---:|---:|
| Inglês | 24 | 44 / 114 | 38,6% |
| Espanhol | 24 | 47 / 126 | 37,3% |
| Português | 24 | 52 / 140 | 37,1% |

A cobertura mede só se existe citação. Se essas 143 citações de fato sustentam suas frases é o
próximo passo, e a revisão das fontes está em andamento.

## Ajude a melhorar o Lastro

O Lastro é construído em público e o método deve melhorar com revisão externa. O que mais
ajuda agora:

- **Comentários sobre a metodologia.** Desenho das perguntas, protocolo de anotação, métricas
  ou plano estatístico. Abra uma issue, mesmo que seja um comentário curto.
- **Anotação independente.** Pelo menos 15% dos pares precisam de um segundo revisor
  independente antes de qualquer efeito de idioma ser reportado.
- **Revisão por falantes nativos.** Conferir se as perguntas em espanhol e português soam
  naturais e perguntam exatamente o mesmo que as em inglês.
- **Novos idiomas e buscadores.** Veja o [guia de idiomas](docs/adding-a-language.md) e as
  [orientações de contribuição](CONTRIBUTING.md).

## Teste local

Instale o [uv](https://docs.astral.sh/uv/) e execute a partir da raiz do repositório.

~~~bash
uv sync --locked --extra dashboard
uv run lastro langs
uv run lastro run --engine mock --lang pt
uv run lastro run --engine mock --lang en
uv run streamlit run src/lastro/dashboard.py --server.address 127.0.0.1
~~~

Carregue os arquivos JSONL da pasta runs/ no painel. Ele compara a proporção de frases com
citação e permite inspecionar as fontes de cada frase. A avaliação de quanto a fonte sustenta
a resposta segue um [protocolo separado de anotação](docs/protocol.md).

## Use a API com sua chave

Defina OPENAI_API_KEY no terminal e comece com uma pergunta para controlar o custo.

~~~bash
uv run lastro run --engine openai --lang pt --limit 1
~~~

Para usar um endpoint próprio compatível com a Responses API, defina LASTRO_API_KEY e informe
--base-url e --model. Veja o [guia de execução](docs/running.md) para os requisitos do
endpoint, cache e comparação de execuções.

Para experimentar com perguntas suas, crie um pacote JSONL no idioma desejado e passe
--langs-dir. Para contribuir com o conjunto paralelo oficial, siga
[o guia de idiomas](docs/adding-a-language.md) e as [orientações de contribuição](CONTRIBUTING.md).

O código usa a [licença MIT](LICENSE). Para citar o projeto, consulte [CITATION.cff](CITATION.cff).
