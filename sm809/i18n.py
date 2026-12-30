"""Interface translations. English is the source text; other languages map from it.

The language follows the desktop locale; SM809_LANG=en or SM809_LANG=pt overrides it.
Text without a translation is shown in English.
"""

from __future__ import annotations

import os


def language() -> str:
    for var in ("SM809_LANG", "LC_ALL", "LC_MESSAGES", "LANG"):
        if os.environ.get(var):
            return os.environ[var][:2].lower()
    return "en"


PT = {
    # action editor
    "Mouse button": "Botão do mouse", "Key / combo": "Tecla / combinação", "Shortcut": "Atalho",
    "System & media": "Sistema e mídia", "Type text": "Digitar texto", "Macro": "Macro", "DPI": "DPI",
    "Auto click": "Auto click", "Special": "Especial", "Advanced": "Avançado",
    "Record keys…": "Gravar teclas…", "Press keys… (Esc cancels)": "Aperte as teclas… (Esc cancela)",
    "e.g. ctrl+shift+c, ctrl+backspace, shift, space, f13":
        "ex.: ctrl+shift+c, ctrl+backspace, shift, space, f13",
    "Held for as long as the mouse button is held.": "Fica pressionada enquanto você segura o botão do mouse.",
    "Text to type, e.g. your username (US layout, ASCII)":
        "Texto a digitar, ex.: seu usuário (layout US, sem acentos)",
    "Typed once per press. Up to ~60 characters, shared with macros.":
        "Digitado uma vez por toque. Até ~60 caracteres, somados às macros.",
    "While held": "Enquanto segura", "Press to start, press again to stop": "Um toque liga, outro desliga",
    "Fixed number of clicks": "Número fixo de cliques",
    "Clicks with": "Clica com", "Mode": "Modo", "Interval": "Intervalo", "Clicks": "Cliques",
    "About {rate:g} clicks per second": "Cerca de {rate:g} cliques por segundo",
    "Linux may ignore clicks this fast; use {0} ms or more.":
        "O Linux pode ignorar cliques tão rápidos; use {0} ms ou mais.",
    "Turning it off can leave the button held down; a normal click releases it.":
        "Ao desligar, o botão pode ficar pressionado; um clique normal solta.",
    "while held": "segurando", "on/off": "liga/desliga",
    "auto click: {button}, {ms} ms, {how}": "auto click: {button}, {ms} ms, {how}",
    "Any sm809 action string (see `sm809 actions`)": "Qualquer ação do sm809 (veja `sm809 actions`)",
    "enter some text": "digite algum texto",
    # window
    "Buttons": "Botões", "Performance && power": "Desempenho e energia", "Lighting": "Luzes",
    "Macros": "Macros", "Settings": "Ajustes",
    "  (active)": "  (ativo)", "Active on mouse: <b>{0}</b>": "Ativo no mouse: <b>{0}</b>",
    "Looking for the mouse…": "Procurando o mouse…", "Refresh": "Atualizar", "Profile:": "Perfil:",
    "Profile ▾": "Perfil ▾", "New…": "Novo…", "Duplicate…": "Duplicar…", "Rename…": "Renomear…",
    "Delete": "Excluir", "Save": "Salvar", "Save && apply": "Salvar e aplicar",
    "Action": "Ação", "Reset to factory default": "Voltar ao padrão de fábrica",
    "  [profile switching]": "  [troca de perfil]", "  [fixed]": "  [fixo]",
    "This mouse revision can't remap the wheel (the vendor tool can't either).":
        "Esta versão do mouse não permite mudar o giro da roda (nem pelo programa oficial).",
    "Wheel + DPI+ profile switching is on, so this button is handled by the switcher (Settings tab). "
    "This binding applies when switching is off.":
        "A troca de perfil com roda + DPI+ está ligada, então ela controla este botão (aba Ajustes). "
        "Esta ação vale quando a troca estiver desligada.",
    # DPI, performance, lighting
    "Stages": "Níveis", "Start on stage": "Começar no nível", "Stage {0}": "Nível {0}",
    "Angle snap": "Correção de ângulo (angle snap)", "Motion sync": "Motion sync",
    "Ripple control": "Ripple control", "Wake on movement": "Acordar ao mover",
    "Lighting off while moving": "Apagar luzes ao mover", "Polling rate": "Taxa de resposta",
    "Lift-off distance": "Altura de leitura (lift-off)", "Sleep time (1-20)": "Tempo para dormir (1-20)",
    "Effect": "Efeito", "Colour (static only)": "Cor (só no modo fixo)", "Brightness": "Brilho",
    "Speed": "Velocidade", "default": "padrão",
    "Most effects ignore brightness and speed. Red/green/blue need brightness, so they default to full.":
        "A maioria dos efeitos ignora brilho e velocidade. Vermelho/verde/azul precisam de brilho, "
        "então usam o máximo por padrão.",
    # macros
    "Add": "Adicionar", "Rename": "Renomear", "Remove": "Remover", "Run once": "Rodar uma vez",
    "Repeat N times": "Repetir N vezes", "Repeat while held": "Repetir enquanto segura",
    "Repeat until any key": "Repetir até outro toque", "Repeat": "Repetições",
    "One step per line:\n  tap:a   down:ctrl   up:ctrl   delay:100\n"
    "  tap:KEY@MS waits MS after the key; mouse-left/right/middle work as keys":
        "Um passo por linha:\n  tap:a   down:ctrl   up:ctrl   delay:100\n"
        "  tap:TECLA@MS espera MS depois da tecla; mouse-left/right/middle valem como teclas",
    "● Record": "● Gravar", "■ Stop recording": "■ Parar gravação", "Insert text…": "Inserir texto…",
    "Clear": "Limpar", "Insert text": "Inserir texto", "Text to type:": "Texto a digitar:",
    "New macro": "Nova macro", "Rename macro": "Renomear macro", "Name:": "Nome:",
    "{0} events, {1} of {2} bytes": "{0} eventos, {1} de {2} bytes",
    "'{0}' is bound to {1}. Rebind those buttons first.":
        "'{0}' está em uso em: {1}. Mude esses botões primeiro.",
    # settings
    "Profile switching": "Troca de perfil",
    "Hold the wheel button and press DPI+ to switch to the next profile":
        "Segurar o botão da roda e apertar DPI+ troca para o próximo perfil",
    "Uses a small background service (started now and at login). A quick wheel click is still a middle "
    "click, holding it still holds the middle button, and DPI+ alone still raises DPI. Profiles in the "
    "order they're switched through (untick to skip):":
        "Usa um pequeno serviço em segundo plano (inicia agora e no login). O clique rápido na roda "
        "continua sendo o clique do meio, segurar continua segurando, e DPI+ sozinho continua "
        "aumentando o DPI. Perfis na ordem de troca (desmarque para pular):",
    "Move up": "Subir", "Move down": "Descer", "Start service": "Iniciar serviço",
    "Service: running": "Serviço: rodando", "Service: not running": "Serviço: parado",
    "System": "Sistema",
    "Install device permission rule (asks for your password)":
        "Instalar permissão de acesso ao mouse (pede sua senha)",
    "Add to application menu": "Adicionar ao menu de aplicativos",
    "Switching setting saved — applying buttons…": "Troca de perfil salva — aplicando os botões…",
    "Installed. Replug the mouse or receiver if it still isn't accessible.":
        "Instalada. Se ainda não houver acesso, tire e recoloque o receptor ou o cabo.",
    "Added “SM809 Pro” to the application menu.": "“SM809 Pro” foi adicionado ao menu de aplicativos.",
    # profiles
    "Save changes to '{0}'?": "Salvar as mudanças em '{0}'?", "Saved '{0}'": "'{0}' salvo",
    "Can't save '{0}': {1}": "Não foi possível salvar '{0}': {1}",
    "Can't use the name '{0}'.": "Não é possível usar o nome '{0}'.",
    "Profile name:": "Nome do perfil:", "New profile": "Novo perfil",
    "Duplicate profile": "Duplicar perfil", "Rename profile": "Renomear perfil",
    "The default profile can't be renamed.": "O perfil padrão não pode ser renomeado.",
    "The default profile can't be deleted.": "O perfil padrão não pode ser excluído.",
    "Delete profile '{0}'?": "Excluir o perfil '{0}'?",
    "Import from Windows…": "Importar do Windows…", "Couldn't import: {0}": "Não foi possível importar: {0}",
    "Imported as '{0}'. Nothing was sent to the mouse yet.":
        "Importado como '{0}'. Nada foi enviado ao mouse ainda.",
    # device
    "Reading the mouse…": "Lendo o mouse…", "Mouse error: {0}": "Erro no mouse: {0}",
    "No SM809 Pro found — plug in the cable or the 2.4G receiver.":
        "Nenhum SM809 Pro encontrado — conecte o cabo ou o receptor 2.4G.",
    "Found on {0} but no permission — Settings → Install device permission rule.":
        "Encontrado em {0}, mas sem permissão — Ajustes → Instalar permissão de acesso ao mouse.",
    "Connected ({0}), no status reply.": "Conectado ({0}), mas o mouse não respondeu.",
    "<b>Connected</b> via {0} · battery {1}%{2} · DPI stage {3} · {4} Hz · {5}":
        "<b>Conectado</b> via {0} · bateria {1}%{2} · nível de DPI {3} · {4} Hz · {5}",
    " (charging)": " (carregando)", " · <i>read-only over Bluetooth</i>": " · <i>só leitura por Bluetooth</i>",
    "Device access: OK": "Acesso ao mouse: OK",
    "The mouse needs a udev rule so it can be configured without root.":
        "Falta instalar a permissão para configurar o mouse sem ser root.",
    "This replaces the settings stored on the mouse, and they can't be read back or backed up.\n\n"
    "Every button goes to what this profile shows, and macros stored on the mouse may be erased. "
    "Check the list of buttons before continuing.\n\nApply now?":
        "Isto substitui o que está gravado no mouse, e não dá para ler nem fazer backup antes.\n\n"
        "Todos os botões ficam como aparecem neste perfil, e as macros gravadas no mouse podem ser "
        "apagadas. Confira a lista de botões antes de continuar.\n\nAplicar agora?",
    "Applying to the mouse…": "Aplicando no mouse…", 
    "'{0}' sent via {1}. Buttons and macros can't be read back, so try them.":
        "'{0}' enviado via {1}. O mouse não informa botões e macros, então teste-os.",
    "The mouse didn't confirm: {0}. Move it closer to the receiver or use the cable, and apply again.":
        "O mouse não confirmou: {0}. Aproxime-o do receptor ou use o cabo e aplique de novo.",
    "'{0}' changed outside this window and was reloaded": "'{0}' mudou fora desta janela e foi recarregado",
    "'{0}' was changed outside this window. Replace those changes with what is shown here?":
        "'{0}' foi alterado fora desta janela. Substituir essas mudanças pelo que aparece aqui?",
    "Linux may ignore these clicks: leave {0} ms or more after each press and release.":
        "O Linux pode ignorar esses cliques: deixe {0} ms ou mais depois de cada aperto e soltura.",
    "Couldn't apply: {0}": "Não foi possível aplicar: {0}", "no SM809 Pro found": "nenhum SM809 Pro encontrado",
    "the mouse refuses settings changes over Bluetooth; connect the cable or the 2.4G receiver":
        "o mouse recusa mudanças por Bluetooth; conecte o cabo ou o receptor 2.4G",
}

