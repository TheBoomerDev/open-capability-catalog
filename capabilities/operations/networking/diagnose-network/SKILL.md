---
name: diagnose-network
description: "Locates failures of DNS, TLS, IPv6, MTU, routes or firewalls layer by layer, with tests that tell causes apart. Use it when something does not connect, comes and goes, fails only from one place or gives a certificate error (networking, VPN, BGP, troubleshooting)."
---

# Diagnose network problems

Ask: from where does it fail and from where not? What changed? Always or at times? Always compare a case that works with one that does not.

## By layers

1. **Name.** `dig` against the authoritative server, the usual one and a public one. Look at record, time to live and internal or external view.
2. **Route.** `ip route get`, `mtr`. Is there a way back?
3. **Port.** `nc -vz`. *Refused* means someone answers; *timed out* is usually a filter or a route.
4. **TLS.** `openssl s_client -servername … -connect …`: name, chain, expiry, version.
5. **Application.** `curl -v`, with `-4` and with `-6`.

Capture with `tcpdump` at both ends when the tests contradict each other.

## Symptom and suspicion

| Symptom | Look at |
|---|---|
| Works by IP and not by name | DNS, cache, `hosts` |
| For some yes and for others no | Propagation, DNS views, load balancer, IPv6 |
| Connects and stalls with large data | **MTU**: tunnel or blocked ICMP |
| Slow for the first seconds | Broken IPv6 that falls back to IPv4 |
| Certificate error only in some clients | Missing intermediate, wrong time or old store |
| Comes and goes | One balancer node, duplicate IP or full table |
| Rarely, and after inactivity | NAT or firewall timeout |

## Confusing details

- “The name does not exist”, “it exists without that record” and “I could not resolve it” are different answers, and **negative ones are cached too**.
- DNSSEC ensures origin and integrity; it does not hide the query.
- IPv6 does not fragment along the way: blocking all ICMPv6 breaks connections.
- Completing TLS identifies the server; it grants no permissions.
- A valid route in RPKI authorises the origin, not the whole path.

## Fix

Change **one** thing, with a way back. Lower the DNS time to live before a migration, not during. Do not disable certificate verification or open the whole firewall as a solution. Check from every origin and leave a monitor that would have detected it.
