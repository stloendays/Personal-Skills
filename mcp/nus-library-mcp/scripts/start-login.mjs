import { NusBrowser } from "../dist/browser.js";
import { loadConfig } from "../dist/config.js";

const browser = new NusBrowser(loadConfig());
const result = await browser.startLogin();
process.stderr.write(`${JSON.stringify(result, null, 2)}\n`);

const shutdown = async () => {
  await browser.close();
  process.exit(0);
};
process.once("SIGINT", shutdown);
process.once("SIGTERM", shutdown);

// Keep the persistent browser alive while the user completes NUS login/MFA.
await new Promise(() => undefined);
