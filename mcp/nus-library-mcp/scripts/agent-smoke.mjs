// Exercise the agent-facing tools that never open the browser: list, status,
// wait and PDF analysis. Safe to run while another session holds the profile.
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";

const client = new Client({ name: "nus-library-agent-smoke", version: "1.0.0" });
const transport = new StdioClientTransport({
  command: process.env.NUS_MCP_NODE || process.execPath,
  args: ["dist/index.js"],
  cwd: process.cwd(),
  env: {
    ...process.env,
    NUS_MCP_DATA_DIR: process.env.NUS_MCP_DATA_DIR || "D:\\NUS-Library-MCP",
    PLAYWRIGHT_BROWSERS_PATH:
      process.env.PLAYWRIGHT_BROWSERS_PATH || "D:\\NUS-Library-MCP\\playwright-browsers",
  },
});

const call = async (name, args = {}) => {
  const result = await client.callTool({ name, arguments: args });
  const text = result.content?.[0]?.text ?? "";
  if (result.isError) throw new Error(`${name}: ${text}`);
  return { text, data: JSON.parse(text) };
};

await client.connect(transport);
const tools = (await client.listTools()).tools.map((tool) => tool.name);
console.log(`tools (${tools.length}): ${tools.join(", ")}`);

const downloads = await call("nus_list_downloads", { limit: 3 });
console.log(`nus_list_downloads: ${downloads.data.total} PDFs; newest ${downloads.data.files[0]?.path ?? "-"}`);

const jobs = await call("nus_list_jobs", { limit: 3 });
console.log(`nus_list_jobs: ${jobs.data.jobs.map((job) => `${job.id}=${job.status}`).join(", ") || "none"}`);

const research = jobs.data.jobs.find((job) => job.kind === "research");
if (research) {
  const summary = await call("nus_job_status", { job_id: research.id });
  const full = await call("nus_job_status", { job_id: research.id, detail: "full" });
  console.log(`nus_job_status ${research.id}: summary ${summary.text.length} chars, full ${full.text.length} chars`);
  const waited = await call("nus_wait_job", { job_id: research.id, timeout_sec: 5 });
  console.log(`nus_wait_job: returnedBecause=${waited.data.returnedBecause} status=${waited.data.status}`);
}

const pdf = downloads.data.files[0]?.path;
if (pdf) {
  const analysis = await call("nus_analyze_pdf", { path: pdf, query: "catalyst" });
  console.log(
    `nus_analyze_pdf: pages=${analysis.data.pageCount} sections=${analysis.data.sectionsFound.join("/")} json=${analysis.data.jsonPath}`,
  );
}
await client.close();
