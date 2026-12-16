# Project State

## Current State

- Phase: Implementation
- Repository: `FTP-Project`
- Repo URL `https://github.com/maksimsavrilov/FTP-Project.git`
- Last verified commit: `68b92060da3b97be7a894ea8f9dfc87a0e19d102`
- Current focus: Master, Auth Service, Agents and reconciliation boundaries
- Status: Local Podman prototype is running from `docker-compose.prod.yml`; service endpoints, Web Agent registration, and ZITADEL Login V2 routing through the local proxy are verified. `/ui/login` is the legacy V1 path; V2 is `/ui/v2/login`. The interactive CLI login and authorized user-creation operation remain unverified until a demo client and role-assigned user are configured.

---

## Architecture Invariants

These decisions are established and must not be changed without explicit
architecture review.

- Master is the control plane, single orchestration entry point and the source of desired state.
- Worker Nodes are the execution plane.
- Master communicates with Worker Agents via REST/HTTP.
- Communication between services uses REST APIs.
- Worker Agents never communicate directly with each other.
- Worker services have dedicated Agents:
  - Web Agent
  - DNS Agent
  - Mail Agent
  - DB Agent
- Master owns scheduling and service placement.
- Agents reconcile desired state with local actual state.
- Desired State and Actual State are separate representations.
- Service placement is represented by `ServiceAssignment`.
- A Service does not directly own a Worker Node.
- Master monitors Worker Nodes but does not perform automatic failover.
- Infrastructure is responsible for HA/failover.
- Planned cluster size: up to 1000 Worker Nodes.
- CLI is the primary interface.
- CLI commands must use the REST API rather than directly accessing service internals.
- UI is a wrapper over the CLI.
- Master and Agents use Python/FastAPI.
- PostgreSQL is the Master state database.
- Changes must preserve the existing architecture documented in Structurizr.

---

## Completed

### Architecture

- Control plane / execution plane model defined.
- Master container architecture defined.
- Worker Agent architecture defined.
- Separate Web, DNS, Mail and DB Agents defined.
- Worker Node deployment model defined.
- Node lifecycle defined.
- Service lifecycle defined.
- Desired State / Actual State model defined.
- ServiceAssignment model defined.
- Scheduler responsibilities defined.
- Reconciliation responsibilities defined.
- Worker Node registration flow defined.
- Worker Node monitoring flow defined.
- User creation flow defined.
- Hosting Plan creation flow defined.
- Subscription creation flow defined.
- Web Service Creation flow validated.
- Master SQLAlchemy models and repositories for WorkerNode, ServiceAssignment, DesiredState and ActualState implemented and validated.
- Persistence repository transaction boundary reviewed against the next Master slice; repositories now flush within caller-owned transactions and lock mutable rows for PostgreSQL concurrency.
- Master placement application-service transaction contract implemented; placement, assignment replacement and desired-state version updates now commit atomically.

### C4 / Structurizr

- System Context view defined.
- Container view defined.
- Production Deployment view defined.
- Master Component view defined.
- Web Agent Component view defined.
- DNS Agent Component view defined.
- Mail Agent Component view defined.
- DB Agent Component view defined.
- Worker Node infrastructure nodes defined.
- Node registration dynamic views defined.
- User Creation dynamic view defined.
- Hosting Plan Creation dynamic view defined.
- Subscription Creation dynamic view defined.
- Service Creation system-level dynamic view defined.
- Service Creation Master component-level dynamic view defined.
- Node Monitoring dynamic view defined.
- Service Creation internal view is included from `views.dsl`.
- Final consistency review of C4, dynamic views and domain model completed.
- Structurizr DSL relationships and dynamic-view scopes validated.
- Implementation boundaries for Master, Auth Service, Worker Agents, persistence and ServiceAssignment reconciliation defined in `docs/implementation-boundaries.md`.
- Master persistence schema and repository boundaries for WorkerNode, ServiceAssignment, DesiredState and ActualState defined in `docs/master-persistence.md`.
- Shared API schemas and the Master-to-Authentication Service client contract defined in `docs/api-contracts.md`.
- Master REST API resource schemas and handler boundaries defined in `docs/master-api.md`.

