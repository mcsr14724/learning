import asyncio
import os
from dotenv import load_dotenv
from anthropic import AsyncAnthropic
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from anthropic.lib.tools.mcp import (
    mcp_message,
    mcp_resource_to_content,
)

load_dotenv()

client = AsyncAnthropic(
    api_key=os.getenv("LITELLM_MASTER_KEY"),
    base_url=os.getenv("LITELLM_BASE_URL")
)

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL")

async def main():

    # Python MCP client: used for resources and prompts
    async with streamable_http_client(MCP_SERVER_URL) as (read, write):

        async with ClientSession(read, write) as mcp_client:

            await mcp_client.initialize()

            while True:

                question = input("\nYou: ").strip()

                if question.lower() in ("exit", "quit"):
                    break

                if not question:
                    continue

                # Retrieve the policy resource
                resource = await mcp_client.read_resource(
                    uri="/policy/admin"
                )

                # Retrieve the MCP prompt
                prompt = await mcp_client.get_prompt(
                    name="summary_prompt",
                    arguments={
                        "policy": resource.contents[0].text
                    }
                )

                # Convert MCP prompt messages to Anthropic format
                messages = [
                    mcp_message(message)
                    for message in prompt.messages
                ]

                # Add the resource and user's question
                messages.append({
                    "role": "user",
                    "content": [
                        mcp_resource_to_content(resource),
                        {
                            "type": "text",
                            "text": question
                        }
                    ]
                })

                # Anthropic API directly connects to MCP tools
                response = await client.beta.messages.create(

                    model="claude-sonnet-4-5-20250929",
                    max_tokens=2048,

                    messages=messages,

                    mcp_servers=[
                        {
                            "type": "url",
                            "url": os.getenv("MCP_SERVER_URL"),
                            "name": "user-management"
                        }
                    ],

                    tools=[
                        {
                            "type": "mcp_toolset",
                            "mcp_server_name": "MCP_SERVER_1"
                        }
                    ],

                    betas=["mcp-client-2025-11-20"]
                )

                for block in response.content:
                    if block.type == "text":
                        print("\nAssistant:", block.text)


if __name__ == "__main__":
    asyncio.run(main())