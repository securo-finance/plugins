# Temas de editor para o Securo

Treze temas de cores para o [Securo](https://github.com/securo-finance/securo), inspirados nas aparências mais conhecidas dos editores de código: GitHub, VS Code, One, Nord, Solarized, Rosé Pine, Everforest, Catppuccin, Gruvbox, Night Owl, Tokyo Night, Dracula e Monokai. Cada um tem versão clara e escura.

Se você já usa um desses temas no seu editor ou terminal, o Securo fica com a mesma cara.

O plugin só muda cores. Não roda código, não acessa a internet e não lê seus dados.

Este projeto não é afiliado a nenhum dos temas originais nem endossado por seus autores. Os nomes identificam de onde cada paleta vem; os créditos estão [no fim](#créditos).

## Como usar

1. No Securo, abra o catálogo de plugins e instale **Temas de editor**.
2. Na biblioteca, abra a aba **Temas** e escolha um dos treze.
3. Claro, escuro ou "seguir o sistema" continua sendo escolhido à parte, nas preferências. Cada tema traz as duas versões, e o Securo usa a que corresponde ao modo.

A escolha fica salva na sua conta. Para voltar ao visual original, escolha de novo o tema padrão do Securo.

Se o catálogo de plugins não aparece, o Securo precisa estar na versão 0.24.0 ou mais nova e quem administra a instalação precisa ter ligado os plugins (`PLUGINS_ENABLED`).

## Qual escolher

Do mais sóbrio ao mais colorido:

| Tema | Versão clara | Versão escura | Cor de destaque | Como é |
|---|---|---|---|---|
| GitHub | Light | Dark | Azul | Cinzas frios; a cor fica nos gráficos |
| VS Code | Light+ | Dark+ | Azul | O padrão do Visual Studio Code; o mais familiar para quem programa |
| One | One Light | One Dark | Azul | Cores suaves, pouco saturadas |
| Nord | Snow Storm | Polar Night | Azul-gelo | Frio e contido |
| Solarized | Light | Dark | Azul | Fundo com cor própria: creme ou azul-petróleo |
| Rosé Pine | Dawn | Moon | Lilás | Rosado e suave, de baixo contraste |
| Everforest | Light | Dark | Verde-água | Verde-musgo sobre creme ou cinza-esverdeado |
| Catppuccin | Latte | Mocha | Lilás | Tons pastel, muitas cores |
| Gruvbox | Light | Dark | Laranja | Quente e terroso |
| Night Owl | Light Owl | Night Owl | Verde-água no claro, azul no escuro | Azul-marinho profundo; pensado para pouca luz e para daltonismo |
| Tokyo Night | Day | Night | Azul | Escuro profundo com cores acesas; na versão clara, o texto é azul |
| Dracula | Alucard | Dracula | Roxo | Verde, rosa e amarelo fortes no escuro |
| Monokai | Monokai claro | Monokai | Ciano | O mais vivo |

Se a ideia é distrair menos, e não lembrar um editor, veja o plugin [Foco](https://github.com/augustaklug/securo-foco).

## O que é igual ao editor e o que não é

- **As cores são as do tema original.** Fundo, texto e cor de destaque vêm da paleta publicada por cada autor. As cores de sintaxe do editor viram as cores dos gráficos.
- **Algumas cores foram clareadas ou escurecidas.** O Securo exige texto mais legível do que um editor exige. O caso mais visível é o cinza de comentário, que aqui vira o texto secundário (datas, rótulos) e ficou mais forte em quase todos os temas. O tom da cor é mantido.
- **A fonte não muda.** O texto continua na fonte do próprio Securo, e não na fonte monoespaçada de um editor.
- **Monokai claro não é um tema oficial.** É uma versão clara feita para este plugin, com as cores do Monokai clássico.

A lista completa das cores alteradas, tema por tema, está em [DETALHES.md](DETALHES.md).

## O que o tema não muda

- **Verde e vermelho de entradas e saídas** são os de cada tema, e em alguns os dois têm claridade parecida. Quem confunde as duas cores deve se guiar pelo sinal e pelo rótulo.
- **O contorno dos campos de formulário é discreto.** Quem tem baixa visão pode ter dificuldade para ver onde um campo começa. O tema padrão do Securo tem a mesma limitação.
- **O vermelho das mensagens de erro e as animações** são do Securo.
- **A tela de entrada** não usa o tema.

## Detalhes técnicos

Como cada paleta foi adaptada, as medidas de contraste e as instruções para acrescentar um tema estão em [DETALHES.md](DETALHES.md).

## Créditos

As paletas pertencem a seus autores. Este plugin usa os valores de cor publicados por eles, com as adaptações descritas acima.

| Tema | Autor | Fonte | Licença |
|---|---|---|---|
| GitHub | GitHub, Inc. | [primer/primitives](https://github.com/primer/primitives) | MIT |
| One Light e One Dark | GitHub, Inc. (Atom) | [atom/atom](https://github.com/atom/atom), [atom/one-light-syntax](https://github.com/atom/one-light-syntax) | MIT |
| Monokai | Wimer Hazenberg | [monokai.nl](https://monokai.nl), [textmate/monokai.tmbundle](https://github.com/textmate/monokai.tmbundle); superfícies como na versão do [VS Code](https://github.com/microsoft/vscode) (MIT) | Sem licença publicada para o original |
| Solarized | Ethan Schoonover | [altercation/solarized](https://github.com/altercation/solarized) | MIT |
| Dracula e Alucard | Zeno Rocha e contribuidores | [dracula/dracula-theme](https://github.com/dracula/dracula-theme), [draculatheme.com/spec](https://draculatheme.com/spec) | MIT |
| Nord | Sven Greb | [nordtheme/nord](https://github.com/nordtheme/nord) | MIT |
| Gruvbox | Pavel Pertsev | [morhetz/gruvbox](https://github.com/morhetz/gruvbox) | MIT |
| Tokyo Night (Night) | Enkia | [tokyo-night/tokyo-night-vscode-theme](https://github.com/tokyo-night/tokyo-night-vscode-theme) | MIT |
| Tokyo Night (Day) | Folke Lemaitre | [folke/tokyonight.nvim](https://github.com/folke/tokyonight.nvim) | Apache-2.0 |
| Rosé Pine Dawn e Moon | Rosé Pine | [rose-pine/palette](https://github.com/rose-pine/palette), [rosepinetheme.com](https://rosepinetheme.com) | MIT |
| Everforest | sainnhe | [sainnhe/everforest](https://github.com/sainnhe/everforest) | MIT |
| VS Code Light+ e Dark+ | Microsoft | [microsoft/vscode](https://github.com/microsoft/vscode) (`extensions/theme-defaults`) | MIT |
| Night Owl e Light Owl | Sarah Drasner | [sdras/night-owl-vscode-theme](https://github.com/sdras/night-owl-vscode-theme) | MIT |
| Catppuccin Latte e Mocha | Catppuccin | [catppuccin/palette](https://github.com/catppuccin/palette) | MIT |

O espaço de cor usado nos ajustes é o [OKLab/OKLCH](https://bottosson.github.io/posts/oklab/), de Björn Ottosson. O contrato de temas é do [Securo](https://github.com/securo-finance/securo).

## Licença

O código e o manifesto deste plugin: [AGPL-3.0-only](LICENSE), a mesma do Securo. As paletas originais seguem as licenças da tabela acima.
