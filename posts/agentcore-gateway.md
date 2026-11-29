---
title: "AgentCore Gateway"
date: 2026-11-29
description: How Amazon Bedrock AgentCore Gateway gives agents one secure endpoint to reach tools, other agents, and models.
draft: true
---

Every agent I build ends up needing the same things: a few tools, some credentials, and a way to call them safely. Amazon Bedrock AgentCore Gateway is AWS's answer to that. It gives agents a single, secure access point to reach tools, other agents, and models.

## What it does

Gateway converts things you already have into MCP-compatible tools behind one endpoint. That includes AWS Lambda functions, OpenAPI specs, Smithy models, and remote MCP servers. Define a tool once and any agent in your org can use it through the gateway endpoint.

There are also one-click integrations with tools like Salesforce, Slack, Jira, Asana, and Zendesk, plus semantic tool discovery so an agent can find the right tool without you listing them all.

![AgentCore Gateway architecture: agents authenticate inbound with JWT or IAM, the gateway routes to Lambda, OpenAPI/Smithy, MCP servers, HTTP targets, and model providers](/images/agentcore-gateway.png)

## Three kinds of targets

A gateway has targets, and they come in three categories:

- **MCP targets**: APIs, Lambda functions, MCP servers, and tool definitions. The gateway aggregates them into a unified virtual MCP server.
- **HTTP targets**: things like AgentCore Runtime agents or A2A services. Traffic is proxied directly, with no aggregation or protocol translation.
- **Inference targets**: routes LLM requests to model providers through a unified, model-based routing endpoint.

## Auth in both directions

Inbound, the Gateway authorizer supports four options: OAuth (JWT), IAM (SigV4), authenticate-only (validate tokens and delegate authorization to the target), and no authorization, which is for dev and test only.

Outbound, Lambda and Smithy targets use the execution role attached to the gateway. OpenAPI and MCP server targets can use an AgentCore credential provider that stores API key or OAuth credentials, IAM SigV4 signing, or no auth for public endpoints. The nice part is that backend credentials never leave AWS.

## Creating a gateway

Here's an example from the AWS blog that creates a gateway with a Cognito-backed JWT authorizer:

```bash
aws bedrock-agentcore-control create-gateway \
 --name pilot-gateway \
 --role-arn arn:aws:iam::<account-id>:role/GatewayRole \
 --protocol-type MCP \
 --authorizer-type CUSTOM_JWT \
 --authorizer-configuration '{
 "customJWTAuthorizer": {
 "discoveryUrl": "https://cognito-idp.<region>.amazonaws.com/<pool-id>/.well-known/openid-configuration",
 "allowedClients": ["pilot-gateway-client"]
 }
}'
```

## Things to know

Gateway rate limits are fail-open by default. If the rate limit service is unavailable, requests are allowed through. So keep your deny-by-default authorization independent of rate limits.

For observability, you get CloudWatch Logs and CloudTrail.

I like that this moves tool access out of each agent and into one governed place. Next I want to wire one up to a real agent and see how the semantic discovery holds up.
