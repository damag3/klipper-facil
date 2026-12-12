# tools

*Português · English abaixo / below*

## Português
### `check_i18n.py`
`python3 tools/check_i18n.py` confirma que todos os textos `t('...')` da página e os nomes dos passos têm tradução em `web/i18n.js`, e que os
`{marcadores}` são os mesmos nas duas línguas. Sai com código 1 se faltar alguma coisa. Corre-o sempre que mudares um texto da página.

Os textos estáticos do HTML não são analisados por este script: são detetados no navegador (ver `web/README.md`, modo de depuração `KF_DEBUG`).

## English
### `check_i18n.py`
`python3 tools/check_i18n.py` checks that every `t('...')` text in the page and the step names have a translation in `web/i18n.js`, and that the
`{placeholders}` are the same in both languages. It exits with code 1 if anything is missing. Run it whenever you change a text in the page.

Static HTML texts are not analysed by this script: they are detected in the browser (see `web/README.md`, `KF_DEBUG` debug mode).
