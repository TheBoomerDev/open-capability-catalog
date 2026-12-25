---
name: diagnosticar-red
description: "Localiza por capas fallos de DNS, TLS, IPv6, MTU, rutas o cortafuegos con pruebas que distinguen causas. Úsala si algo no conecta, va a ratos, falla solo en un sitio o da error de certificado (networking, DNS, TLS, IPv6, MTU, BGP, firewall, troubleshooting)."
---

# Diagnosticar problemas de red

Pregunta: ¿desde dónde falla y desde dónde no? ¿Qué cambió? ¿Siempre o a ratos? Compara siempre un caso que funciona con otro que no.

## Por capas

1. **Nombre.** `dig` contra el servidor autoritativo, el habitual y otro público. Mira registro, tiempo de vida y vista interna o externa.
2. **Ruta.** `ip route get`, `mtr`. ¿Hay camino de vuelta?
3. **Puerto.** `nc -vz`. *Rechazado* es que alguien contesta; *tiempo agotado* suele ser filtro o ruta.
4. **TLS.** `openssl s_client -servername … -connect …`: nombre, cadena, caducidad, versión.
5. **Aplicación.** `curl -v`, con `-4` y con `-6`.

Captura con `tcpdump` en los dos extremos cuando las pruebas se contradigan.

## Síntoma y sospecha

| Síntoma | Mira |
|---|---|
| Funciona por IP y no por nombre | DNS, caché, `hosts` |
| A unos sí y a otros no | Propagación, vistas DNS, balanceador, IPv6 |
| Conecta y se queda parado con datos grandes | **MTU**: túnel o ICMP bloqueado |
| Lento los primeros segundos | IPv6 roto que acaba pasando a IPv4 |
| Error de certificado solo en algunos clientes | Falta el intermedio, hora mal o almacén antiguo |
| Va y viene | Un nodo del balanceador, IP duplicada o tabla llena |
| Rara vez, y tras inactividad | Tiempo de espera de NAT o cortafuegos |

## Detalles que confunden

- «No existe el nombre», «existe sin ese registro» y «no pude resolver» son respuestas distintas, y **las negativas también se guardan en caché**.
- DNSSEC asegura origen e integridad; no oculta la consulta.
- IPv6 no fragmenta por el camino: bloquear todo ICMPv6 rompe conexiones.
- Completar TLS identifica al servidor; no da permisos.
- Una ruta válida en RPKI autoriza el origen, no todo el camino.

## Arregla

Cambia **una** cosa, con vuelta atrás. Baja el tiempo de vida del DNS antes de una migración, no durante. No desactives la verificación de certificados ni abras el cortafuegos entero como solución. Comprueba desde todos los orígenes y deja una vigilancia que lo habría detectado.
