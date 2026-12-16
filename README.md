# FTP-Project

Distributed hosting control plane with CLI command sed inspired by Plesk Panel.

FTP-Project is an educational backend project for managing hosting services across a distributed set of worker nodes.

The project follows a **control-plane / worker-agent architecture**:

```text
                         ┌──────────────────┐
                         │       CLI        │
                         └────────┬─────────┘
                                  │ REST
                                  ▼
                         ┌──────────────────┐
                         │      Master      │
                         │                  │
                         │ Domain Model     │
                         │ Desired State    │
                         │ Scheduler        │
                         │ Placement        │
                         │ Reconciliation   │
                         └────────┬─────────┘
                                  │
                           REST / versioned
                                  │
                ┌─────────────────┼─────────────────┐
                │                 │                 │
                ▼                 ▼                 ▼
         ┌────────────┐    ┌────────────┐    ┌────────────┐
         │ Web Agent  │    │ DNS Agent  │    │ DB Agent   │
         └─────┬──────┘    └────────────┘    └────────────┘
               │
          ┌────▼─────┐
          │ Provider │
          └────┬─────┘
               │
          ┌────┴─────┐
          ▼          ▼
        Nginx      Apache
```

## Project goals

The project is primarily intended as a practical exploration of:

* distributed system architecture;
* declarative desired state;
* reconciliation loops;
* service placement and scheduling;
* idempotent operations;
* resource management;
* REST-based service communication;
* authentication and authorization;
* provider abstraction;
* automated testing;
* infrastructure-oriented backend development.

The system is intentionally implemented using relatively simple building blocks rather than introducing a large distributed infrastructure stack.

## Current architecture

The system consists of:

### Master

The Master is the control-plane entry point.

It is responsible for:

* authentication and authorization;
* hosting the public REST API;
* managing the domain model;
* storing desired state;
* scheduling services;
* assigning services to worker nodes;
* initiating reconciliation;
* receiving actual state from agents.

### Worker Nodes

Worker nodes provide the execution environment for hosting services.

A worker can run one or more agents.

### Agents

Agents manage a particular type of hosting service on a worker node.

Current/planned agents include:

* Web Agent;
* DNS Agent;
* Mail Agent;
* Database Agent.

Agents do not call other agents directly.

When one service depends on another service, the dependency is represented in the control-plane model and coordinated by the Master.

### Providers

Providers encapsulate implementation-specific behaviour.

For example:

```text
Web Agent
    │
    ▼
WebProvider
    ├── NginxProvider
    └── ApacheProvider
```

The domain model and desired state remain provider-neutral.

This allows the execution implementation to change without coupling the Master to a particular software product.

## Desired state and reconciliation

Services are managed using a desired-state model.

Conceptually:

```text
Desired State
      │
      ▼
   Master
      │
      ▼
Service Assignment
      │
      ▼
    Agent
      │
      ▼
   Provider
      │
      ▼
 Actual State
      │
      └──────────────► Master
```

Agents reconcile the actual state of the worker with the desired state received from the Master.

Operations are designed to be idempotent and version-aware so that stale or duplicated requests do not incorrectly overwrite newer state.

## Example

The CLI is intended to provide commands such as:

```bash
ftp-project login

ftp-project user create

ftp-project domain create example.com

ftp-project website create example.com
```

A website creation request eventually becomes a desired state on a worker node:

```text
Master
  │
  ├── Website
  ├── ServiceAssignment
  └── DesiredState
          │
          ▼
      Web Agent
          │
          ▼
      NginxProvider
          │
          ▼
    running website
```

The agent then reports the observed state back to the Master.

## Technology

Current technology choices include:

* Python;
* FastAPI;
* PostgreSQL;
* REST APIs;
* Podman / containers;
* ZITADEL for identity and authentication;
* pytest;
* Structurizr DSL for C4 architecture.

The project is designed to run on Linux.

## Repository structure

```text
.
├── master/                 # Control-plane service
├── agents/                 # Worker agents
├── cli/                    # Command-line interface
├── auth/                   # Authentication/authorization integration
├── tests/                  # Automated tests
│
├── docs/
│   ├── domain-model.md
│   ├── implementation-boundaries.md
│   ├── master-api.md
│   └── master-persistence.md
│
├── structurizr/
│   └── ...                 # C4 architecture model
│
├── STATE.md                # Current development state
├── AGENTS.md               # Instructions for coding agents
└── README.md
```

The repository deliberately separates architectural documentation from implementation documentation.

## Architecture documentation

The following documents are the authoritative sources for different aspects of the system:

| Area                         | Source                              |
| ---------------------------- | ----------------------------------- |
| C4 architecture              | `structurizr/`                      |
| Business domain              | `docs/domain-model.md`              |
| Implementation boundaries    | `docs/implementation-boundaries.md` |
| Master persistence           | `docs/master-persistence.md`        |
| Master API                   | `docs/master-api.md`                |
| Current implementation state | `STATE.md`                          |

`README.md` provides an overview and is not intended to be a second source of truth for the architecture.

## Development

Start the development environment using the project's container configuration.

Then run the relevant services and tests according to the development documentation.

Typical development workflow:

```text
modify code
    │
    ▼
run unit tests
    │
    ▼
run integration tests
    │
    ▼
validate architecture
    │
    ▼
update STATE.md
```

The project uses automated tests to protect both application behaviour and distributed-system semantics.

## Development principles

The project follows several architectural principles:

1. **Master owns desired state.**
2. **Worker agents own local execution.**
3. **Placement is represented by ServiceAssignment.**
4. **Agents do not call other agents directly.**
5. **Desired state is provider-neutral.**
6. **Provider-specific implementation stays inside providers.**
7. **Operations should be idempotent.**
8. **State versions protect against stale updates.**
9. **External infrastructure is responsible for Master/worker availability and failover.**
10. **Architecture is documented separately from implementation details.**

