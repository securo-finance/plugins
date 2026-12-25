# Preto OLED: temas de preto verdadeiro para o Securo

Seis temas escuros para o [Securo](https://github.com/securo-finance/securo), com fundo totalmente preto. Em telas OLED e AMOLED, um ponto preto é um ponto desligado: não emite luz e não gasta bateria.

Os seis são iguais em tudo, menos na cor de destaque.

O plugin só muda cores. Não roda código, não acessa a internet e não lê seus dados.

## Como usar

1. No Securo, abra o catálogo de plugins e instale **Preto OLED**.
2. Na biblioteca, abra a aba **Temas** e escolha um dos seis.
3. Nas preferências, escolha o modo **Escuro**.

O terceiro passo importa: o preto só aparece no modo escuro. Em "Sistema", o Securo passa para o visual claro quando o seu aparelho estiver no modo claro.

A escolha fica salva na sua conta. Para voltar ao visual original, escolha de novo o tema padrão do Securo.

Se o catálogo de plugins não aparece, o Securo precisa estar na versão 0.24.0 ou mais nova e quem administra a instalação precisa ter ligado os plugins (`PLUGINS_ENABLED`).

## Qual escolher

| Tema | Cor de destaque |
|---|---|
| OLED Mono | Nenhuma: só preto, branco e cinza |
| OLED Azul | Azul-claro |
| OLED Esmeralda | Verde |
| OLED Âmbar | Amarelo-alaranjado |
| OLED Violeta | Lilás |
| OLED Rosa | Rosa |

## Vale a pena para a minha tela?

- **Celular ou notebook com tela OLED ou AMOLED:** sim. É onde o preto fica realmente preto e economiza bateria.
- **Tela LCD**, que é a da maioria dos monitores: funciona, mas não economiza energia, e o preto pode parecer acinzentado.
- **Uso em pouca luz:** é onde estes temas rendem mais. Em ambiente muito claro, o contraste forte pode cansar em leitura longa.

## O que muda na tela

- **Tudo preto.** Página, cartões e menu ficam no mesmo preto. Quem separa um bloco do outro é uma linha fina cinza.
- **Texto quase branco.** Branco puro sobre preto puro cria um brilho em volta das letras; por isso o texto é um cinza muito claro.
- **Cor só onde importa.** A cor de destaque, os gráficos e o verde e vermelho de entradas e saídas. O resto é cinza.

A fonte não muda: o texto continua na fonte do próprio Securo.

No modo claro, o tema muda só a cor de destaque e deixa o resto com o visual padrão do Securo.

## O que o tema não muda

- **Rastro ao rolar.** Em algumas telas OLED, o texto deixa um leve rastro durante a rolagem. É característica da tela. Se incomodar, o tema escuro padrão do Securo e o [Foco](https://github.com/augustaklug/securo-foco) usam cinza-escuro no lugar do preto.
- **A barra do navegador no celular e a tela de entrada** continuam nas cores do Securo, e não ficam pretas.
- **O contorno dos campos de formulário é discreto.** Quem tem baixa visão pode ter dificuldade para ver onde um campo começa.
- **O vermelho das mensagens de erro e as animações** são do Securo.

## Detalhes técnicos

As cores exatas, as medidas de contraste e as instruções para mudar ou testar o plugin estão em [DETALHES.md](DETALHES.md).

## Créditos

- O espaço de cor é o [OKLab/OKLCH](https://bottosson.github.io/posts/oklab/), de Björn Ottosson.
- O contrato de temas é do [Securo](https://github.com/securo-finance/securo).

## Licença

[AGPL-3.0-only](LICENSE), a mesma do Securo.
