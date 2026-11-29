---
title: "Zero to Agent: A Beginner's Guide to AWS AgentCore and Strands SDK"
---

## Build Your First Agent with Amazon Bedrock AgentCore and Strands SDK

**Target Audience:** Developers with basic Python experience who are curious about AI agents
**Prerequisites:** AWS account, Python 3.9+ installed, basic command-line familiarity
**Time to Complete:** 45-60 minutes

> **Note:** In this talk, we'll be using [uv](https://docs.astral.sh/uv/) as our Python package manager. All commands will be run with `uv run` for simplified dependency management. If you don't have `uv` installed, you can install it with `curl -LsSf https://astral.sh/uv/install.sh | sh` or use your preferred Python package manager instead.

## What You'll Build

You'll build:

- A working AI agent that understands natural language
- A custom tool that lets your agent take real actions
- A production deployment running on AWS
- Automatic scaling, session management, and monitoring

You don't need ML expertise or complex infrastructure knowledge.

## Why AI Agents Matter

Chatbots answer questions. Agents take actions.

### Chatbot vs Agent

| Chatbot                   | Agent                                |
| ------------------------- | ------------------------------------ |
| Responds to user messages | Works toward a goal                  |
| Usually text in, text out | Can call tools and APIs              |
| Limited to conversation   | Can take actions                     |
| Often stateless           | May use sessions, memory, or context |

Agents become useful when they interact with the real world through tools: looking up data, calling APIs, updating systems, performing tasks on your behalf.

## Understanding the Core Concepts

### What Is an AI Agent?

An AI agent is an application that:

1. Uses a foundation model to reason about a task
2. Decides what steps to take
3. Uses tools when needed
4. Returns a useful result

### Core Components of an Agent

- **Model** - The AI foundation model (like Claude or GPT)
- **Instructions** - Guidance on how the agent should behave
- **Tools** - Functions the agent can call to take actions
- **Context** - Information about the current conversation or task
- **Runtime** - The environment where the agent executes
- **Observability** - Logs and metrics to understand what happened

You don't need to understand every advanced agent architecture. Start simple.

## The Role of Strands SDK

**Strands SDK** is AWS's developer-friendly framework for building agents in Python.

### What Strands Helps You Do

- Define an agent with clean Python code
- Connect it to foundation models via Amazon Bedrock
- Add custom tools with a simple decorator
- Run and test locally
- Prepare for deployment

### Why Use an SDK?

Without a framework, you'd manually manage:

- Prompt structure and formatting
- Tool definitions and schemas
- Tool calling protocols
- Model response parsing
- Conversation state management
- Error handling and retries

Strands handles the plumbing. You focus on what the agent does.

## The Role of Amazon Bedrock AgentCore

A local agent demo is great for learning, but production is different.

### What Production Agents Need

- Secure hosting with proper authentication
- Automatic scaling for varying load
- Session management across conversations
- Monitoring and observability
- Easy deployment and updates
- Integration with AWS services

### What AgentCore Provides

AgentCore is the managed production layer for agents. It handles operational concerns so you can focus on agent logic.

The flow: You write Python code. AgentCore hosts and operates it. Users call your deployed agent.

Strands helps you build the agent. AgentCore helps you run it in production.

### How AgentCore Works

AgentCore Runtime provides a managed execution environment for your agents:

- Container-based hosting: Your agent code runs in isolated containers (via Docker/ECR)
- Automatic scaling based on demand
- Built-in session isolation and state management
- Integrated CloudWatch logging and X-Ray tracing
- IAM-based authentication and authorization

AgentCore differs from traditional serverless:

- Long-running sessions (up to 8 hours)
- Stateful interactions across invocations
- Built-in tools (Code Interpreter, Browser)
- Native memory integration for conversation persistence

## Setup: Before We Start Coding

### Install Dependencies

```bash
# Install Strands SDK and AgentCore CLI
uv pip install strands-agents strands-agents-tools bedrock-agentcore-starter-toolkit

# Configure AWS credentials (if not already done)
aws configure
```

### What We're Building

A **customer support order status agent** that can:

- Understand natural language requests
- Decide when it needs order information
- Call a custom Python tool to look up data
  - Return helpful responses to users

Example interaction:

- User: "Can you check the status of order 12345?"

- Agent: Recognizes it needs data → Calls tool → Returns "Your order has shipped! Expected delivery: June 5, 2026..."

## Part 1: Create Your First Agent (The Chatbot Phase)

Start with the simplest possible agent. Create a file called `agent.py`:

