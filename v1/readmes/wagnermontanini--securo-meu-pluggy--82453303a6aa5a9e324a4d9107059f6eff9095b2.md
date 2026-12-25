# Meu Pluggy: segunda pessoa

Plugin para o [Securo](https://github.com/securo-finance/securo). Traz para um workspace as contas de outra pessoa da casa, lidas com o acesso gratuito do Meu Pluggy **dela**.

O Securo usa um cliente Pluggy por workspace, e o acesso gratuito vale só para os próprios dados. Por isso um casal que quer uma visão única precisa de um segundo acesso no mesmo workspace. É o caso do [securo#2591](https://github.com/securo-finance/securo/issues/2591); se ele for resolvido no Securo, este plugin deixa de ser necessário.

> **English:** a [Securo](https://github.com/securo-finance/securo) plugin that brings the accounts of a second person in the household into the same workspace, read with that person's own free Meu Pluggy access. Read-only. Unofficial: not affiliated with Pluggy or Securo.

Projeto pessoal, sem vínculo com a Pluggy nem com o Securo.

## Usar

A pessoa dona das contas, com o login dela em [passport.pluggy.ai](https://passport.pluggy.ai):

1. Conecta os bancos.
2. Em **Acesso via API**, cria o acesso e guarda o Client ID e o Client Secret. O segredo aparece uma vez só.
3. Em **Conexões na API**, copia o ID de cada conexão.

No Securo, instale o plugin, crie uma conexão e preencha os três campos. Os IDs vão separados por vírgula.

## O que faz

- Lê contas, cartões, faturas e lançamentos a cada 6 horas. Nunca escreve na Pluggy.
- Só acessa `api.pluggy.ai`.
- As chaves ficam cifradas pelo Securo.
- Transferências entre as pessoas podem ser casadas, porque os dois lados estão no mesmo workspace.

## Limites

- **Banco novo** exige acrescentar o ID à conexão: o acesso pessoal não lista conexões.
- **A autorização vence em um ano.** O plugin para e avisa qual banco renovar. O ID pode mudar.
- **Investimentos** não são importados.
- **Conta conjunta** conectada pelas duas pessoas aparece duas vezes. Conecte só de um lado.
- **Cartão cujo banco não informa o saldo** aparece com saldo zero.
- Todos do workspace veem as contas das duas pessoas.

## Desenvolver

```bash
python3 -m unittest discover -s tests
```

Para instalar sem publicar, veja [Testing locally](https://docs.usesecuro.com/docs/features/plugins/authoring).

## Licença

AGPL-3.0. A leitura dos campos segue a do provedor Pluggy do Securo, sob a mesma licença.
