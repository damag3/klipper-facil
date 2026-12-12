# web

*Português · English abaixo / below*

## Português
- `index.html` — a página inteira (HTML, CSS e JavaScript num só ficheiro, sem dependências).
- `i18n.js` — o dicionário de inglês (`window.KF_EN`).

### Como funcionam as traduções
- O texto-fonte é o **português**; o dicionário `i18n.js` tem `texto em português → texto em inglês`.
- No JavaScript, todo o texto passa por `t('texto em português {marcador}', {marcador: valor})`. Os `{marcadores}` têm de existir nas duas línguas.
- Os textos estáticos do HTML são detetados automaticamente (elementos só com texto e etiquetas simples como `<b>`, `<i>`, `<code>`, `<br>`, `<a>`),
  incluindo `placeholder` e `title`. Os nomes dos passos (`data-t`) são chaves do dicionário.
- O idioma fica em `localStorage` (`kf_lang`), por omissão segue o do browser, e trocá-lo recarrega a página. O servidor recebe-o no cabeçalho
  `X-Lang` e traduz as suas mensagens (erros, registo da compilação, passos do flash, `printer.cfg`).
- Depuração: com `window.KF_DEBUG = true` antes de a página carregar, os textos sem tradução ficam em `window.KF_MISSING`. A verificação
  automática está em `../tools/check_i18n.py`.
- Para outro idioma é preciso um dicionário como `i18n.js`, alargar a escolha de idioma em `index.html` e as mensagens `T(pt, en)` do servidor.

### Versões
`VERSAO` em `kf_server.py` e `VERSAO_PAGINA` em `index.html` têm de ser iguais. **Muda as duas** quando a página passar a precisar de uma rota ou ação nova
do servidor: se forem diferentes, a página mostra o aviso «o programa no Pi está desatualizado».

### API
`GET`: `/` · `/i18n.js` · `/api/versao` · `/api/status` · `/api/boards` · `/api/board?perfil=` · `/api/lcds` · `/api/uarts` · `/api/job` (compilação) · `/api/tarefa`
(testes, calibrações, ADXL) · `/api/temperaturas` · `/dl/<ficheiro>` (firmware compilado).
`POST`: `/api/generate` · `/api/save` · `/api/build` · `/api/acao` · `/api/stop` · `/api/reiniciar-klipper` · `/api/inverter` · `/api/rotation` · `/api/pa` ·
`/api/adxl/preparar` · `/api/uart/preparar` · `/api/reiniciar-pi`.

`/api/acao` só aceita ações de uma lista fixa (`kf_server.py`, `ACTIONS`): `endstops`, `probe`, `adxl`, `home`, `pid_hotend`, `pid_bed`, `shaper`, `shaper_x`,
`shaper_y`, `mesh`, `zoffset`, `z_down`, `z_up`, `z_accept`, `z_abort`, `save`, `mover_x`, `mover_y`, `mover_z`, `extrusor`, `extrusor_dir`, `esfriar`,
`pa_preparar`, `bltouch_down`, `bltouch_up`, `ecra_msg`, `ecra_apito`. Os parâmetros (temperaturas, passo) são validados com limites.

## English
- `index.html` — the whole page (HTML, CSS and JavaScript in one file, no dependencies).
- `i18n.js` — the English dictionary (`window.KF_EN`).

### How translations work
- The source text is **Portuguese**; the `i18n.js` dictionary maps `Portuguese text → English text`.
- In JavaScript, every text goes through `t('Portuguese text {placeholder}', {placeholder: value})`. The `{placeholders}` must exist in both languages.
- Static HTML texts are detected automatically (elements with only text and simple tags such as `<b>`, `<i>`, `<code>`, `<br>`, `<a>`), including
  `placeholder` and `title`. Step names (`data-t`) are dictionary keys.
- The language is stored in `localStorage` (`kf_lang`), defaults to the browser's, and changing it reloads the page. The server receives it in the
  `X-Lang` header and translates its own messages (errors, build log, flash steps, `printer.cfg`).
- Debugging: with `window.KF_DEBUG = true` before the page loads, untranslated texts are collected in `window.KF_MISSING`. The automated check is
  `../tools/check_i18n.py`.
- Another language needs a dictionary like `i18n.js`, a wider language choice in `index.html` and the server's `T(pt, en)` messages.

### Versions
`VERSAO` in `kf_server.py` and `VERSAO_PAGINA` in `index.html` must be equal. **Change both** when the page starts needing a new server route or action: if they
differ, the page shows the "the program on the Pi is out of date" warning.

### API
`GET`: `/` · `/i18n.js` · `/api/versao` · `/api/status` · `/api/boards` · `/api/board?perfil=` · `/api/lcds` · `/api/uarts` · `/api/job` (build) · `/api/tarefa` (tests, calibrations,
ADXL) · `/api/temperaturas` · `/dl/<file>` (built firmware).
`POST`: `/api/generate` · `/api/save` · `/api/build` · `/api/acao` · `/api/stop` · `/api/reiniciar-klipper` · `/api/inverter` · `/api/rotation` · `/api/pa` ·
`/api/adxl/preparar` · `/api/uart/preparar` · `/api/reiniciar-pi`.

`/api/acao` only accepts actions from a fixed list (`kf_server.py`, `ACTIONS`): `endstops`, `probe`, `adxl`, `home`, `pid_hotend`, `pid_bed`, `shaper`, `shaper_x`,
`shaper_y`, `mesh`, `zoffset`, `z_down`, `z_up`, `z_accept`, `z_abort`, `save`, `mover_x`, `mover_y`, `mover_z`, `extrusor`, `extrusor_dir`, `esfriar`,
`pa_preparar`, `bltouch_down`, `bltouch_up`, `ecra_msg`, `ecra_apito`. Parameters (temperatures, step) are validated against limits.