## Project status

The project is under active development.

The current development state and next implementation step are maintained in:

```text
STATE.md
```

For architectural context, start with:

```text
structurizr/
docs/domain-model.md
docs/implementation-boundaries.md
```

## Local Podman demonstration

This procedure runs the Master, Authentication Service, PostgreSQL, Web Agent,
Web service, and ZITADEL on one machine. It uses `docker-compose.prod.yml` in a
local HTTP configuration; it is not a production deployment.

### Prepare and start

From the repository root, create `.env` only if it does not already exist:

```sh
test -e .env || cp .env.example .env
```

If `.env` already exists, keep it and check that its values match the local
settings in `.env.example`. The example contains local-only database and
service credentials; do not reuse them outside this demonstration.

Start the stack and inspect its health:

```sh
podman compose --env-file .env -f docker-compose.prod.yml up -d --build
podman compose --env-file .env -f docker-compose.prod.yml ps
```

For this local mode, Master creates missing database tables at startup; this
bootstrap is not a schema migration system.

The official PostgreSQL and ZITADEL API/login images must be pulled from their
registries on first use unless they are already cached. Building the project
images also needs their base images unless those are cached. Stop the stack
without deleting its database or ZITADEL state with:

```sh
podman compose --env-file .env -f docker-compose.prod.yml down
```

The local endpoints are:

| Service | URL |
| --- | --- |
| Master API | `http://localhost:8000` |
| Authentication Service | `http://localhost:8001` |
| Web Agent | `http://localhost:8002` |
| ZITADEL issuer | `http://identity.localhost:8080` |
| ZITADEL Console | `http://identity.localhost:8080/ui/console/` |
| ZITADEL Login V2 | `http://identity.localhost:8080/ui/v2/login/` |
| Existing-volume Login V2 compatibility URL | `http://localhost:3000/ui/v2/login/` |
| OAuth callback | `http://localhost:8001/v1/login/callback` |
| Web service | `http://localhost:${WEB_SERVICE_HTTP_PORT}` (default `8081`) |

Master, Auth, Web Agent, and Web service are published only on loopback.
PostgreSQL is reachable through the Compose network, not a host port.
The Web service port is for hosted sites after a website configuration has
been provisioned; the adapter's container health check works before then.

### Configure ZITADEL

Open the ZITADEL Console at `http://identity.localhost:8080/ui/console/`. For
Login V2, use `http://identity.localhost:8080/ui/v2/login/`; `/ui/login` is
ZITADEL's legacy Login V1 path. The local Traefik proxy routes `/ui/v2/login`
to the Login UI container and other ZITADEL paths to the API. On a fresh local
instance, sign in as `zitadel-admin@identity.localhost` with the default
initial password `Password1!`(zitadel-admin@zitadel.localhost and Password1!).
Change it in the Console before using this
instance beyond the demo. These defaults apply only to a newly initialized
ZITADEL data volume. If reusing the volume from the earlier local Compose setup,
its stored Login V2 base URI may still point to port `3000`; that direct URL is
kept available until you update the Login V2 base URI in the Console to
`http://identity.localhost:8080/ui/v2/login/`. ZITADEL applies the Compose
instance settings only when initializing a new data volume.

In the Console:

1. Create a project and add a role whose **key** is exactly `user:write`.
2. Create a Web application in that project with the authorization-code grant
   and client-secret authentication. Set its redirect URI to exactly
   `http://localhost:8001/v1/login/callback`.
3. Create a ZITADEL user for the demonstration. In the project's **Role
   Assignments**, assign that user the role with the exact key `user:write`.
4. Copy the application's client ID and client secret into `ZITADEL_CLIENT_ID`
   and `ZITADEL_CLIENT_SECRET` in `.env`.

Recreate Auth so it reads the new credentials:

```sh
podman compose --env-file .env -f docker-compose.prod.yml up -d --force-recreate auth
```

### Log in and demonstrate Master access

Install the CLI environment, then start login without opening a browser
automatically:

```sh
uv sync --frozen
uv run ftp-project login --no-browser
```

Open the printed ZITADEL authorization URL in a browser. Sign in as the
demonstration user, then paste the full callback URL from the browser into the
CLI prompt. The CLI stores the access token locally.

Create a Master user through the authenticated CLI-to-Master API path:

```sh
uv run ftp-project user create
```

The ZITADEL `user:write` project role grants the matching Master permission;
without that role the operation is denied. Master data is stored in the named
PostgreSQL volume and survives `down` followed by `up`. Do not add `-v` to the
`down` command unless you intend to delete the local volumes.

## License

FTP-Project is licensed under the **Business Source License 1.1 (BSL 1.1)**.

The source code is publicly available and may be used, copied, modified, and redistributed for **non-production purposes**, including development, testing, evaluation, and educational use.

**Production use requires a separate commercial license** from the copyright holder.

The current license parameters are:

| Parameter            | Value                                    |
| -------------------- | ---------------------------------------- |
| Licensor             | Maksim Savrilov                          |
| Licensed Work        | FTP-Project                              |
| Additional Use Grant | None                                     |
| Change Date          | 2030-09-22                               |
| Change License       | GNU General Public License v2.0 or later |

On the Change Date, the applicable version of FTP-Project will automatically become available under the specified Change License, subject to the terms of BSL 1.1.

Each version of FTP-Project may have its own Change Date and license parameters.

For commercial licensing, please contact the copyright holder.

The Business Source License is **not an Open Source license** according to the Open Source Definition. FTP-Project is source-available under BSL 1.1 and is intended to become available under an Open Source license according to the terms of the BSL.

