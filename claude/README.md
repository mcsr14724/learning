# MCP Client with Anthropic SDK and Gemini via LiteLLM

## Overview

This project demonstrates how to build an AI-powered MCP host using the Anthropic Python SDK, connected to a custom MCP server through **Streamable HTTP**.

The Anthropic SDK communicates with LiteLLM using its Anthropic-compatible API. LiteLLM forwards model requests to Google Gemini 3.5 Flash Lite.

The host discovers MCP tools, retrieves MCP resources and prompts, and provides them to the LLM so it can respond to user requests and decide when to invoke available tools.

## Architecture

```text
                 User
                  |
                  v
             MCP Host
                  |
          +-------+--------+
          |                |
          v                v
    Anthropic SDK       MCP Client
          |                |
          v                | Streamable HTTP
       LiteLLM              |
          |                v
          v            MCP Server
    Gemini 3.5          |
    Flash Lite      +----+---------+
                    |    |         |
                  Tools Resources Prompts
```

### Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| LLM SDK | Anthropic Python SDK |
| LLM Provider | Google Gemini |
| Model Gateway | LiteLLM |
| MCP SDK | MCP Python SDK |
| Transport | Streamable HTTP |
| Environment Variables | python-dotenv |


## 1. LiteLLM Configuration

Create `config.yaml`:

```yaml
model_list:
  - model_name: gemini-flash
    litellm_params:
      model: gemini/gemini-3.5-flash-lite
      api_key: os.environ/GEMINI_API_KEY

general_settings:
  master_key: os.environ/LITELLM_MASTER_KEY
```

### Configuration Explanation

- `model_name`: Custom model alias used by the client.
- `model`: Actual Gemini model identifier.
- `api_key`: Reads the Gemini API key from environment variables.
- `master_key`: Configures the authentication key required by clients connecting to LiteLLM.

## 2. Environment Variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
LITELLM_MASTER_KEY=your_litellm_master_key

LITELLM_BASE_URL=http://localhost:4000
MODEL_NAME=gemini-flash

MCP_SERVER_URL=http://127.0.0.1:8000/mcp
```

**Important:** Never commit `.env` to Git. Add it to `.gitignore`.

```gitignore
.env
.venv/
__pycache__/
```

## 3. Install Dependencies

Create and activate a virtual environment:

```powershell
python -m venv .venv

.venv\Scripts\activate
```

Install the required packages:

```powershell
pip install anthropic mcp python-dotenv
```

Install and configure LiteLLM:

```powershell
pip install "litellm[proxy]"
```

## 4. Start the MCP Server

Run your existing MCP server:

```powershell
python server/server.py
```

The server exposes its Streamable HTTP endpoint at:

```text
http://127.0.0.1:8000/mcp
```

### Existing MCP Capabilities

**Tools**

| Tool | Description |
|---|---|
| `create_user` | Creates a user |
| `list_users` | Lists all users |
| `get_user` | Retrieves a user |
| `update_user` | Updates user details |
| `deactivate_user` | Deactivates a user |
| `reactivate_user` | Reactivates a user |
| `delete_user` | Deletes a user |

**Resource**

```text
/policy/{role}
```

Available roles:

- admin
- user
- guest

**Prompt**

```text
summary_prompt
```

Accepts a policy argument and provides instructions to summarize the policy.

## 5. Start the LiteLLM Proxy

Run:

```powershell
litellm --config config.yaml --port 4000
```

LiteLLM exposes an Anthropic-compatible API endpoint:

```text
http://localhost:4000
```

The Anthropic SDK uses this endpoint instead of connecting directly to Anthropic's API.

## 6. MCP Host Implementation

The host is responsible for coordinating the Anthropic SDK and MCP client.

### Main Responsibilities

1. Connect to the MCP server using Streamable HTTP.
2. Initialize the MCP client session.
3. Discover available tools using `list_tools()`.
4. Convert MCP tools into Anthropic-compatible tools using `async_mcp_tool()`.
5. Retrieve resources using `read_resource()`.
6. Retrieve prompts using `get_prompt()`.
7. Provide the available context and tools to the LLM.
8. Let the LLM decide when an MCP tool should be invoked.
9. Execute tool calls and return their results through the Anthropic tool runner.

Run the host:

```powershell
python claude/host.py
```

## 7. How Tool Execution Works

The host discovers the available MCP tools:

```python
tools_result = await mcp_client.list_tools()
```

It converts them into Anthropic-compatible tools:

```python
tools = [
    async_mcp_tool(tool, mcp_client)
    for tool in tools_result.tools
]
```

The Anthropic SDK tool runner handles the tool execution cycle:

```python
runner = anthropic_client.beta.messages.tool_runner(
    model=os.getenv("MODEL_NAME"),
    max_tokens=2048,
    system=system_prompt,
    tools=tools,
    messages=messages
)

async for message in runner:
    final_message = message
```

The LLM decides which available tool is relevant to the user's request.

For example:

**User:** Show me all users.

**LLM:** Selects `list_users`.

**MCP Client:** Executes the selected MCP tool against the server.

**MCP Server:** Returns the user list.

**LLM:** Processes the result and generates a natural-language response.

## 8. How Resources and Prompts Work

The host retrieves the existing resources:

```python
resource = await mcp_client.read_resource(
    uri="/policy/admin"
)
```

It retrieves the existing prompt:

```python
prompt_result = await mcp_client.get_prompt(
    name="summary_prompt",
    arguments={"policy": policy_text}
)
```

The retrieved resource content and prompt instructions are provided to the LLM as context.

The LLM uses this context to answer questions about organizational policies and summarize them when requested.

**Note:** In this implementation, the host preloads all three policy resources and the prompt for each role. The LLM selects relevant information from the supplied context. Resources and prompts are not dynamically invoked by the LLM.

## 9. Example User Queries

### User Management

```text
Create a user named Rahul with admin role.
```

```text
Show me all the users present now.
```

```text
Get the details of a particular user.
```

```text
Deactivate this user.
```

```text
Update the user's contact information.
```

### Policy Resources

```text
What is the admin policy?
```

```text
Explain the guest policy.
```

```text
What rules should normal users follow?
```

### Policy Prompts

```text
Summarize the admin policy.
```

```text
Give me a short summary of the guest policy.
```

## 10. Execution Order

Start the three components in separate terminals:

**Terminal 1 – MCP Server**

```powershell
python server/server.py
```

**Terminal 2 – LiteLLM Proxy**

```powershell
litellm --config config.yaml --port 4000
```

**Terminal 3 – MCP Host**

```powershell
python claude/host.py
```

## Key Concepts Learned

- Building an MCP host using the Anthropic Python SDK.
- Connecting to an MCP server through Streamable HTTP.
- Discovering and reusing existing MCP tools.
- Converting MCP tools into Anthropic-compatible tools.
- Using Anthropic SDK's `tool_runner()` for automatic tool execution.
- Reading MCP resources.
- Retrieving MCP prompts.
- Integrating LiteLLM as an LLM gateway.
- Connecting Gemini models through an Anthropic-compatible API.
- Managing API keys through environment variables.

---