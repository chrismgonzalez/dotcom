---
title: "AgentCore Execution: Deep Dive"
description: "How AgentCore Runtime, Code Interpreter, Gateway and Policy run AI agents securely in production"
event: "AWS Community Day Midwest 2026 · AWS Summit New York 2026"
---

Presented at AWS Community Day Midwest 2026 (with Brian Tarbox) and AWS Summit New York 2026.

**▶ [Watch the talk on YouTube](https://youtu.be/g-zGlAB_qrY)**

## Abstract

Moving AI agents from local scripts to production requires robust infrastructure and ironclad security. This session explores how Amazon Bedrock AgentCore eliminates the "undifferentiated heavy lifting" of agent deployment. We will dive deep into the AgentCore Runtime, which uses hardened Firecracker microVMs for secure, serverless execution, and AgentCore Policy, which enforces deterministic security boundaries around your tools.

### Key Takeaways

- **Serverless agent execution:** Discover how AgentCore Runtime abstracts resource sizing entirely, automatically scaling up to 2 vCPU and 8 GB of memory to match your code's demand.
- **Sandboxed capabilities:** Learn how the Code Interpreter executes in isolated, single-use microVMs with no external network egress to prevent lateral movement and data exfiltration.
- **Deterministic governance:** See how to use AgentCore Gateway and Cedar policies to strictly govern agent-to-tool interactions and block unauthorized actions outside of the agent's core logic.

## Speakers

- Brian Tarbox
- Chris Gonzalez
