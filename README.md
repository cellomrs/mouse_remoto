<p align="center">
  <img src="web/icons/icon-192.png" width="96" alt="Mouse Remoto">
</p>

<h1 align="center">Mouse Remoto</h1>

<p align="center">
  Use o celular como touchpad e controle de mídia do PC — feito para o PC ligado na TV.<br>
  Sem app para instalar no celular: é uma página web (PWA) servida pelo próprio PC.
</p>

---

## Recursos

- **Touchpad** com aceleração: movimentos lentos para precisão, rápidos para atravessar a tela.
- **Gestos:** toque = clique, dois dedos = clique direito e rolagem, toque + arrastar = segurar clique.
- **Vários monitores:** botões para levar o cursor direto para a TV e **trava** para ele não fugir para o monitor da mesa.
- **Apps do PC:** abra os apps web instalados no PC (YouTube, Disney+, Prime Video…) direto na TV, já maximizados.
- **Digitar por voz ou teclado:** escreva ou fale no celular, revise e envie. Um toque em **Buscar no YouTube** faz a busca inteira no PC.
- **Mídia:** play/pause, volume e Espaço/F para players web.
- **Controles 🎛:** volume do PC num controle deslizante, botões próprios para YouTube e Netflix (voltar 10 s, legenda, velocidade, pular abertura…), desligar a tela, suspender, desligar e **timer para dormir**.
- **Instala como app** no Android e iPhone, com tela sempre ligada (modo HTTPS).
- **Ícone na bandeja** com QR Code e opção de **iniciar com o Windows**.
- **Protegido por token:** só quem escaneou o QR Code consegue controlar o PC.

## Requisitos

- **PC:** Windows 10/11 e Python 3.10+.
  Linux (X11) e macOS devem funcionar no modo terminal, mas não foram testados. Bandeja e autostart são só para Windows.
- **Celular:** qualquer navegador moderno (Chrome no Android, Safari no iPhone).
- PC e celular **na mesma rede Wi-Fi**.

## Instalação

```bash
git clone https://github.com/cellomrs/mouse_remoto.git
cd mouse_remoto
pip install -r server/requirements.txt
```

## Uso

### Início rápido

```bash
python server/main.py
```

1. Um QR Code aparece no terminal. Escaneie com a câmera do celular.
2. Na primeira vez, o Windows pergunta sobre o Firewall: permita na **Rede Privada**.
3. Pronto: deslize o dedo na área central para mover o cursor.

### Instalar como app (HTTPS)

Para adicionar à tela inicial do celular e impedir que a tela apague, o navegador exige HTTPS:

```bash
python server/main.py --https
```

Na primeira vez em cada celular, instale o certificado. No modo `--https`, o servidor também abre uma **página de instalação em HTTP** na porta seguinte (`http://<ip-do-pc>:8001`):

1. Abra a página de instalação de um destes jeitos:
   - escaneie o **primeiro QR Code** do terminal ("Primeira vez neste celular?");
   - na bandeja, use **Instalar certificado no celular**;
   - no app, toque em **Instalar certificado** na faixa amarela.
2. Toque em **Baixar certificado**. Se o Chrome avisar que o download não é seguro, toque em **Manter**.
3. Instale seguindo os passos da página:
   - **Android:** Configurações › Segurança › Mais configurações › Criptografia e credenciais › Instalar um certificado › Certificado de CA.
   - **iPhone:** Ajustes › Perfil Baixado › Instalar. Depois: Ajustes › Geral › Sobre › Ajustes de Confiança de Certificados › ative **Mouse Remoto CA**.
4. Reabra o navegador, toque em **Abrir o Mouse Remoto** e use **Adicionar à tela inicial**.

> Por que uma página HTTP separada? O Chrome bloqueia downloads em páginas com erro de certificado, e a página HTTPS tem esse erro até o certificado ser instalado. A página HTTP só oferece o certificado público e as instruções: ela não contém o token nem controla o PC.

