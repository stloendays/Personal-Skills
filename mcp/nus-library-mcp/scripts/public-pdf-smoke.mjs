import { request } from "playwright";

const url = "https://www.vldb.org/pvldb/vol18/p516-qiang.pdf";
const api = await request.newContext({
  extraHTTPHeaders: {
    accept: "application/pdf,application/octet-stream;q=0.9,*/*;q=0.1",
    "user-agent": "Mozilla/5.0 NUS-Library-MCP/0.2.0",
  },
});

try {
  const response = await api.get(url, { timeout: 300_000, failOnStatusCode: false });
  const body = await response.body();
  console.log(
    JSON.stringify({
      url: response.url(),
      status: response.status(),
      contentType: response.headers()["content-type"],
      bytes: body.length,
      magic: body.subarray(0, 5).toString("ascii"),
    }),
  );
} finally {
  await api.dispose();
}
