# Arquitectura

## Objetivo

Ejecutar Hermes en el VPS y permitir que el operador entre desde distintos dispositivos sin mover el proceso entre máquinas.

## Capas

### 1. Tailscale

Tailscale crea una red privada entre dispositivos. El cliente SSH se conecta a la IP privada del VPS, normalmente una dirección `100.x.y.z` o un nombre MagicDNS.

Ventajas:

- no se necesita publicar un puerto SSH para cada dispositivo;
- el acceso se limita a dispositivos autorizados en el tailnet;
- funciona sobre Wi-Fi, datos móviles y redes diferentes;
- SSH sigue proporcionando autenticación y cifrado de sesión.

Tailscale no reemplaza SSH ni autentica al usuario Linux. Es la red de transporte privada.

### 2. SSH

SSH proporciona:

- autenticación por llave o contraseña;
- terminal interactiva;
- verificación de la identidad del host;
- transporte para clientes gráficos y de línea de comandos.

Para TUI, el cliente debe solicitar un pseudo-terminal. En clientes de consola, `ssh -t` puede forzar esa asignación cuando sea necesaria.

### 3. tmux

`tmux` mantiene una sesión en el VPS después de que el cliente SSH se desconecta. Una sesión puede tener ventanas y paneles y permite reconectarse desde otro dispositivo.

```bash
tmux new -A -s hermes-tui
```

`-A` adjunta si ya existe la sesión o la crea si no existe.

### 4. Hermes

Hermes debe ejecutarse dentro de la sesión `tmux` con el entorno del perfil correcto:

```bash
HERMES_HOME=<HERMES_HOME> hermes --tui
```

`<HERMES_HOME>` es un placeholder. Cada instalación debe sustituirlo por la ruta real del perfil. Nunca se deben copiar tokens ni archivos de credenciales a un cliente móvil.

## Sesión compartida

Dos clientes pueden adjuntarse al mismo `tmux`. Ambos verán el mismo pane y las mismas salidas. Esto es comportamiento esperado, no una duplicación de Hermes.

Si se requiere aislamiento, se deben usar sesiones distintas:

```bash
tmux new -A -s hermes-admin
tmux new -A -s hermes-work
```

## Persistencia y límites

`tmux` protege contra la pérdida de conexión, cierre de la aplicación y cambio de red. No protege contra:

- reinicio del VPS;
- apagado del VPS;
- fallo del proceso Hermes;
- eliminación manual de la sesión;
- presión de memoria que mate el proceso.

Para recuperación tras reinicio se necesita una estrategia adicional, como una unidad de systemd revisada específicamente para esa instalación. No se debe crear un watchdog que pueda iniciar instancias duplicadas sin inspeccionar antes el dueño del proceso, el servicio del gateway y la sesión `tmux`.
