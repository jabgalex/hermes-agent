# Solución de problemas

## `No Signal` en el cliente

Comprueba en este orden:

1. Tailscale está conectado en el dispositivo.
2. El host usa la IP o nombre Tailscale, no la IP pública por defecto.
3. El puerto SSH es correcto.
4. La credencial es válida.
5. La huella del host coincide.
6. El VPS tiene SSH activo.
7. El firewall permite la ruta de Tailscale.

Desde otra máquina autorizada:

```bash
tailscale ping <VPS_TAILSCALE_NAME>
ssh -vvv <usuario>@<TAILSCALE_IP>
```

No desactives la verificación de host como solución permanente.

## `Permission denied (publickey)`

Causas frecuentes:

- llave incorrecta;
- usuario incorrecto;
- llave pública no instalada en `authorized_keys`;
- contraseña usada cuando el servidor sólo permite llaves;
- ruta local de la llave equivocada;
- llave privada importada sin permisos o formato compatible.

Nunca envíes una llave privada a un chat. Si una llave se expone, revócala del servidor y genera otra.

## Huella SSH desconocida

Obtén la huella desde una consola administrativa confiable:

```bash
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub -E sha256
```

Acepta la conexión sólo si la huella del cliente coincide con la verificada por otro canal.

## La sesión `tmux` no existe

Comprueba las sesiones:

```bash
tmux list-sessions
```

Si no existe y Hermes debe iniciarse manualmente:

```bash
tmux new -A -s hermes-tui
HERMES_HOME=<HERMES_HOME> hermes --tui
```

No ejecutes el comando de arranque si ya hay una instancia activa.

## Hermes no aparece, pero tmux sí existe

Inspecciona el pane:

```bash
tmux list-panes -t hermes-tui -F 'pid=#{pane_pid} cmd=#{pane_current_command}'
tmux capture-pane -p -t hermes-tui:0.0 -S -30
```

Si el proceso murió, registra el error antes de relanzarlo. Revisa también si el gateway es un servicio separado.

## Se ve la actividad de otro dispositivo

Eso suele significar que dos clientes están adjuntos al mismo tmux. Es esperado. Usa una sesión diferente si necesitas aislamiento.

## Android se desconecta en segundo plano

Android puede suspender aplicaciones. Usa `tmux` para conservar Hermes y vuelve a adjuntar después. No dependas de que la aplicación mantenga una conexión SSH viva mientras está suspendida.

## iPhone/iPad pierden la red

Comprueba Tailscale, vuelve a abrir el cliente SSH y adjunta la sesión existente. Multiplex y otros clientes pueden mostrar una vista desconectada aunque el pane remoto siga vivo.

## El TUI se ve mal

Comprueba:

```bash
echo "$TERM"
stty size
```

Usa un cliente con emulación `xterm-256color`, resize de PTY y teclado completo. Evita cadenas de terminal que no soporten teclas de función, Control o Escape.
