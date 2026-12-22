/**
 * Wait for a Cloudflare challenge to clear and alert only when it does not.
 * Most challenges clear by themselves within seconds, so alerting on
 * detection is a false alarm.
 */
export async function waitForChallenge({ waitForSolve, alert }) {
  const solved = await waitForSolve();
  if (!solved) alert();
  return solved;
}