# sm809 names (used in profiles and on the command line) -> what the interface shows.
LABELS_PT = {
    **{f"side{i}": f"lateral {i}" for i in range(1, 10)},
    "edge-front": "borda da frente", "edge-back": "borda de trás",
    "left": "esquerdo", "right": "direito", "middle": "meio", "back": "voltar", "forward": "avançar",
    "wheel-up": "roda para cima", "wheel-down": "roda para baixo",
    "dpi-up": "DPI +", "dpi-down": "DPI −", "dpi-cycle": "próximo DPI", "dpi-lock": "travar DPI",
    "disable": "desativado", "lighting-toggle": "ligar/desligar luzes",
    "lock": "bloquear tela", "show-desktop": "mostrar área de trabalho", "screenshot": "captura de tela",
    "copy": "copiar", "paste": "colar", "cut": "recortar", "undo": "desfazer", "redo": "refazer",
    "select-all": "selecionar tudo", "save": "salvar", "find": "buscar", "new-tab": "nova aba",
    "close-tab": "fechar aba", "reopen-tab": "reabrir aba", "next-tab": "próxima aba",
    "prev-tab": "aba anterior", "close-window": "fechar janela", "switch-window": "trocar janela",
    "delete-word": "apagar palavra",
    "player": "player de mídia", "prev-track": "faixa anterior", "next-track": "próxima faixa",
    "stop": "parar", "play-pause": "tocar/pausar", "mute": "mudo", "volume-up": "volume +",
    "volume-down": "volume −", "calculator": "calculadora", "my-computer": "meu computador",
    "file-manager": "gerenciador de arquivos", "power": "desligar", "sleep": "suspender",
    "screensaver": "protetor de tela", "brightness-up": "brilho da tela +",
    "brightness-down": "brilho da tela −", "browser": "navegador", "browser-search": "navegador: buscar",
    "browser-home": "navegador: início", "browser-back": "navegador: voltar",
    "browser-forward": "navegador: avançar", "browser-refresh": "navegador: recarregar",
    "off": "apagado", "stars-twinkle": "estrelas piscando", "colorful-streaming": "cores correndo",
    "seven-color-stretch": "sete cores deslizando", "seven-color-flashing": "sete cores piscando",
    "colorful-breath": "respiração colorida", "explosion-flash": "explosão",
    "colorful-coverage": "preenchimento colorido", "red": "vermelho", "green": "verde", "blue": "azul",
    "static": "cor fixa",
}

LANG = language()


def tr(text: str) -> str:
    return PT.get(text, text) if LANG == "pt" else text


def label(name: str) -> str:
    return LABELS_PT.get(name, name) if LANG == "pt" else name
