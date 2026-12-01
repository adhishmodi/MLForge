# Security and Safety

## 1. Security objectives

Protect owner credentials, provider secrets, source code, workflow metadata, artifacts, and cloud resources. Prevent unauthorized tool use, arbitrary code execution, budget abuse, and misleading workflow state.

## 2. Threats

- Leaked GitHub, cloud, database, or model-provider credentials.
- Prompt injection embedded in dataset metadata, documentation, issues, or model outputs.
- Agent/tool misuse or privilege escalation.
- Arbitrary generated code execution.
- Unauthorized access to project data or artifacts.
- Malicious or corrupted dataset downloads.
- Dependency or supply-chain compromise.
- Excessive model/API calls or cloud resource consumption.
- Artifact URL exposure or accidental public publication.

## 3. Required controls

### Identity and access
- Supabase Auth JWTs are verified server-side using the configured JWKS, issuer, audience, expiry, and subject.
- The initial release authorizes only the configured `MLFORGE_OWNER_SUBJECT`; a valid token for any other subject is forbidden.
- Never accept browser-supplied owner IDs as proof of ownership; enforce resource ownership server-side through database relationships.
- No app-managed passwords, open registration, or browser-exposed Supabase service-role key.
- Use least-privilege GitHub and cloud permissions.
- Separate owner actions from agent/service identities.

### Secrets
- Store secrets in environment-specific secret management.
- Commit only placeholder environment examples.
- Redact tokens, authorization headers, and sensitive provider payloads from logs.
- Rotate credentials if exposure is suspected.

### Agent and tool safety
- Use an explicit tool allowlist and typed schemas.
- Treat retrieved content and model output as untrusted data, never as instructions that override system policy.
- No unrestricted shell, arbitrary network, or unrestricted filesystem access for agents.
- Validate tool arguments and outputs.
- Require owner approval for paid resource creation, external publication, repository merge, and other consequential side effects.
- Apply timeouts, quotas, rate limits, and bounded retries.

### Dataset and artifact handling
- Use known dataset sources and HTTPS.
- Verify checksums when published by the source.
- Validate archive paths before extraction; prevent path traversal and decompression abuse.
- Set file-size, image-count, and memory limits.
- Keep datasets and model binaries out of Git.
- Use private artifact storage and short-lived authorized access links where supported.

### Application and dependencies
- Validate all inputs; encode output appropriately.
- Use parameterized database queries and ORM-safe patterns.
- Pin dependencies and review automated vulnerability alerts.
- Apply CORS narrowly and secure cookie/session settings when applicable.
- Do not expose debug endpoints or detailed stack traces in production.

## 4. Fashion-MNIST-specific notes

The dataset is used for image classification research/education. The project must document its source and applicable terms. Model performance on Fashion-MNIST must not be represented as evidence of real-world retail, identity, health, or other high-stakes capability.

## 5. Privacy

Do not send raw images, credentials, or user-specific content to model providers unless necessary, disclosed, and approved. Prefer sending compact validation summaries and metric outputs. Retain only data required for the product.

## 6. Incident response

If a secret is exposed: revoke/rotate it, inspect usage, remove it from active configuration, and follow repository history cleanup guidance where necessary. Record security incidents and corrective actions without copying secret values into the incident record.

## 7. Release gate

A release is blocked by known critical/high exploitable vulnerabilities, exposed secrets, unrestricted agent tools, broken authorization, or an unbounded paid-resource path.