```python
from strands import Agent

# Create your first agent
# Note: Defaults to Claude Sonnet 4 via Amazon Bedrock
agent = Agent(
    instructions="You are a helpful customer support assistant that answers questions clearly and concisely."
)

# Test it locally
print("=== Testing Basic Agent ===")
response = agent("Hello! Can you help me with my order?")
print(response)
```

### Run It

```bash
uv run agent.py
```

You created an agent that can:

- Understand natural language
- Generate helpful responses
- Maintain a conversation tone

This is still mostly a chatbot. It responds intelligently, but it can't look up real order data, call APIs, or take actions.

Tools change this.

## Part 2: Add a Custom Tool (The Agent Phase)

Now we'll transform our chatbot into a true agent by giving it the ability to take action.

Update your `agent.py`:

```python
from strands import Agent, tool

@tool
def get_order_status(order_id: str) -> str:
    """Look up the current status of a customer order.

    Args:
        order_id: The order ID to look up (e.g., "12345")

    Returns:
        Current status information for the order
    """
    # In a real app, you'd query a database or call an API
    # For demo purposes, we'll use mock data
    orders = {
        "12345": "Your order has shipped! Expected delivery: June 5, 2026. Tracking: 1Z999AA10123456784",
        "67890": "Your order is being prepared for shipment. Expected to ship by June 3, 2026.",
        "54321": "Your order was delivered on June 1, 2026.",
        "11111": "Your order is processing. We'll send an update within 24 hours.",
    }

    return orders.get(order_id, f"Order {order_id} not found. Please verify the order ID is correct.")


# Create an agent with the tool
order_agent = Agent(
    instructions="""You are a helpful customer support assistant.
    When a customer asks about their order status, use the get_order_status tool.
    If they don't provide an order ID, politely ask for it.
    Never make up order information - always use the tool to look it up.
    Keep your responses friendly and helpful.""",
    tools=[get_order_status]
)

# Test the agent with the tool
print("\n=== Testing Agent with Tool ===")
response = order_agent("Can you check the status of order 12345?")
print(response)

print("\n" + "="*60)
response = order_agent("What about order 67890?")
print(response)
```

### Run It

```bash
uv run agent.py
```

Your agent crossed from chatbot into true agent territory. Watch what happened under the hood:

1. User asked a question: "Can you check the status of order 12345?"
2. Agent analyzed the request: "I need to look up order data"
3. Agent called the tool: `get_order_status("12345")`
4. Tool returned data: "Your order has shipped!..."
5. Agent composed response: Turned raw data into a friendly message

The agent decided to use a tool, executed it, and incorporated the results.

### Understanding the @tool Decorator

The `@tool` decorator:

- Converts your Python function into a tool the agent can use
- Generates a schema from your docstring
- Makes the function discoverable by the agent
- Handles the calling protocol

You write a normal Python function with a clear docstring. Strands handles the rest.

## Part 3: Improving Agent Instructions

Instructions are crucial. They shape how your agent behaves and uses its tools.

### Good Instructions Include

- Clear role definition: "You are a customer support assistant"
- Tool usage guidance: "When users ask about orders, use the get_order_status tool"
- Safety guardrails: "Never make up order information"
- Tone and style: "Keep responses friendly and helpful"
- Edge case handling: "If they don't provide an order ID, ask for it"

### Try This Experiment

Test what happens without clear instructions:

```python
# Vague instructions
bad_agent = Agent(
    instructions="You help with orders.",
    tools=[get_order_status]
)

response = bad_agent("What's the status of my order?")
print(response)
```

The agent might not ask for the order ID, might make up information, or might not use the tool at all.

Clear instructions are as important as the tools themselves.

## Part 4: Testing Your Agent Locally

Before deploying, make your agent interactive for local testing.

Add this to the bottom of `agent.py`:

```python
if __name__ == "__main__":
    print("\n" + "="*60)
    print(" LIVE DEMO - Customer Support Agent")
    print("="*60)
    print("\nThis agent can look up order statuses!")
    print("\nTry asking:")
    print("  - 'Can you check the status of order 12345?'")
    print("  - 'What about order 67890?'")
    print("  - 'Where is my order 54321?'")
    print("\nType 'quit' to exit\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nThanks for trying the demo! ")
            break

        response = order_agent(user_input)
        print(f"Agent: {response}\n")
```

Now run it and have a conversation:

```bash
uv run agent.py
```

Try these test cases:

- Ask about an order without providing the ID
- Ask about a non-existent order
- Ask follow-up questions
- Try to trick it into making up data

