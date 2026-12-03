# Foco: temas calmos para o Securo

Cinco temas de cores para o [Securo](https://github.com/securo-finance/securo), feitos para a tela distrair menos: uma única cor de destaque, gráficos discretos e contraste confortável para ler por muito tempo. Cada tema tem versão clara e escura.

Servem a quem se distrai com cor demais, como pessoas com TDAH, a quem tem baixa visão e a quem passa horas olhando para números. O nome diz o efeito, não o diagnóstico: ninguém precisa se declarar para escolher.

O plugin só muda cores. Não roda código, não acessa a internet e não lê seus dados.

## Como usar

1. No Securo, abra o catálogo de plugins e instale **Foco**.
2. Na biblioteca, abra a aba **Temas** e escolha um dos cinco.
3. Claro, escuro ou "seguir o sistema" continua sendo escolhido à parte, nas preferências, como você já faz hoje.

A escolha fica salva na sua conta. Para voltar ao visual original, escolha de novo o tema padrão do Securo.

Se o catálogo de plugins não aparece, o Securo precisa estar na versão 0.24.0 ou mais nova e quem administra a instalação precisa ter ligado os plugins (`PLUGINS_ENABLED`).

## Qual escolher

Os cinco seguem as mesmas regras. Só a cor muda.

| Tema | Cor de destaque | Como é |
|---|---|---|
| Foco Ardósia | Azul | Sóbrio; um bom ponto de partida |
| Foco Sálvia | Verde acinzentado | Tranquilo, um pouco mais frio |
| Foco Areia | Ocre | Fundo e cinzas quentes |
| Foco Ameixa | Roxo-rosado | Discreto, com um pouco mais de cor |
| Foco Grafite | Cinza | Sem cor nenhuma; o mais neutro |

## O que muda na tela

- **Uma cor de destaque só.** O botão principal, o item ativo do menu e o contorno de foco do teclado usam a mesma cor. O resto fica em cinza.
- **Verde e vermelho só onde significam algo.** Aparecem em entradas e saídas, e em mais nenhum lugar. Um é mais claro que o outro, o que ajuda quem confunde as duas cores.
- **Gráficos em cores suaves.** As séries têm a mesma intensidade, então nenhuma fatia grita mais que as outras.
- **Texto fácil de ler, sem ofuscar.** O contraste é alto, mas não é preto puro sobre branco puro, que cansa em leitura longa.
- **Fundo liso.** Quase branco no claro; cinza-carvão, e não preto, no escuro.

A fonte não muda: o texto continua na fonte do próprio Securo.

## O que o tema não muda

Um tema do Securo troca cores, e só. Por isso:

- **As animações continuam.** Para ter menos movimento, ligue "reduzir movimento" nas configurações do seu sistema; o Securo respeita essa opção em parte.
- **O contorno dos campos de formulário é discreto.** Quem tem baixa visão pode ter dificuldade para ver onde um campo começa. O tema padrão do Securo tem a mesma limitação.
- **O vermelho das mensagens de erro** é o do Securo.
- **Em gráficos com muitas categorias**, as cores ficam parecidas. Use a legenda e os rótulos para distinguir.
- **A tela de entrada** não usa o tema.

## Detalhes técnicos

As medidas de contraste, o modo de gerar as cores e as instruções para mudar ou testar o plugin estão em [DETALHES.md](DETALHES.md).

## Créditos

- As regras de desenho vêm de [Making Content Usable for People with Cognitive and Learning Disabilities](https://www.w3.org/TR/coga-usable/) (W3C, COGA), das [WCAG](https://www.w3.org/TR/WCAG22/) e dos cartazes [Designing for accessibility](https://github.com/UKHomeOffice/posters/tree/master/accessibility) do Home Office do Reino Unido.
- O espaço de cor é o [OKLab/OKLCH](https://bottosson.github.io/posts/oklab/), de Björn Ottosson.
- O contrato de temas é do [Securo](https://github.com/securo-finance/securo).

## Licença

[AGPL-3.0-only](LICENSE), a mesma do Securo.
