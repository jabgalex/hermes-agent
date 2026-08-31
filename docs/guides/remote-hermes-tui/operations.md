# Operación diaria y continuidad

## Conectar

Desde un cliente de consola:

```bash
ssh -t <usuario>@<TAILSCALE_IP> 'tmux attach -t hermes-tui'
```

Si el cliente ya abre un shell remoto:

```bash
tmux attach -t hermes-tui
```

Desde Multiplex, abre el host y adjunta la sesión existente. No crees una sesión nueva para cada conexión.

## Desconectar sin detener Hermes

Dentro de tmux:

```text
Ctrl+B, después D
```

Esto separa el cliente actual. El servidor tmux y Hermes permanecen activos.

Cerrar una aplicación SSH normalmente también termina el cliente SSH, pero deja `tmux` ejecutándose. La combinación explícita `Ctrl+B` y `D` es la salida más limpia.

## Detener Hermes intencionalmente

Sólo detén Hermes cuando sea deliberado. No confundas:

- cerrar el cliente: desconecta la vista;
- separar tmux: desconecta el cliente y conserva el proceso;
- `Ctrl+C` dentro de Hermes: puede interrumpir Hermes;
- terminar la sesión tmux: mata los procesos contenidos.

No ejecutes `tmux kill-session -t hermes-tui` como método de salida normal.

## Compartir una sesión

Si iPhone, iPad y Mac se conectan al mismo nombre de sesión, todos pueden ver el mismo pane. Esto es útil para cambiar de dispositivo, pero implica que las entradas se comparten.

Para trabajo separado:

```bash
tmux new -A -s hermes-admin
tmux new -A -s hermes-development
```

## Cambiar de red

Con SSH + tmux:

1. el cliente pierde la conexión;
2. tmux conserva Hermes;
3. vuelve a activar Tailscale;
4. reconecta por SSH;
5. ejecuta `tmux attach -t hermes-tui`.

Mosh es opcional. Si se usa, hay que instalar `mosh-server` en el VPS y permitir su UDP correspondiente. No lo habilites sólo para resolver una caída que tmux ya cubre.

## Comprobaciones del operador

```bash
tailscale status
tmux list-sessions
tmux list-panes -t hermes-tui
```

La verificación mínima es:

- el nodo aparece conectado en Tailscale;
- la sesión existe;
- el pane contiene Hermes o el proceso esperado;
- no hay sesiones duplicadas.

## Reinicio del servidor

`tmux` no sobrevive a un reinicio del VPS. Para recuperación automática se necesita una estrategia de arranque revisada para la instalación concreta. Hay que evitar iniciar un segundo Hermes si ya existe un gateway o una instancia TUI.

No agregues un watchdog genérico sin documentar:

- dueño del proceso;
- usuario Linux;
- `HERMES_HOME`;
- servicio del gateway;
- nombre de la sesión tmux;
- política de reinicio;
- procedimiento de rollback.
