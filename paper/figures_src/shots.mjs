import { chromium } from "@playwright/test";

const base = "http://localhost:19104";
const out = "/home/shreyas/projects/Verdandi/paper_workspace/screens";
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1600, height: 1000 } });
for (const [route, name] of [["/live", "live"], ["/ml", "ml"], ["/reports", "reports"]]) {
  await page.goto(base + route, { waitUntil: "networkidle" });
  await page.waitForTimeout(2500);
  await page.screenshot({ path: `${out}/${name}.png`, fullPage: false });
  console.log(name, await page.title());
}
await browser.close();
