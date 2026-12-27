<p align="center">
  <img src="custom_components/zoraxy/brand/icon@2x.png" alt="Zoraxy integration icon" width="128">
</p>

<h1 align="center">Zoraxy for Home Assistant</h1>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS Custom"></a>
  <a href="https://github.com/swater2k/ha-zoraxy/releases"><img src="https://img.shields.io/github/v/release/swater2k/ha-zoraxy" alt="Release"></a>
</p>

A custom integration for the [Zoraxy](https://github.com/tobychui/zoraxy) reverse proxy. It shows proxy hosts with upstream status, latency and availability. It also shows traffic statistics, certificates and access rules. As an option, it can control hosts, the proxy, access rules, stream proxies, redirects and certificate renewal.

> [!NOTE]
> Community project, not affiliated with the Zoraxy project.

## How it connects

Zoraxy has no API with tokens. The integration uses the same internal API as the web interface. It signs in with username and password and keeps the session cookie. If the session ends or Zoraxy starts again, the integration signs in again automatically.

The CSRF cookie of Zoraxy is valid for 12 hours. If a sign-in fails because of the session or the CSRF token, the integration deletes its cookies and tries one more time. If this also fails, the entities are unavailable until the next poll. Home Assistant asks for new credentials only if Zoraxy rejects the username or the password.

This has two consequences:

- The integration uses a **Zoraxy admin account**. Zoraxy has no restricted roles.
- The internal API is not a stable public interface. A Zoraxy update can change it. The integration then reports an error and does not show incorrect values.

## Features

- **Proxy hosts**: one device for each host with online status, latency, availability, upstream address and enabled state. The data comes from the uptime monitor of Zoraxy.
- **Traffic**: requests, errors and unique visitors today, received and sent data, active connections
- **Certificates**: expiry date per certificate, expired certificates
- **Access rules**: blacklist and whitelist state with the listed IP addresses and countries
- **System**: version, start time, CPU, memory and disk usage
- **Optional control**. You turn on each function separately:
  - switches for proxy hosts, the full proxy, blacklist, whitelist, stream proxies and redirects
  - a button to renew certificates
  - actions to block and unblock IP addresses
- Fully local polling. The integration reads the large uptime history less frequently.

## Requirements

- Home Assistant **2026.2** or newer
- Zoraxy with the web interface enabled (tested with **3.3.5**)
- Network access from Home Assistant to the Zoraxy web interface (default port `8000`)

## Installation

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/swater2k/ha-zoraxy`, type **Integration**
2. Download **Zoraxy** and restart Home Assistant
3. **Settings → Devices & services → Add integration → Zoraxy**

Manual alternative: copy `custom_components/zoraxy` into your `custom_components` folder and restart.

## Setup

| Field | Default | Description |
|---|---|---|
| Zoraxy URL | – | Address of the web interface, for example `http://192.168.1.10:8000`. Without a scheme, the integration uses `http` and port `8000`. |
| Username / password | – | Zoraxy admin account |
| Verify SSL certificate | on | Only relevant for `https` |

Use the **internal address** of the web interface. A domain that is itself proxied through Zoraxy or protected by forward auth will not work.

The unique ID is the Zoraxy host ID. If the IP address changes, use **Reconfigure**. The entities stay the same.

### Options

| Option | Default | Description |
|---|---|---|
| Polling interval | `60 s` | Hosts, statistics, certificates and access rules (15–900 s) |
| Uptime interval | `300 s` | Uptime monitor (60–3600 s). Zoraxy checks upstreams every 5 minutes and returns a whole day of history per request. |
| Control: proxy hosts | off | One switch per proxy host |
| Control: whole proxy | off | A switch that stops or starts the whole reverse proxy |
| Control: access rules | off | Blacklist and whitelist switches, actions block and unblock IP |
| Control: stream proxies | off | One switch per TCP/UDP stream proxy |
| Control: redirects | off | One switch per redirect rule |
| Control: certificates | off | Button to start the ACME renewal |

## Entities

By default, entities with ✗ are off.

### Zoraxy

| Entity | Type | Default |
|---|---|---|
| Proxy running | binary sensor (running) | ✓ |
| Requests today, errors today, unique visitors today | sensor | ✓ |
| Successful requests today | sensor | ✗ |
| Received today, sent today | sensor (data size) | ✓ |
| Active connections, proxy hosts, expired certificates | sensor | ✓ |
| Certificate *domain*: expiry, remaining days as attribute | sensor (timestamp) | ✓ |
| Blacklist / whitelist *rule*: IPs and countries as attributes | binary sensor (diagnostic), switch with control option | ✓ |
| Stream *name*, redirect *url* | binary sensor, switch with control option | ✓ |
| Version, started, CPU, memory, disk usage | sensor (diagnostic) | ✓ |
| Reverse proxy | switch | only with control option |
| Renew certificates | button | only with control option |

### Per proxy host

| Entity | Type | Default |
|---|---|---|
| Upstream online: unavailable for disabled hosts or when the monitor is off | binary sensor (connectivity) | ✓ |
| Enabled | binary sensor, switch with control option | ✓ |
| Latency, availability over the returned history | sensor | ✓ |
| Upstream | sensor (diagnostic) | ✓ |
| Status code, last check | sensor (diagnostic) | ✗ |

## Actions

Both need the option **Control: access rules**.

| Action | Description |
|---|---|
| `zoraxy.block_ip` | Add an IP address or CIDR range to the blacklist of an access rule (default `default`), with an optional comment |
| `zoraxy.unblock_ip` | Remove it again |

A block has an effect only if the blacklist of the rule is on.

```yaml
action: zoraxy.block_ip
data:
  ip: 203.0.113.7
  comment: Blocked by Home Assistant
```

## Removal

1. **Settings → Devices & services → Zoraxy → ⋮ → Delete**
2. Remove the repository in HACS and restart Home Assistant

## Troubleshooting

- **"Zoraxy not reachable"**: check the address and the port. The address must be the web interface, not a domain behind the proxy.
- **"Username or password rejected"**: check the credentials by signing in to the web interface.
- **Upstream online is unavailable**: the host is disabled, or its uptime monitor is off in Zoraxy. It is also possible that Zoraxy did not do the first check.
- **Diagnostics**: Settings → Devices & services → Zoraxy → ⋮ → Download diagnostics. The file does not contain the URL, the credentials or the IP lists.

```yaml
logger:
  logs:
    custom_components.zoraxy: debug
```

## License

[MIT](LICENSE)