### Domain Model

- Business domain model separated from C4 model.
- User → Subscription → ServicePlan model defined.
- Domain → Website / DNS / Mail model defined.
- Service hierarchy defined.
- WebService, DnsService, MailService and DatabaseService defined.
- ServiceAssignment defined as explicit placement entity.
- WorkerNode defined with capacity and health information.
- DesiredState and ActualState defined as separate entities.
- Canonical domain model expanded with Administrator, Reseller, Customer,
  identity references, resource entitlement inheritance, lifecycle separation,
  Master/Agent ownership, and Plesk reference classification.
- Domain model roadmap aligned with the current implementation state and kept
  separate from the canonical Structurizr C4 model.

### Completed Steps

- Master application services for node operations, placement, and reconciliation reports implemented and verified.
- Master API schemas and handlers for node reads, heartbeats, reconciliation-state reads and actual-state reports implemented and verified.
- ServicePlan persistence model, repository, lifecycle application service, and API create/read boundary implemented and verified.
- Master Authentication Client implemented with response validation, bounded timeout/retries, request ID propagation, and API dependency error mapping.
- Master composition root implemented and verified; it wires the production SQLAlchemy session factory and Authentication Client into the existing Master API and FastAPI adapter.
- First Master business resource implemented: User persistence, transactional lifecycle service, and API create/read boundary with request validation and response serialization.
- Subscription persistence, transactional lifecycle service, and API create/read boundary implemented with owner validation, request validation, and response serialization.
- Domain persistence, transactional lifecycle service, and API create/read boundary implemented with subscription validation, request validation, and response serialization.
- Service persistence, transactional creation with node placement and desired state, and API aggregate create/read boundary implemented and verified.
- Website persistence, transactional lifecycle service, and API create/read boundary implemented with domain validation.
- WebService typed configuration persistence, atomic creation on the common Service lifecycle, and API create/read boundary implemented and verified.
- DnsService typed resource persistence, atomic creation on the common Service lifecycle, and API create/read boundary implemented and verified.
- MailService typed resource persistence, atomic creation on the common Service lifecycle, and API create/read boundary implemented and verified.
- MailDomain persistence model, repository, transactional lifecycle service, and API create/read boundary implemented and verified.
- MailAccount persistence model, repository, transactional lifecycle service, and API create/read boundary implemented and verified.
- DatabaseService persistence model, repository, transactional lifecycle service, and API create/read boundary implemented and verified.
- DatabaseUser persistence model, repository, transactional lifecycle service, and API create/read boundary implemented and verified.
- DatabaseService and DatabaseUser Master API resource boundaries documented in `docs/master-api.md`.
- DatabaseService and DatabaseUser API documentation reviewed against the Master
  handlers, application services, shared API contract, and existing tests.
- Remaining Master API resource documentation reviewed against the Master
  handlers, application services, and existing tests; request and response
  boundaries are aligned.
- Master API authorization and error mapping reviewed against the shared
  contracts and existing tests; correlation mismatches and malformed
  authorization decisions now map to dependency errors.
- Master persistence slice for Account roles, external identity references,
  and effective subscription resource entitlements implemented and verified.
- Master application and API boundaries for Account roles, identity references,
  and effective subscription entitlements implemented and verified; routes,
  authorization mapping, composition, and API documentation are aligned.
- Authentication Service now validates login-issued user access tokens through
  ZITADEL introspection before evaluating Master authorization scopes; standard
  Bearer token type, user identity and numeric expiry are handled.
- Minimal FastAPI adapter for the reviewed Master API boundaries implemented
  and verified, including request correlation, bearer credential propagation,
  JSON validation, response mapping, and documented resource routes.
- Standard `make test` command added for running the complete test suite.
- Master production ASGI entrypoint and container Dockerfile added; runtime
  configuration invokes the composition root through `DATABASE_URL` and
  `AUTH_SERVICE_URL`.
- Authentication Service `/v1/authorize` implemented as a separate FastAPI
  container backed by ZITADEL token introspection, with request correlation,
  scope authorization, and contract-aligned error responses.