O certificado é de uma autoridade criada no seu PC e **só vale para a rede local**: ela não consegue emitir certificados para sites da internet (veja [Segurança](#segurança)).

> **iPhone:** o app instalado não compartilha dados com o Safari. Na primeira abertura, cole o endereço do QR Code no campo que aparece na tela.

### Em segundo plano (bandeja do sistema)

```bash
pythonw server/main.py --tray --https
```

Roda sem janela de terminal. Clique no ícone da bandeja para ver o QR Code. Pelo botão direito:

| Opção | O que faz |
|---|---|
| Mostrar QR Code | Janela com o QR Code e o endereço |
| Instalar certificado no celular | QR Code da página de instalação do certificado (só com `--https`) |
| Copiar endereço | Copia a URL de acesso |
| Iniciar com o Windows | Liga/desliga a inicialização automática com as opções atuais |
| Gerar novo token… | Troca a senha de acesso e desconecta os celulares conectados |
| Sair | Encerra o servidor |

> O `pythonw.exe` é tratado pelo Firewall como um programa diferente do `python.exe`: permita-o também na **Rede Privada**. A permissão vale para as duas portas (8000 e 8001).

### Opções

| Opção | Descrição |
|---|---|
| `--https` | Serve via HTTPS (instalar como app, tela sempre ligada) e abre a página de instalação do certificado em HTTP na porta seguinte |
| `--tray` | Segundo plano com ícone na bandeja |
| `--port N` | Porta (padrão `8000`) |
| `--host H` | Interface de rede (padrão `0.0.0.0`) |
| `--new-token` | Gera um novo token de acesso |

## Gestos e controles

| No touchpad | Ação |
|---|---|
| Deslizar 1 dedo | Mover o cursor |
| Tocar | Clique esquerdo |
| Tocar duas vezes | Duplo clique |
| Tocar, tocar de novo e arrastar | Segurar o clique (arrastar barra de progresso, janelas) |
| Tocar com 2 dedos | Clique direito |
| Deslizar 2 dedos | Rolagem |

| Botões | |
|---|---|
| **🎛 Controles** | Volume, botões do player e energia (veja abaixo) |
| **▦ Apps** | Lista os apps web instalados no PC. Toque para abrir na tela selecionada (maximizado, com o cursor junto); **segure** para renomear |
| **Tela 1 / Tela 2** | Leva o cursor ao centro da tela. **Segure** para renomear (ex.: "TV") |
| **🔓 Travar** | Prende o cursor na tela selecionada |
| **Esc · Espaço · F** | Teclas comuns. Espaço e F controlam YouTube/Netflix (play e tela cheia) |
| **⌨ 🎤** | Abre o painel **Digitar no PC** (veja abaixo) |
| **⏮ ⏯ ⏭ 🔉 🔇 🔊** | Teclas de mídia do sistema (Spotify, players do Windows). Segure o volume para repetir |
| **Esquerdo · Direito** | Botões do mouse. Segure para manter pressionado |
| **Sens.** | Sensibilidade do cursor |

## Digitar no PC (teclado ou voz)

O botão **⌨ 🎤** abre um campo de texto no celular. Escreva com o teclado ou toque em **🎤 Falar**, confira o texto e escolha:

| Botão | O que faz no PC |
|---|---|
| **🔎 Buscar no YouTube** | Aperta `/` (atalho que vai para a caixa de busca), substitui o que estiver lá, digita e aperta Enter |
| **Enviar** | Digita onde o cursor de texto estiver |
| **Enviar + Enter** | Digita e aperta Enter. A tecla "enviar" do teclado do celular faz o mesmo |

**Substituir o texto que já está no campo do PC** (ligado por padrão) apaga antes o que já estava escrito no campo (Ctrl+A).

**Voz:** usa o reconhecimento de voz do Chrome, em português. Precisa do modo `--https` (app instalado), de internet e de permissão para o microfone. Sem isso, o 🎤 do próprio teclado do celular (Gboard) também escreve no campo.

## Controles (🎛)

| Seção | O que tem |
|---|---|
| **Volume do PC** | Controle deslizante do volume do Windows (0–100%) e botão de mudo. Mostra o volume atual, inclusive quando ele muda pelos botões 🔉/🔊 ou no próprio PC |
| **Vídeo** | Botões que mudam conforme a janela ativa no PC. **YouTube:** ⏪ 10 s, ⏯, 10 s ⏩, ±5 s, legenda, velocidade −/+, próximo vídeo, tela cheia. **Netflix:** ±10 s, ⏯, pular abertura, tela cheia. **Outros** (Prime Video, Disney+…): ←/→, Espaço, tela cheia. Os botões de avançar e voltar repetem se você segurar |
| **Energia** | 🖥 **Desligar tela** (apaga a TV/monitor; mexer o mouse religa), 🌙 **Suspender** e 🔌 **Desligar** o PC (pedem confirmação) |
| **Timer para dormir** | Escolha Suspender ou Desligar e o tempo (15 min a 2 h). O timer roda no PC: vale mesmo com o celular bloqueado. O tempo restante aparece no topo do app (⏲); toque em **Cancelar** para desfazer |

Os botões de vídeo mandam teclas para a **janela ativa** do PC. Se não funcionarem, toque uma vez no vídeo pelo touchpad para dar foco ao player.

## Apps do PC

O botão **▦** lista os **apps web (PWAs) instalados no Chrome ou no Edge** do PC, detectados pelos atalhos do menu Iniciar. Para adicionar um app, abra o site no Chrome do PC e use **⋮ › Transmitir, salvar e compartilhar › Instalar página como app**. Ele aparece na lista na próxima vez que o painel for aberto.

Ao tocar num app, ele abre **na tela selecionada na barra de telas** (ou na tela travada, ou onde o cursor estiver), já maximizado, e o cursor vai junto. O Chrome leva alguns segundos para abrir a janela; enquanto isso, o status mostra "Abrindo…". Programas comuns (não-PWA) não aparecem na lista.

## Segurança

- O endereço do QR Code contém um **token de acesso** aleatório. Sem ele, ninguém na rede consegue conectar. Não compartilhe o QR Code.
- Para revogar o acesso, use **Gerar novo token…** na bandeja ou `--new-token`.
- Páginas de outros sites abertas no celular não conseguem se conectar ao servidor.
- O celular só consegue abrir os apps da lista detectada no PC: ele envia apenas o identificador do app, nunca um caminho ou comando.
- A autoridade certificadora do modo HTTPS é restrita a `localhost`, ao nome do PC e a IPs de rede privada. Mesmo que a chave vaze, ela não serve para falsificar sites da internet no celular.
- No modo HTTP o token trafega sem criptografia na rede local. Em redes que não são suas, prefira `--https`.
- Ficam fora do Git: `server/token.txt`, `server/certs/` e `server/mouse_remoto.log`.

## Problemas comuns

| Sintoma | Solução |
|---|---|
| Celular não conecta | Mesma rede Wi-Fi? Liberou `python.exe`/`pythonw.exe` no Firewall na Rede Privada? |
| "Token inválido" | O token foi trocado. Escaneie o QR Code atual |
| "A porta 8000 já está em uso" | O servidor já está rodando (procure o ícone na bandeja) ou use `--port` |
| Não aparece "Adicionar à tela inicial" / tela apaga | Use `--https` e instale o certificado |
| Download do certificado bloqueado | Baixe pela página HTTP (`http://<ip>:8001`), não pela página HTTPS. Se o Chrome avisar, toque em **Manter** |
| A barra de telas sumiu | Normal com só um monitor ligado (ex.: TV desligada): ela só aparece com 2 ou mais |
| Não controla o Gerenciador de Tarefas ou instaladores | Limite do Windows para janelas de administrador. Rode o servidor como administrador se precisar |
| Linux com Wayland não move o cursor | O Wayland bloqueia injeção de input. Use uma sessão X11 |

## Estrutura

```text
server/   Servidor Python (FastAPI, WebSocket, pynput, bandeja)
web/      PWA servido ao celular (HTML, CSS, JS, Service Worker)
tools/    Gerador dos ícones
docs/     Especificação técnica completa
```

A especificação, com arquitetura, protocolo WebSocket e decisões de projeto, está em [docs/especifica_o_de_projeto_mouse_remoto_com_python_e_pwa.md](docs/especifica_o_de_projeto_mouse_remoto_com_python_e_pwa.md).
