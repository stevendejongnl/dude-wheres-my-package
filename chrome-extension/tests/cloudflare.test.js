import { describe, expect, it } from "vitest";
import { waitForChallenge } from "../lib/cloudflare.js";

async function run(solved) {
  const alerts = [];
  const result = await waitForChallenge({
    waitForSolve: async () => solved,
    alert: () => alerts.push("alert"),
  });
  return { result, alerts };
}

describe("waitForChallenge", () => {
  it("stays silent when the challenge clears", async () => {
    expect(await run(true)).toEqual({ result: true, alerts: [] });
  });

  it("alerts when the challenge does not clear", async () => {
    expect(await run(false)).toEqual({ result: false, alerts: ["alert"] });
  });
});