- Authentication Service user login flow implemented with ZITADEL authorization
  redirect, callback code exchange, state propagation, and CLI access-token
  response contract.
- CLI user session flow implemented with login-state validation, Bearer token
  validation, and local session persistence.
- Authenticated CLI-to-Master HTTP client boundary implemented for JSON business
  resource reads and creates, including Bearer propagation, request IDs, and
  structured API/transport errors.
- First CLI business command implemented: `user create` loads the persisted user
  session and creates a Master user through `MasterClient`.
- CLI login command implemented: it starts the existing Authentication Service
  flow, completes the callback, and persists the resulting user session.
- Authenticated CLI MailAccount creation command implemented:
  `mail-account create` uses the persisted session and Master API.
- Authenticated CLI MailAccount read command implemented:
  `mail-account get` uses the persisted session and Master API.
- Authenticated CLI MailService creation command implemented:
  `mail-service create` uses the persisted session and Master API.
- Authenticated CLI MailService read command implemented:
  `mail-service get` uses the persisted session and Master API.
- Authenticated CLI DatabaseService creation command implemented:
  `database-service create` uses the persisted session and Master API.
- Authenticated CLI DatabaseService read command implemented:
  `database-service get` uses the persisted session and Master API.
- Authenticated CLI DatabaseUser creation command implemented:
  `database-user create` uses the persisted session and Master API.
- Authenticated CLI DatabaseUser read command implemented:
  `database-user get` uses the persisted session and Master API.
- Authenticated CLI WebService creation command implemented:
  `web-service create` uses the persisted session and Master API.
- Authenticated CLI WebService read command implemented:
  `web-service get` uses the persisted session and Master API.
- Authenticated CLI DnsService creation command implemented:
  `dns-service create` uses the persisted session and Master API.
- Authenticated CLI DnsService read command implemented:
  `dns-service get` uses the persisted session and Master API.
- First CLI read command implemented: `user get` loads the persisted session
  and reads a Master user through `MasterClient`.
- Authenticated CLI Account commands implemented: `account get` and
  `account create` use the persisted session and Master API.
- Authenticated CLI subscription entitlement commands implemented:
  `subscription entitlement list`, `get`, and `create` use the persisted
  session and Master API.
- Authenticated CLI IdentityReference read command implemented:
  `identity-reference get` uses the persisted session and Master API.
- Authenticated CLI IdentityReference create command implemented:
  `identity-reference create` uses the persisted session and Master API.
- Authenticated CLI ServicePlan creation command implemented:
  `service-plan create` uses the persisted session and Master API, including
  status, resource limits, and object limits.
- Authenticated CLI ServicePlan read command implemented:
  `service-plan get` uses the persisted session and Master API.
- Authenticated CLI Service read command implemented:
  `service get` uses the persisted session and Master API.
- Authenticated CLI Service creation command implemented:
  `service create` uses the persisted session and Master API.
- Authenticated CLI Service reconciliation-state read command implemented:
  `service state get` uses the persisted session and Master API.
- Authenticated CLI service actual-state report command implemented:
  `service state report` uses the persisted session and Master API.
- Hosting CLI command registration now reuses one helper for standalone and
  nested resource reads.
- Authenticated CLI Domain creation command implemented:
  `domain create` uses the persisted session and Master API.
- Authenticated CLI Website creation command implemented:
  `website create` uses the persisted session and Master API.
- Authenticated CLI Website read command implemented:
  `website get` uses the persisted session and Master API.
- Authenticated CLI MailDomain creation command implemented:
  `mail-domain create` uses the persisted session and Master API.
- Authenticated CLI MailDomain read command implemented:
  `mail-domain get` uses the persisted session and Master API.
- Authenticated CLI Subscription create command implemented:
  `subscription create` uses the persisted session and Master API.
- Authenticated CLI Subscription read command implemented:
  `subscription get` uses the persisted session and Master API.
- Authenticated CLI Worker Node read command implemented:
  `node get` uses the persisted session and Master API.
- Authenticated CLI Worker Node listing command implemented:
  `node list` uses the persisted session and Master API with status and
  capability filters.
