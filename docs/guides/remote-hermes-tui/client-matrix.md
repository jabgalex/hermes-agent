# Matriz de clientes por plataforma

La aplicación no cambia la arquitectura. Sólo cambia el cliente que abre SSH.

## macOS

### Recomendación gratuita

- `Terminal.app`, incluido en macOS.
- `ssh` ya está disponible en la mayoría de instalaciones.
- iTerm2 es una alternativa gratuita para quien quiera pestañas y perfiles.

```bash
ssh -t <usuario>@<TAILSCALE_IP> 'tmux attach -t hermes-tui'
```

En macOS antiguo, comprueba la versión compatible de la aplicación antes de instalar software adicional.

Fuentes:

- https://support.apple.com/guide/terminal/welcome/mac
- https://iterm2.com/

## Windows

### Recomendación gratuita

- Windows Terminal + OpenSSH Client.
- PowerShell puede ejecutar `ssh` directamente.
- Windows 10/11 modernos suelen incluir OpenSSH Client como característica opcional.
- WSL es una alternativa si se necesita un entorno Linux local.

```powershell
ssh -t <usuario>@<TAILSCALE_IP> "tmux attach -t hermes-tui"
```

### Alternativa

PuTTY es un cliente SSH gratuito con emulación de terminal. Es útil si se prefiere una interfaz gráfica de perfiles, pero hay que importar/configurar las llaves correctamente.

Fuentes:

- https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_install_firstuse
- https://learn.microsoft.com/en-us/windows/terminal/
- https://puttyssh.org/

## Linux

### Recomendación gratuita

Usa el terminal del entorno de escritorio y OpenSSH Client. Es la ruta con menos capas y la más compatible con TUI.

```bash
ssh -t <usuario>@<TAILSCALE_IP> 'tmux attach -t hermes-tui'
```

Instalación habitual:

```bash
# Debian/Ubuntu
sudo apt install openssh-client tmux

# Fedora
sudo dnf install openssh-clients tmux
```

Fuentes:

- https://ubuntu.com/server/docs/openssh-server
- https://man.openbsd.org/ssh
- https://github.com/tmux/tmux/wiki

## iPhone/iPad

### Recomendación práctica

Multiplex está diseñado para SSH remoto y sesiones `tmux` en iPhone/iPad. Su ficha describe terminal completa, paneles, resize del PTY, teclado físico y soporte de Hermes Agent.

- https://multiplexterm.dev/
- https://apps.apple.com/us/app/multiplex-ssh-tmux-terminal/id6790074057

El nivel gratuito publicado contempla dos hosts y terminal completa; los límites y requisitos pueden cambiar, por lo que se debe verificar la ficha local antes de instalar.

Alternativas:

- Termius Starter: cliente maduro; SSH básico gratuito, funciones avanzadas de sincronización en Pro.
- WebSSH: opción generalista con nivel gratuito limitado.
- Secure ShellFish: opción con funciones tmux, pero comprobar anuncios/límites actuales.

No uses iSH o a-Shell como primera opción para este flujo: son shells locales y no sustituyen un cliente SSH nativo estable.

## Android

### Recomendación gratuita y flexible

Termux permite instalar OpenSSH dentro de Android:

```bash
pkg update
pkg install openssh tmux
ssh -t <usuario>@<TAILSCALE_IP> 'tmux attach -t hermes-tui'
```

Instala Termux desde una fuente oficial del proyecto y evita mezclar instalaciones de distintos orígenes. Termux es flexible, pero su ciclo de vida en segundo plano depende de Android y del fabricante.

### Alternativa simple

ConnectBot es un cliente SSH open source y gratuito. Es adecuado para una sesión SSH interactiva, aunque no ofrece la misma integración tmux que Multiplex.

Fuentes:

- https://termux.dev/
- https://github.com/termux/termux-app
- https://connectbot.org/
- https://f-droid.org/packages/org.connectbot/

## Mosh: opcional

Mosh puede tolerar mejor cambios de red y suspensión del dispositivo, pero requiere `mosh-server` en el VPS y conectividad UDP. No es necesario para empezar: `tmux` ya conserva la sesión.

- https://mosh.org/
- https://tailscale.com/docs

## Regla de costo

“Gratis” debe significar que permite el flujo completo:

```text
conectar por Tailscale → SSH → solicitar PTY → adjuntar tmux → operar Hermes
```

Comprueba siempre si el plan gratuito limita hosts, llaves, sincronización, sesiones, Mosh o funciones de terminal.
