// Capture the website's RustyConduit screenshots into site/img/gui/.
//
// The shots come from the GUI's browser dev mode, which serves the real Manage
// Window with the demo data in rusty-conduit-gui/src-tauri/ui/src/lib/mock.ts
// (documentation-only addresses). No real config, vault, or host is touched.
//
//   1. cd rusty-conduit-gui/src-tauri/ui && npm run dev        # leave running
//   2. npm i --prefix /tmp/rcs-pw playwright-core                # once
//   3. NODE_PATH=/tmp/rcs-pw/node_modules node scripts/site-gui-screenshots.cjs
//
// Needs Google Chrome installed. Writes gui-<shot>-<dark|light>.webp.
const { chromium } = require("playwright-core");
const fs = require("fs");
const path = require("path");

const URL = process.env.GUI_URL || "http://localhost:5173/";
const OUT = process.argv[2] || path.join(__dirname, "..", "site", "img", "gui");

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch({ channel: "chrome", headless: true });
  const converter = await browser.newPage();

  async function save(page, name) {
    await page.waitForTimeout(550);
    const png = await page.screenshot();
    const webp = await converter.evaluate(async (b64) => {
      const img = new Image();
      img.src = "data:image/png;base64," + b64;
      await img.decode();
      const c = document.createElement("canvas");
      c.width = img.width;
      c.height = img.height;
      c.getContext("2d").drawImage(img, 0, 0);
      return c.toDataURL("image/webp", 0.88).split(",")[1];
    }, png.toString("base64"));
    fs.writeFileSync(path.join(OUT, name + ".webp"), Buffer.from(webp, "base64"));
    console.log("wrote", name + ".webp");
  }

  for (const scheme of ["dark", "light"]) {
    const page = await browser.newPage({
      viewport: { width: 1240, height: 780 },
      deviceScaleFactor: 2,
      colorScheme: scheme,
    });
    page.on("pageerror", (e) => console.error("page error:", e.message));
    await page.goto(URL, { waitUntil: "networkidle" });

    // Wait for Work proxy to load.
    await page.getByText("www.shop.example").waitFor();

    // 1. Auto Switch routing pipeline, inline hit bars, and structured logs preview.
    await save(page, `gui-routing-${scheme}`);

    // 2. Network Overview & Live Traffic Topology.
    await page.getByRole("button", { name: /Overview & Topology/ }).click();
    await page.getByText("Live Traffic Topology").waitFor();
    await save(page, `gui-topology-${scheme}`);

    // 3. New Proxy wizard, Auto Switch picked.
    await page.getByRole("button", { name: /New Proxy/ }).first().click();
    await page.getByText("Auto Switch", { exact: true }).last().click();
    await save(page, `gui-wizard-${scheme}`);
    await page.getByRole("button", { name: "Cancel" }).click();

    // 4. Tunnel with a jump host added (not saved).
    await page.getByRole("button", { name: /^Staging bastion/ }).first().click();
    await page.getByText("+ Add jump").click();
    const inputs = page.locator("main input:visible");
    await inputs.nth(0).fill("198.51.100.5");
    await inputs.nth(2).fill("demo");
    await inputs.nth(3).fill("Jump host");
    await page.locator(".route-list").getByText("Staging bastion", { exact: true }).click();
    await save(page, `gui-tunnel-${scheme}`);
    await page.getByRole("button", { name: "Discard" }).click();

    // 5. Tunnel Port Forwards directional schematics (-L, upstream-only, -R).
    await page.getByRole("tab", { name: /Ports/ }).click();
    await page.getByText("Staging Postgres").waitFor();
    await save(page, `gui-ports-${scheme}`);

    // 6. Vault: SSH keys and MITM CAs with expiry progress bar.
    await page.getByRole("button", { name: "Vault", exact: true }).click();
    await save(page, `gui-vault-${scheme}`);

    // 7. Filter tab of a running Proxy: Shield summary + HaGeZi Multi cumulative cards, then Recently blocked.
    await page.getByRole("button", { name: /^Direct/ }).first().click();
    await page.getByRole("tab", { name: /Filter/ }).click();
    await page.getByText("HaGeZi Multi").waitFor();
    await page.locator("main").first().evaluate((el) => { el.scrollTop = 148; });
    await save(page, `gui-blocklists-${scheme}`);
    await page.getByText("Recently blocked").evaluate((el) => el.scrollIntoView({ block: "start" }));
    await save(page, `gui-blocked-${scheme}`);

    await page.close();
  }
  await browser.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