- Authenticated CLI Worker Node heartbeat command implemented:
  `node heartbeat` uses the persisted session and Master API.
- Master service added to `docker-compose.prod.yml` with production build settings,
  port exposure, and required database and authentication service URLs.
- PostgreSQL and ZITADEL services added to `docker-compose.prod.yml`; Master now
  connects to the PostgreSQL and ZITADEL containers, with separate Master and
  ZITADEL databases initialized in PostgreSQL.
- Development and production compose configurations separated; production
  excludes the DSL and Plesk services.
- Production Authentication Service credentials are now required through
  `ZITADEL_CLIENT_ID` and `ZITADEL_CLIENT_SECRET`; `.env.example` and the
  production authorization setup instructions were added, and Compose
  rendering with non-empty credentials was verified.
- Production Compose stack started successfully with PostgreSQL, ZITADEL,
  Authentication Service and Master; live endpoints and the ZITADEL
  Management API were checked.
- Authenticated Worker Agent-to-Master HTTP client path implemented for
  WebService actual-state reporting, reusing the established Master client
  transport and error handling.
- Worker Node registration lifecycle implemented: bootstrap-authenticated,
  idempotent registration returns a stable node identity and node-specific
  credential; authenticated heartbeats update liveness, stale nodes become
  `OFFLINE`, and `DISABLED` nodes cannot be revived.
- Authenticated Web Agent desired-state HTTP endpoint implemented for `WEB`
  services, including assignment/version/configuration validation and
  idempotent process-local acceptance of repeated versions.
- Web Agent registration over REST/HTTP: submit its configured hostname,
  capabilities, capacity, and bootstrap credential.
- Web Agent authenticated heartbeat operation added
- Production Web Agent lifespan wired to reconciliation path.
- Web Agent reconciliation is service-scoped: each service now has its own
  managed Nginx configuration and make STOPPED/DELETED desired lifecycle
  states remove only that service's configuration.
- Defined the host-side runtime boundary for Web Agent Nginx operations in
  `docs/implementation-boundaries.md` and the Structurizr deployment model;
  the runtime is now shown as a service-scoped REST/HTTP interface outside the
  Web Agent container, with validation, publish/remove, reload, and status
  responsibilities separated from the Agent.
- Implement a Master-side Web Agent REST client that sends the persisted
   desired service version, assignment ID, lifecycle state, and configuration
   to a selected Web Agent endpoint; keep transport errors and request IDs
   within the existing Master HTTP boundary.
- Integrate that client with the Master WebService lifecycle so a committed
   WebService desired state is dispatched to the Agent assigned by Master, and
   an unavailable Agent is surfaced as a dependency failure without changing
   the committed assignment or desired state.
- Update Master actual-state persistence in `master/persistence/repositories/implementations.py` to accept observations only for    the current active assignment and desired-state version; stale reports must not replace the stored observation.
- Update `MasterReconciliationService` in `master/services/core.py` so an accepted Web Agent observation and the corresponding `Service.status` change commit in one transaction, mapping provider outcomes to the existing Service lifecycle states.
- Verify the report-to-lifecycle path with focused existing Master persistence and API tests, including stale-version rejection and the status returned by Service reads.


---

## Implementation Plan

### Objective

An operator can deploy and demonstrate the Master, Authentication Service, PostgreSQL, Web Agent, and Web service locally with Podman through `docker-compose.prod.yml`, without a remote host, public DNS, or public TLS.

Acceptance: the documented `podman compose -f docker-compose.prod.yml` flow starts the stack from the repository, its service health checks pass, the operator can complete the configured CLI login and one authorized CLI-to-Master operation over loopback HTTP, and Master state survives restarting application containers.

Non-goals: production deployment, public DNS/TLS ingress, remote-host CD or rollback, Kubernetes/Terraform, and DNS/Mail/DB Agent deployment.

### Steps

