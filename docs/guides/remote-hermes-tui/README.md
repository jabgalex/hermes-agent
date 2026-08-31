# Remote Hermes TUI: guía multiplataforma

Esta guía explica cómo operar el Hermes TUI real que se ejecuta en un VPS desde Windows, Linux, macOS, iPhone, iPad o Android.

La idea central es separar cuatro piezas:

```text
Dispositivo del operador
        |
        | cliente SSH
        v
Tailscale (red privada WireGuard)
        |
        v
OpenSSH en el VPS
        |
        v
tmux (sesión persistente)
        |
        v
Hermes TUI
```

El cliente cambia según el ecosistema. El servidor, `tmux` y Hermes no tienen que cambiar.

## 1. Primera pregunta: ¿qué ecosistema usas?

Antes de proponer una solución, identifica el dispositivo principal:

| Ecosistema | Cliente recomendado | Costo base | Observación |
|---|---|---:|---|
| macOS | Terminal.app o iTerm2 | Gratis | SSH ya viene incluido |
| Windows | Windows Terminal + OpenSSH | Gratis | OpenSSH puede venir incluido; WSL es alternativa |
| Linux | Terminal + OpenSSH | Gratis | Cliente nativo y mejor soporte TUI |
| iPhone/iPad | Multiplex para SSH + tmux | Gratis con límites | Diseñado para sesiones tmux; comprobar versión mínima actual |
| Android | Termux + OpenSSH, o ConnectBot | Gratis | Termux es flexible; ConnectBot es más simple |

Si la persona necesita sólo operar Hermes, no necesita un IDE web ni una terminal web. Necesita:

1. Tailscale en el dispositivo y el VPS.
2. Un cliente SSH.
3. Una llave SSH o una credencial administrada de forma segura.
4. `tmux` en el VPS.
5. Hermes instalado en el VPS.

## 2. Ruta recomendada

La ruta conservadora es:

```text
Tailscale + SSH + tmux + Hermes TUI
```

No se recomienda exponer el TUI, `tmux` o un terminal web directamente a Internet.

### Servidor

```bash
# La instalación exacta depende de la distribución.
# Después de instalar Tailscale y autorizar el nodo:
tailscale ip -4

# Comprobar tmux
tmux -V

# Crear o recuperar una sesión persistente
tmux new -A -s hermes-tui
```

Dentro de `tmux`, arranca Hermes con el perfil correspondiente:

```bash
export HERMES_HOME=<HERMES_HOME>
hermes --tui
```

Usa el binario o ruta que indique la instalación de Hermes del servidor. No copies a ciegas la ruta de otra máquina.

## 3. Resultado esperado

Desde cualquier dispositivo autorizado:

```bash
ssh <usuario>@<TAILSCALE_IP>
tmux attach -t hermes-tui
```

La conexión SSH puede caer; la sesión `tmux` continúa en el VPS.

Para desconectar sin detener Hermes:

```text
Ctrl+B, después D
```

Para detener Hermes intencionalmente, usa la salida normal del TUI o `Ctrl+C` sólo cuando realmente quieras terminar ese proceso.

## 4. Documentos de esta guía

- [Arquitectura](architecture.md)
- [Preparación del servidor](server-setup.md)
- [Matriz de clientes por plataforma](client-matrix.md)
- [Operación diaria y continuidad](operations.md)
- [Solución de problemas](troubleshooting.md)
- [Seguridad](security.md)

## 5. Fuentes oficiales

- Hermes Agent: https://hermes-agent.nousresearch.com/docs
- Tailscale: https://tailscale.com/docs
- Tailscale pricing/personal: https://tailscale.com/pricing
- tmux: https://github.com/tmux/tmux/wiki
- tmux Getting Started: https://github.com/tmux/tmux/wiki/Getting-Started
- Multiplex: https://multiplexterm.dev/
- Multiplex App Store: https://apps.apple.com/us/app/multiplex-ssh-tmux-terminal/id6790074057
- OpenSSH para Windows: https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse
- PuTTY: https://puttyssh.org/
- Termux: https://termux.dev/
- ConnectBot: https://connectbot.org/
- Terminal de Apple: https://support.apple.com/guide/terminal/welcome/mac
