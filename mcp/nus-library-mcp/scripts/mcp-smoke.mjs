import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const node =
  process.env.NUS_MCP_NODE ||
  "C:\\Users\\ASUS\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\node\\bin\\node.exe";
const client = new Client({ name: "nus-library-smoke", version: "1.0.0" });
const transport = new StdioClientTransport({
  command: node,
  args: ["dist/index.js"],
  cwd: process.cwd(),
  env: {
    ...process.env,
    NUS_MCP_DATA_DIR: process.env.NUS_MCP_DATA_DIR || "D:\\NUS-Library-MCP",
    PLAYWRIGHT_BROWSERS_PATH:
      process.env.PLAYWRIGHT_BROWSERS_PATH || "D:\\NUS-Library-MCP\\playwright-browsers",
  },
});

await client.connect(transport);
const tools = await client.listTools();
console.log(JSON.stringify(tools.tools.map((tool) => tool.name), null, 2));
await client.close();