1. Adapt `docker-compose.prod.yml` for local Podman: build the four FTP project images from their existing Dockerfiles, pull official PostgreSQL and ZITADEL API/login images as needed, bind local application endpoints to loopback HTTP ports, and keep the existing durable database volumes and Web Agent/Web service socket boundary. Route `/ui/v2/login` to the Login UI and other ZITADEL paths to the API through a local HTTP proxy; use `identity.localhost` as the shared issuer host without public DNS or TLS.
2. Update the Auth Service login and introspection path to request ZITADEL's project-role scope and map only an explicitly assigned `user:write` role from the configured project's verified introspection claim to the existing `user:write` permission; retain denial when the role is absent and add focused tests for both outcomes.
3. Finish any remaining local environment values and document Podman startup, ZITADEL client/user setup (including assignment of the `user:write` project role), CLI login, and the authorized CLI-to-Master demonstration; use the existing Master (`localhost:8000`) and Auth (`localhost:8001`) CLI defaults and explain which official images require network access unless cached.
4. Verify the local mode through `docker-compose.prod.yml`: render configuration, build/start the stack with Podman, check service health and local endpoints, complete login and the role-authorized CLI-to-Master operation, and confirm Master state survives restarting application containers.

### Current Step

Complete the interactive ZITADEL CLI login and role-authorized CLI-to-Master operation after configuring the demo client and `user:write` user; then confirm state survives restarting application containers. Compose rendering, local startup, service endpoints, Web Agent registration, and Master state persistence across Master restart have been verified.

### Plan Status

IN_PROGRESS — local stack verification is complete; interactive OAuth setup and CLI authorization are pending.

---

## Verification Rules

Before changing architecture:

- Verify the current repository state.
- Treat this file as project execution state, not as historical documentation.
- Treat Structurizr as the canonical C4 architecture model.
- Treat `docs/domain-model.md` as the canonical business-domain model.
- Do not infer architecture from obsolete README diagrams when they conflict
  with the canonical models.
- Validate Structurizr identifiers and dynamic-view scopes.
- Check every included DSL file.
- Keep Agent-to-Agent communication prohibited.
- Keep scheduling and placement in Master.
- Keep reconciliation between desired and actual state explicit.
- If required libraries are missing from the environment, stop and ask the
  user to install them; continue only after the user confirms installation.

---

## Change Policy

After completing a task:

1. Update `Completed Steps`.
2. Remove resolved items from `Known Issues`.
3. Update `Current Step` to the next item in `Implementation Plan`.
4. Update `Last verified commit`.
5. Commit the state together with the corresponding project changes.

Do not use this file as a changelog.

Historical information belongs in Git history.

## Last Architect Review

Status: findings

Review: The product objective remains a demonstrable local Podman deployment,
and `docker-compose.prod.yml` is the intended deployment entry point. The
current development Compose file contains only DSL/Plesk tools, while the
production file assumes public hostnames and HTTPS/ACME. The plan now adapts
that existing production file for a local HTTP mode rather than adding a
competing Compose file. The existing Master, Auth Service, Web Agent, Web
service, PostgreSQL, and ZITADEL containers cover the local prototype scope.
The local mode must keep control-plane, authentication, and database roles
separate, preserve the Web Agent/Web service split and shared socket, and avoid
giving the Agent host container-management access. ZITADEL's issuer, callback,
and login UI URLs must work from both the host browser and containers; this is
the main integration risk. A review of the authentication path found that CLI
login requests only `openid profile email`, while a Master user creation
requires `user:write` and Auth checks that permission against introspected token
scopes. Therefore a standard login token cannot satisfy the existing CLI
acceptance scenario. The minimum secure correction is to request the configured
ZITADEL project-role claim and map only an explicitly assigned `user:write`
role to that existing permission; users without the role remain denied. No C4
or domain-model change is required. The existing
GitHub Actions CI workflow remains useful for tests and image publishing, but
remote CD and the production runbook are deferred. Local mode must not require
a VM, public DNS, TLS certificates, or remote infrastructure.

## Last Test Result

Status: PASS

- Command: `make test`
- Result: `110 passed, 1 warning in 4.05s`
- Failures: none. The warning is a Starlette deprecation warning for `anyio.abc.BlockingPortal`.
- Explanation: accepted current-assignment/current-version observations update `ActualState` and the mapped `Service.status` within one transaction. Stale observations are rejected without changing the Service status. The Current Step is satisfied.
