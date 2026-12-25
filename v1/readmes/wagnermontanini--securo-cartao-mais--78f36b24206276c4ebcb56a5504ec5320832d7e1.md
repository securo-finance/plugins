# Cartão Mais: fatura em PDF

Plugin para o [Securo](https://github.com/securo-finance/securo). O Cartão Mais (Credsystem) não tem exportação nem Open Finance; este plugin lê a fatura em PDF que chega por e-mail e importa compras, parcelas, pagamentos e faturas.

> **English:** a [Securo](https://github.com/securo-finance/securo) plugin that imports the PDF statement of the Brazilian Cartão Mais (Credsystem): purchases, installments, payments and bills. The file is read inside Securo. Unofficial: not affiliated with Credsystem or Securo.

Projeto pessoal, sem vínculo com a Credsystem nem com o Securo.

## Usar

1. Instale o plugin e crie a conexão com o PDF **original** do e-mail e a senha dele. Uma cópia feita com "Imprimir em PDF" perde o texto e não serve.
2. Todo mês, na página do plugin, clique em **Editar** na conexão e escolha a fatura nova. As anteriores continuam, e a ordem de envio não importa.

O campo **Limite disponível hoje** é opcional. Com ele, o que já foi gasto na fatura aberta aparece num lançamento único, "sem detalhe", até a fatura fechar.

## Como funciona

- Só importa se as somas fecharem ao centavo com o resumo da fatura.
- Parcelas futuras entram como pendentes e viram compras quando são faturadas.
- O saldo é o que ocupa o limite, parcelas futuras inclusive.
- O pagamento é reconhecido pela saída do banco com o nome CREDSYSTEM, se a conta estiver no Securo. Para isso o plugin lê os lançamentos, só leitura.
- O arquivo é lido dentro do Securo, sem acesso à rede. O PDF e a senha ficam guardados na conexão; a senha, cifrada.

## Limites

- **Testado com as faturas de um só cartão.** Se a sua for recusada, abra uma issue com a mensagem de erro, sem anexar a fatura e sem nomes ou valores seus.
- **Pago por uma conta fora do Securo,** o pagamento só aparece na fatura seguinte; até lá a fatura fica em aberto.
- **O ano não vem na fatura:** é deduzido do período.
- Anuidade futura não é prevista.
- Limite extra para lojas da rede não entra no limite do cartão.
- Compras internacionais não foram testadas. Se o formato mudar, a fatura é recusada com aviso.

## Desenvolver

```bash
python3 -m unittest discover -s tests
```

Os exemplos dos testes são fictícios. Nenhuma fatura real entra no repositório.

## Licença

AGPL-3.0.
