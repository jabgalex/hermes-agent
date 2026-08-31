# Preparación del servidor

Esta guía es genérica. Sustituye todos los valores entre `< >`.

## Requisitos

- VPS Linux administrable.
- SSH funcionando.
- cuenta Linux con permisos suficientes;
- Tailscale disponible para la distribución;
- `tmux` instalado;
- Hermes instalado y probado localmente en el VPS;
- un perfil Hermes válido.

## 1. Instalar Tailscale

Usa la documentación oficial para la distribución del VPS:

https://tailscale.com/docs/install

En Ubuntu, el instalador oficial publica el repositorio y el paquete. Después de instalarlo:

```bash
sudo systemctl enable --now tailscaled
sudo tailscale up --hostname=<NOMBRE_DEL_VPS>
```

Completa la autorización en la URL que muestre Tailscale. No habilites exit node, subnet routes o forwarding si no forman parte del diseño.

Verifica:

```bash
tailscale status
tailscale ip -4
systemctl is-active tailscaled
```

## 2. Mantener SSH privado

La política recomendada es:

- permitir SSH en el firewall sólo desde Tailscale si la operación lo permite;
- si se conserva SSH público, limitarlo por IP, llave, VPN o política equivalente;
- desactivar login root por contraseña;
- usar llaves Ed25519;
- proteger las llaves con passphrase cuando sea posible;
- verificar la huella del host antes de aceptar la primera conexión.

No borres el acceso de recuperación hasta comprobar que Tailscale funciona desde al menos dos dispositivos.

## 3. Instalar tmux

Ejemplos:

```bash
# Debian/Ubuntu
sudo apt update
sudo apt install tmux

# Fedora/RHEL
sudo dnf install tmux

# Arch
sudo pacman -S tmux
```

Verifica:

```bash
tmux -V
```

## 4. Preparar Hermes

Comprueba la instalación desde el propio VPS:

```bash
command -v hermes
hermes --version
```

Identifica el perfil correcto y arráncalo manualmente dentro de `tmux`:

```bash
tmux new -A -s hermes-tui
HERMES_HOME=<HERMES_HOME> hermes --tui
```

No arranques el gateway desde esta sesión si ya existe un servicio de gateway. El gateway y el TUI son procesos distintos.

## 5. Host key

Obtén la huella del host por un canal de administración confiable:

```bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub -E sha256
```

Compara esa huella con la que muestra el cliente antes de aceptar el host. No uses `StrictHostKeyChecking=no` como solución permanente.

## 6. Opcional: Multiplex

Multiplex es una opción específica para iPhone/iPad centrada en SSH y tmux:

- https://multiplexterm.dev/
- https://apps.apple.com/us/app/multiplex-ssh-tmux-terminal/id6790074057

El cliente puede utilizar una llave OpenSSH existente o el procedimiento `mpx bind` documentado por el proyecto. Un payload de bind puede contener una llave privada temporal: trátalo como una contraseña, no lo publiques en chats, tickets ni logs.

Para otros ecosistemas usa un cliente SSH normal y el mismo servidor `tmux`.
