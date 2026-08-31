# Seguridad

## Principios

1. Tailscale limita la red; SSH autentica la sesión.
2. `tmux` aporta persistencia, no autorización.
3. Hermes conserva sus credenciales en el VPS; no las copies al cliente.
4. Una llave privada debe tratarse como una contraseña.
5. Root puede ser operativo, pero no es la opción de mínimo privilegio.

## Llaves SSH

Preferir:

- Ed25519;
- passphrase;
- una llave por dispositivo o por función;
- revocación individual;
- comentarios identificables en `authorized_keys`;
- copias de respaldo cifradas.

No publicar:

- llaves privadas;
- payloads QR de vinculación;
- códigos de bind;
- tokens;
- archivos `.env`;
- salidas completas de herramientas que contengan credenciales.

Si un payload de vinculación se filtra:

1. revoca inmediatamente la llave que agregó;
2. comprueba que el acceso original siga funcionando;
3. genera un payload nuevo;
4. no reutilices el anterior.

## Host key

La primera aceptación de un host debe verificarse por un canal confiable. Un cambio inesperado de huella puede indicar reinstalación legítima, cambio de servidor o ataque.

No uses:

```bash
-o StrictHostKeyChecking=no
```

como configuración permanente.

## Tailscale

- usa una cuenta o tailnet controlado;
- activa MFA en el proveedor de identidad;
- autoriza sólo dispositivos propios;
- revisa periódicamente la lista de nodos;
- no habilites exit nodes o subnet routers sin necesidad;
- usa ACLs si el tailnet tiene más usuarios.

## Root

Para una prueba personal puede usarse root, pero la guía recomienda un usuario administrativo separado para equipos compartidos o producción:

```text
usuario operativo → sudo cuando sea necesario
root → recuperación controlada
```

Si el diseño exige root, compensa el riesgo con llave dedicada, Tailscale, MFA en la cuenta de red, revocación y auditoría.

## Servicios

No mezcles:

- Hermes gateway;
- Hermes TUI;
- sesiones de trabajo;
- watchdogs;
- procesos de despliegue.

Antes de crear automatización de arranque, documenta qué instancia debe existir y cómo se evita la duplicación.

## Verificación antes de compartir la guía

Busca secretos o datos de instalación:

```bash
git grep -n -I -E 'BEGIN (OPENSSH|RSA|EC) PRIVATE KEY|gho_|github_pat_|sk-[A-Za-z0-9]|tailscale auth|password=' -- .
```

Revisa también manualmente IPs públicas, nombres de dispositivos y rutas privadas.
