# Spending by weekday

A [Securo](https://github.com/securo-finance/securo) report plugin: a heatmap of your spending by weekday and month, the day you spend the most on average, and your average spending on each day of the week.

What counts as spending follows Securo's own reports: debits only, your share of a split, nothing ignored, nothing in a category treated as a transfer or ignored, nothing dated after today (future installments) and no recurring projections.

## Install

Plugins with code need `PLUGINS_ENABLED=true` and the `plugins` Compose profile (see Securo's README). Then open **Plugins**, install *Spending by weekday*, and add it as a tab from the reports library.

It reads your transactions and categories for the period you pick (`transactions:read`, `categories:read`). It declares no network hosts, so nothing leaves your server.

## Development

No dependencies beyond the Python standard library.

```bash
python3 -m unittest discover -s tests
```

## License

MIT