You'll discover edge cases and refine your instructions.

## Part 5: Deploying to Production with AgentCore

Your agent works locally. Deploy it to AWS.

### Step 1: Prepare Your Agent Code

Create a file called `agent.py` with your agent code (we'll use the order status agent from earlier).

### Step 2: Configure Your Agent for AgentCore

Update your `agent.py` to use the AgentCore wrapper:

```python
from strands import Agent, tool
from bedrock_agentcore.runtime import BedrockAgentCoreApp

@tool
def get_order_status(order_id: str) -> str:
    """Look up the current status of a customer order."""
    orders = {
        "12345": "Your order has shipped! Expected delivery: June 5, 2026.",
        "67890": "Your order is being prepared for shipment.",
        "54321": "Your order was delivered on June 1, 2026.",
    }
    return orders.get(order_id, f"Order {order_id} not found.")

agent = Agent(
    instructions="""You are a customer support assistant.
    Use the get_order_status tool when users ask about their orders.""",
    tools=[get_order_status]
)

# AgentCore application wrapper
app = BedrockAgentCoreApp()

@app.entrypoint
def agent_invocation(payload, context):
    """Entry point for AgentCore invocations."""
    user_message = payload.get("prompt", "No prompt provided")
    result = agent(user_message)
    return {"response": str(result.message)}

# Run the application
app.run()
```

### Step 3: Configure and Deploy to AWS

First, configure your agent deployment:

```bash
uv run agentcore configure -e agent.py
```

This will prompt you for:

- Execution role (press Enter to auto-create)
- ECR repository (press Enter to auto-create)
- Memory configuration (you can skip for now by typing 's')

Deploy with AgentCore:

```bash
uv run agentcore deploy
```

AgentCore built:

- A Docker container with your agent code
- Pushed the container to Amazon ECR
- Created an AgentCore Runtime with your agent
- Set up IAM roles and permissions
- Configured CloudWatch logging and X-Ray tracing
- Created a live endpoint for invocations

Output shows:

```
Container deployed to Bedrock AgentCore
Agent ARN: arn:aws:bedrock-agentcore:us-east-1:123456789012:runtime/agent-xyz
Endpoint: DEFAULT
GenAI Observability Dashboard: https://console.aws.amazon.com/cloudwatch/...
```

### Step 4: Test Your Deployed Agent

Use the AgentCore CLI:

```bash
uv run agentcore invoke "Can you check order 12345?"
```

Use curl (requires AWS SigV4 authentication, easier to use the agentcore CLI):

```bash
# Note: Requires AWS SigV4 authentication
# Easier to use the agentcore CLI for testing
uv run agentcore invoke '{"prompt": "What is the status of order 67890?"}'
```

Use the AWS Console:

Navigate to the monitoring dashboard link from the deploy output to see:

- Request logs
- Latency metrics
- Error rates
- Tool invocations

## You Built a Production Agent

You built and deployed a production AI agent in less than an hour.

You have:

- An agent that understands natural language
- A custom tool that takes real actions
- Production infrastructure that scales automatically
- Session management handled for you
- Monitoring and logging built-in
- A live API endpoint anyone can call

Time invested: ~15 minutes of coding
Infrastructure created: Everything needed for production

## Common Beginner Mistakes (And How to Avoid Them)

### Mistake 1: Trying to Build a Huge Agent First

Don't: "Build me an agent that handles all customer support"
Do: "Build me an agent that checks order status"

Start with one task and one tool. Prove it works. Then expand.

### Mistake 2: Giving Vague Instructions

Don't: "You are a helpful assistant"
Do: "You are a customer support assistant. When users ask about orders, use the get_order_status tool. Never make up information."

Be explicit about when and how tools should be used.

### Mistake 3: Letting the Agent Invent Data

Don't let the agent respond to "What's my order status?" without calling the tool.
Do force it to either call the tool or say it needs the order ID.

Add guardrails in your instructions: "Never make up order information."

### Mistake 4: Ignoring Observability

Don't deploy and forget.
Do check CloudWatch logs, monitor latency, track tool usage.

AgentCore gives you monitoring for free. Use it.

### Mistake 5: Treating the Model as the Whole Application

The foundation model is one component. Tools, runtime, security, instructions, and user experience all matter.

## Next Steps: Making It More Sophisticated

Now that you have a working agent, here are ways to expand it:

### Add More Tools

```python
@tool
def cancel_order(order_id: str) -> str:
    """Cancel a customer order."""
    # Implementation here
    pass

@tool
def modify_shipping_address(order_id: str, new_address: str) -> str:
    """Update the shipping address for an order."""
    # Implementation here
    pass
```

### Connect to Real Databases

Replace the mock data with actual database queries:

```python
import boto3

@tool
def get_order_status(order_id: str) -> str:
    """Look up real order data from DynamoDB."""
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table('orders')
    response = table.get_item(Key={'order_id': order_id})
    # Process response...
    return response['Item']['status']
```

### Add Authentication

Configure authentication during the `agentcore configure` step:

```bash
# Configure with JWT authentication
uv run agentcore configure -e agent.py \
  --authorizer-config '{"customJWTAuthorizer": {"discoveryUrl": "https://..."}}'
```

Or use AWS IAM authentication (default), which is automatically configured. See the [Identity quickstart](https://github.com/aws/bedrock-agentcore-starter-toolkit/blob/main/documentation/docs/user-guide/identity/quickstart.md) for detailed authentication setup.

```json
{
  "runtime": {
    "authentication": {
      "type": "AWS_IAM"
    }
  }
}
```

### Integrate with External APIs

```python
import requests

@tool
def get_shipping_estimate(origin: str, destination: str) -> str:
    """Get real-time shipping estimates."""
    response = requests.post(
        "https://shipping-api.example.com/estimate",
        json={"origin": origin, "destination": destination}
    )
    return response.json()['estimate']
```

### Add Memory and Context

Use AgentCore Memory for conversation persistence:

```python
from bedrock_agentcore.memory.integrations.strands.config import AgentCoreMemoryConfig
from bedrock_agentcore.memory.integrations.strands.session_manager import AgentCoreMemorySessionManager

# Configure memory
memory_config = AgentCoreMemoryConfig(
    memory_id=os.getenv("BEDROCK_AGENTCORE_MEMORY_ID"),
    session_id=context.session_id,
    actor_id="user-123"
)
session_manager = AgentCoreMemorySessionManager(memory_config, region="us-east-1")

agent = Agent(
    instructions="...",
    tools=[get_order_status],
    session_manager=session_manager  # Enable memory integration
)
```

Configure memory during deployment by answering "yes" when prompted by `agentcore configure`.

## How to Think About Your First Real Agent

A good first agent task is:

- Easy to explain
- Narrow in scope
- Connected to one or two tools
- Useful even if simple
- Safe to test with limited permissions

### Good First Agent Ideas

- **Order status assistant** (what we built)
- **Internal documentation helper** - Searches company docs
- **Ticket triage assistant** - Categorizes support tickets
- **Meeting summary assistant** - Summarizes meeting notes
- **Cloud resource lookup** - Checks AWS resource status
- **FAQ assistant** - Answers common questions with escalation

### Not-So-Good First Agent Ideas

- "Build me a digital employee" - Too broad
- "Handle all customer interactions" - Too complex
- "Autonomous decision-making system" - Too risky

**Start narrow. Prove value. Then expand.**

## Understanding Costs

### Development Costs

- Strands SDK: Free
- Local testing: Free
- AgentCore CLI: Free

### Production Costs (Pay-as-you-go)

- Amazon Bedrock: Per-token pricing for Claude/other models
- AgentCore Runtime: Per-session compute time
- Amazon ECR: Container storage (minimal cost)
- CloudWatch: Logs and monitoring

AWS Free Tier covers initial experimentation. Production costs scale with usage.

Cost optimization tips:

- Use efficient prompts to reduce token usage
- Implement caching where appropriate
- Monitor usage in CloudWatch
- Set billing alarms

## Troubleshooting Common Issues

### "Agent isn't calling my tool"

Check:

- Is your docstring clear and descriptive?
- Are your instructions telling the agent when to use the tool?
- Are you testing with a request that needs the tool?

### "Deployment failed"

Check:

- Are your AWS credentials configured?
- Do you have IAM permissions?
- Is your AWS region supported by Bedrock?

### "Agent is too slow"

Check:

- Are you using an appropriate model size?
- Is your tool making slow external API calls?
- Check CloudWatch metrics for bottlenecks

### "Agent gives wrong answers"

Check:

- Are your instructions clear and specific?
- Is your tool returning correct data?
- Are you handling edge cases in your tool?

## Resources

### Documentation

- [AWS Bedrock AgentCore Documentation](https://docs.aws.amazon.com/bedrock/)
- [Strands SDK Documentation](https://strandsagents.com/)
- [Amazon Bedrock Pricing](https://aws.amazon.com/bedrock/pricing/)

### Example Code

- Complete code from this tutorial: [GitHub Repository]
- More example agents: [AWS Samples Repository]

### Community

- AWS re:Post for AgentCore questions
- Strands SDK GitHub Issues
- AWS Developer Forums

## Key Takeaways

Review what we learned:

1. Agents ≠ Chatbots. Agents take actions through tools
2. Strands SDK makes it beginner-friendly with clean Python API and minimal boilerplate
3. AgentCore removes infrastructure complexity with one command to deploy
4. Instructions matter as much as tools. Guide your agent's behavior
5. Start small, then expand. One task, one tool, prove it works
6. You can build this today. No ML PhD required

## What's Next?

The fastest way to learn agents: build one useful agent, give it one useful tool, deploy it, and improve it.

Your homework:

1. Modify the order status agent to add a second tool
2. Connect it to a real data source instead of mock data
3. Deploy it and share the endpoint with a colleague
4. Monitor usage for a week and iterate

You're equipped to build production AI agents. Go build something useful.

## Complete Code Reference

Complete code for local testing:

```python
"""
Customer Support Order Status Assistant - Local Testing
"""

from strands import Agent, tool

@tool
def get_order_status(order_id: str) -> str:
    """Look up the current status of a customer order.

    Args:
        order_id: The order ID to look up (e.g., "12345")

    Returns:
        Current status information for the order
    """
    # In production, query your database or API here
    orders = {
        "12345": "Your order has shipped! Expected delivery: June 5, 2026. Tracking: 1Z999AA10123456784",
        "67890": "Your order is being prepared for shipment. Expected to ship by June 3, 2026.",
        "54321": "Your order was delivered on June 1, 2026.",
        "11111": "Your order is processing. We'll send an update within 24 hours.",
    }

    return orders.get(order_id, f"Order {order_id} not found. Please verify the order ID is correct.")


# Create the agent
order_agent = Agent(
    instructions="""You are a helpful customer support assistant.
    When a customer asks about their order status, use the get_order_status tool.
    If they don't provide an order ID, politely ask for it.
    Never make up order information - always use the tool to look it up.
    Keep your responses friendly and helpful.""",
    tools=[get_order_status]
)


# Local testing mode
if __name__ == "__main__":
    print("\n" + "="*60)
    print(" Customer Support Agent - Interactive Demo")
    print("="*60)
    print("\nThis agent can look up order statuses!")
    print("\nTry asking:")
    print("  - 'Can you check the status of order 12345?'")
    print("  - 'What about order 67890?'")
    print("  - 'Where is my order 54321?'")
    print("\nType 'quit' to exit\n")

    while True:
        user_input = input("You: ")
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\nThanks for trying the demo! ")
            break

        response = order_agent(user_input)
        print(f"Agent: {response}\n")
```

For AgentCore production deployment, wrap your agent with BedrockAgentCoreApp:

```python
"""
Customer Support Order Status Assistant - Production (AgentCore)
"""

from strands import Agent, tool
from bedrock_agentcore.runtime import BedrockAgentCoreApp

@tool
def get_order_status(order_id: str) -> str:
    """Look up the current status of a customer order.

    Args:
        order_id: The order ID to look up (e.g., "12345")

    Returns:
        Current status information for the order
    """
    orders = {
        "12345": "Your order has shipped! Expected delivery: June 5, 2026. Tracking: 1Z999AA10123456784",
        "67890": "Your order is being prepared for shipment. Expected to ship by June 3, 2026.",
        "54321": "Your order was delivered on June 1, 2026.",
        "11111": "Your order is processing. We'll send an update within 24 hours.",
    }
    return orders.get(order_id, f"Order {order_id} not found. Please verify the order ID is correct.")


# Create the agent
agent = Agent(
    instructions="""You are a helpful customer support assistant.
    When a customer asks about their order status, use the get_order_status tool.
    If they don't provide an order ID, politely ask for it.
    Never make up order information - always use the tool to look it up.
    Keep your responses friendly and helpful.""",
    tools=[get_order_status]
)

# AgentCore application wrapper
app = BedrockAgentCoreApp()

@app.entrypoint
def invoke(payload, context):
    """Entry point for AgentCore invocations."""
    user_message = payload.get("prompt", "")
    result = agent(user_message)
    return {"response": str(result.message)}

if __name__ == "__main__":
    app.run()
```

Questions? Feedback? Share your agents with us!

_This tutorial was presented at Scenic City Summit on June 5, 2026. Follow for more AI agent related content and AWS tutorials._
