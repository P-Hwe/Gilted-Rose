Relatório de Refatoração — Gilded Rose Kata
Pedro Henri Gois da Silva -  GU3064344



Visão geral

O exercício consistiu em refatorar o código legado do sistema Gilded Rose e adicionar suporte à nova categoria de itens Conjurados (`Conjured`), que degradam a qualidade duas vezes mais rápido que itens normais.

A linguagem escolhida foi *Python*.

---

Processo de refatoração

1. Leitura e compreensão do código original

O primeiro passo foi ler o código original com atenção antes de tocar em qualquer linha. O método `update_quality` original é um bloco monolítico de `if/else` aninhados em até cinco níveis de profundidade, sem nenhuma abstração. Algumas observações imediatas:

- A lógica de `sell_in` e `quality` estava entrelaçada, dificultando raciocinar sobre cada parte isoladamente.
- Condições como `if item.quality < 50` apareciam duplicadas dentro do mesmo fluxo (redundância).
- A linha `item.quality = item.quality - item.quality` (para zerar a qualidade do Backstage Pass) é uma ofuscação desnecessária de `item.quality = 0`.
- Não havia nenhum teste automatizado — qualquer mudança era arriscada sem cobertura.

2. Escrever os testes antes de refatorar

Antes de alterar qualquer comportamento, escrevemos uma suíte de testes cobrindo todas as regras descritas na especificação:

- Item normal (degradação simples, degradação dupla pós-venda, piso em 0)
- Aged Brie (aumenta com o tempo, mais rápido pós-venda, teto em 50)
- Sulfuras (imutável)
- Backstage passes (aumentos escalonados por `sell_in`, zerado após o show)
- Conjured (degradação dupla e quádrupla)

Essa decisão foi a mais importante: com os testes no lugar, qualquer regressão seria detectada imediatamente.

. Extração de métodos auxiliares

O passo seguinte foi extrair responsabilidades em métodos privados pequenos e nomeados:

| Método | Responsabilidade |
|---|---|
| `_update_item(item)` | Despacha para a lógica correta por tipo de item |
| `_update_sell_in(item)` | Decrementa `sell_in` (exceto Sulfuras) |
| `_increase_quality(item, amount)` | Incrementa respeitando o teto de 50 |
| `_decrease_quality(item, amount)` | Decrementa respeitando o piso de 0 |
| `_update_backstage_pass(item)` | Lógica escalonada do Backstage Pass |

Isso eliminou toda a duplicação de `if item.quality < 50` e `if item.quality > 0`, centralizando as restrições em um único lugar.

4. Simplificação do fluxo principal

O método `_update_item` ficou um `if/elif` plano e legível: cada ramificação corresponde a exatamente uma categoria de item, sem aninhamento. A ordem de operações também ficou explícita: primeiro decrementa `sell_in`, depois atualiza `quality` com base no novo valor de `sell_in`.

 5. Adição dos Conjurados

Com a estrutura no lugar, adicionar `Conjured` foi trivial — um único `elif` usando `item.name.startswith("Conjured")` e chamando `_decrease_quality` com o dobro do valor normal.

---

 Comparação: antes × depois

Antes — nível de aninhamento
```
if ... and ...:
    if item.quality > 0:
        if item.name != "Sulfuras":
            item.quality = item.quality - 1
else:
    if item.quality < 50:
        item.quality = item.quality + 1
        if item.name == "Backstage passes...":
            if item.sell_in < 11:
                if item.quality < 50:
                    item.quality = item.quality + 1
            if item.sell_in < 6:
                if item.quality < 50:
                    item.quality = item.quality + 1
```

Depois — lógica equivalente
"
```python
if item.name.startswith("Conjured"):
    self._decrease_quality(item, 2 if item.sell_in >= 0 else 4)
else:
    self._decrease_quality(item, 1 if item.sell_in >= 0 else 2)
```
"


 Dificuldades encontradas

1. Entender a ordem das operações no código original
O código original decrementava `sell_in` no meio do método, e depois verificava `if item.sell_in < 0` para aplicar o comportamento pós-venda. Isso causava uma armadilha sutil: o Backstage Pass verificava `sell_in < 11` antes do decremento, mas os efeitos pós-venda eram checados depois. Mapear essa ordem corretamente foi o ponto mais delicado.

2. Garantir que os testes cobrissem as bordas corretas
O enunciado diz que a qualidade aumenta em 2 quando `sell_in ≤ 10` e em 3 quando `sell_in ≤ 5`. A ambiguidade é: esse valor é verificado antes ou depois do decremento de `sell_in`? Os testes ajudaram a fixar o comportamento esperado de forma inequívoca.

3. Não alterar a classe `Item`
A restrição de não modificar a classe `Item` (parte da kata original) impede o uso de polimorfismo direto — a solução mais elegante seria ter subclasses de `Item` com seu próprio `update`. Dentro da restrição, a solução com `startswith("Conjured")` e despacho por nome é a mais limpa possível.

---

Lições aprendidas

- Testes primeiro, sempre. Sem cobertura de testes, qualquer refatoração de código legado é uma aposta. Escrever os testes antes da refatoração deu confiança total para cada mudança.
- Nomeação importa mais que estrutura. Muito da confusão do código original vinha de não haver nomes que expressassem intenção. `_increase_quality` e `_decrease_quality` comunicam o que acontece; o código antigo exigia leitura linha por linha para deduzir.
- Extraia, não reescreva. A refatoração foi incremental — cada pequena extração foi validada pelos testes antes de seguir em frente. Reescrever tudo de uma vez teria introduzido erros difíceis de localizar.
- Código legado tem medo embutido. O nível de aninhamento do original não é acidente — é a acumulação de mudanças feitas por pessoas com medo de quebrar o que já funcionava. Testes removem esse medo.

---

Resultado

- 16 testes cobrindo todos os tipos de item e casos de borda — todos passando.
- Código reduzido de ~40 linhas densas para ~40 linhas legíveis, com responsabilidades claras.
- Suporte a `Conjured` adicionado em 4 linhas de código novo.
- Nenhuma alteração na classe `Item`.
