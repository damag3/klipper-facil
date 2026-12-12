# Publicar no GitHub / Publishing on GitHub

*Português · English abaixo / below*

## Português
Objetivo: quem instala só descarrega **um ficheiro pequeno** (`Instalar-Klipper-Facil.bat`); o próprio Pi descarrega o resto do GitHub.
Tudo se faz pelo browser, sem linha de comandos. Os exemplos usam o utilizador `damag3` e o repositório `klipper-facil`.

### Primeira publicação
1. Em github.com: *New repository* → nome **`klipper-facil`** → **Public** → *Create repository*. Tem de ser público para o Pi descarregar sem iniciar sessão.
2. Descompacta o `klipper-facil-pi.zip` no PC. Na página do repositório carrega em *uploading an existing file*, arrasta o **conteúdo** da pasta
   (não o zip) e carrega em *Commit changes*. Se o browser não aceitar pastas, arrasta primeiro os ficheiros e depois cada pasta.
3. *Releases* → *Create a new release* → etiqueta `v1.0` → título «Klipper Fácil v1.0».
4. Na caixa de anexos arrasta **os dois ficheiros**: `klipper-facil-pi.zip` (com este nome exato) e `Instalar-Klipper-Facil.bat`.
5. Na descrição cola o texto de [`RELEASE-NOTES.md`](../RELEASE-NOTES.md) e carrega em *Publish release*.
6. O link para quem vai instalar é `https://github.com/damag3/klipper-facil/releases/latest/download/Instalar-Klipper-Facil.bat`.

Se usares outro utilizador ou outro nome de repositório, abre o `Instalar-Klipper-Facil.bat` no Bloco de Notas e muda a linha `set "REPO=..."` antes de o anexares.

### Publicar uma versão nova
1. Atualiza os ficheiros no repositório (*Add file → Upload files*, os ficheiros com o mesmo nome substituem os antigos).
2. Se a página passou a precisar de uma rota ou ação nova do servidor, muda `VERSAO` (`kf_server.py`) e `VERSAO_PAGINA` (`web/index.html`) para o mesmo valor novo.
3. Cria uma nova release (`v1.1`, …) com o `klipper-facil-pi.zip` novo. O `.bat` só precisa de ser anexado outra vez se mudar.
4. Quem já tem instalado corre o `.bat` outra vez: o instalador reinicia o serviço.

### Antes de publicar
- Confirma que nenhum ficheiro tem dados pessoais (palavras-passe, endereços da tua rede, nomes). O projeto não guarda nenhum.
- **Licença:** *Add file → Create new file*, nome `LICENSE`, e escolhe um modelo (*Choose a license template*). Sem licença, os outros veem o código
  mas não o podem reutilizar legalmente. A escolha é tua.
- Porque um `.bat` e não um `.exe`: um `.exe` sem assinatura costuma ser bloqueado pelo Windows (SmartScreen) e por antivírus; o `.bat` é texto que
  qualquer pessoa pode ler antes de o correr.

## English
Goal: people installing it only download **one small file** (`Instalar-Klipper-Facil.bat`); the Pi itself downloads the rest from GitHub.
Everything is done in the browser, with no command line. The examples use the user `damag3` and the repository `klipper-facil`.

### First publication
1. On github.com: *New repository* → name **`klipper-facil`** → **Public** → *Create repository*. It must be public so the Pi can download without logging in.
2. Unzip `klipper-facil-pi.zip` on your PC. On the repository page click *uploading an existing file*, drag the **contents** of the folder (not the zip)
   and click *Commit changes*. If your browser does not accept folders, drag the files first and then each folder.
3. *Releases* → *Create a new release* → tag `v1.0` → title "Klipper Fácil v1.0".
4. In the assets box drag **both files**: `klipper-facil-pi.zip` (with exactly this name) and `Instalar-Klipper-Facil.bat`.
5. In the description paste the text from [`RELEASE-NOTES.md`](../RELEASE-NOTES.md) and click *Publish release*.
6. The link for people installing is `https://github.com/damag3/klipper-facil/releases/latest/download/Instalar-Klipper-Facil.bat`.

If you use another user or repository name, open `Instalar-Klipper-Facil.bat` in Notepad and change the `set "REPO=..."` line before attaching it.

### Publishing a new version
1. Update the files in the repository (*Add file → Upload files*; files with the same name replace the old ones).
2. If the page now needs a new server route or action, change `VERSAO` (`kf_server.py`) and `VERSAO_PAGINA` (`web/index.html`) to the same new value.
3. Create a new release (`v1.1`, …) with the new `klipper-facil-pi.zip`. The `.bat` only needs to be attached again if it changed.
4. People who already installed it run the `.bat` again: the installer restarts the service.

### Before publishing
- Check that no file contains personal data (passwords, addresses of your network, names). The project stores none.
- **License:** *Add file → Create new file*, name it `LICENSE`, and pick a template (*Choose a license template*). Without a license, others can see the code
  but cannot legally reuse it. The choice is yours.
- Why a `.bat` and not an `.exe`: an unsigned `.exe` is usually blocked by Windows (SmartScreen) and antivirus; a `.bat` is plain text anyone can read before running it.
