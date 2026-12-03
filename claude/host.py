import asyncio
import os

from dotenv import load_dotenv
from anthropic import AsyncAnthropic

from anthropic.lib.tools.mcp import async_mcp_tool

from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

load_dotenv()

anthropic_client = AsyncAnthropic(
    api_key=os.getenv("LITELLM_MASTER_KEY"),
    base_url=os.getenv("LITELLM_BASE_URL")
)


async def main():

    async with streamable_http_client(
        os.getenv("MCP_SERVER_URL")
    ) as (read, write):

        async with ClientSession(read, write) as mcp_client:

            await mcp_client.initialize()

            # 1. Discover existing MCP tools
            tools_result = await mcp_client.list_tools()

            tools = [
                async_mcp_tool(tool, mcp_client)
                for tool in tools_result.tools
            ]

            # 2. Load existing MCP resources
            policy_context = []

            for role in ["admin", "user", "guest"]:

                resource = await mcp_client.read_resource(
                    uri=f"/policy/{role}"
                )

                policy_text = resource.contents[0].text

                policy_context.append(
                    f"""
                    {role.upper()} POLICY:
                    {policy_text}
                    """
                )

                # 3. Load the existing MCP prompt
                prompt_result = await mcp_client.get_prompt(
                    name="summary_prompt",
                    arguments={"policy": policy_text}
                )

                for message in prompt_result.messages:
                    content = message.content

                    if hasattr(content, "text"):
                        prompt_text = content.text
                    else:
                        prompt_text = str(content)

                    policy_context.append(
                        f"""
                        MCP PROMPT FOR {role.upper()}:
                        {prompt_text}
                        """
                    )

            # 4. Provide available MCP context to the LLM
            system_prompt = """
            You are an AI assistant connected to an MCP server.

            You have access to:

            1. MCP tools:
               Use the available tools whenever the user's request
               requires an operation such as creating, listing,
               updating, deactivating, reactivating or deleting users.

            2. MCP resources:
               The admin, user and guest policies are provided
               in the context below.
               Select the relevant policy based on the user's request.

            3. MCP prompts:
               The summary_prompt instructions are provided below.
               Apply them when the user requests a policy summary.

            Decide which available capability is relevant based
            on the user's actual request.

            Do not call tools unnecessarily.
            Do not invent policy information.
            """

            system_prompt += "\n\nAVAILABLE MCP RESOURCES AND PROMPTS:\n"

            system_prompt += "\n".join(policy_context)

            print("Connected to MCP server!")
            print("Available tools:")

            for tool in tools:
                print("-", tool.name)

            print("\nType 'exit' to quit.")

            # 5. Conversation loop
            messages = []

            while True:

                question = input("\nYou: ").strip()

                if question.lower() in ("exit", "quit"):
                    break

                if not question:
                    continue

                messages.append({
                    "role": "user",
                    "content": question
                })

                # 6. Let the LLM decide whether to use MCP tools
                runner = anthropic_client.beta.messages.tool_runner(
                    model=os.getenv("MODEL_NAME"),
                    max_tokens=2048,
                    system=system_prompt,
                    tools=tools,
                    messages=messages
                )

                final_message = None

                async for message in runner:
                    final_message = message

                if final_message:
                    response_text = "\n".join(
                        block.text
                        for block in final_message.content
                        if block.type == "text"
                    )

                    print("\nAssistant:", response_text)

                    messages.append({
                        "role": "assistant",
                        "content": response_text
                    })


if __name__ == "__main__":
    asyncio.run(main())