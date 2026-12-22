/**
 * PostNL login form (Auth0 universal login on login.postnl.nl).
 *
 * The functions below run inside the page through chrome.scripting, so they
 * must be self-contained: everything they need comes in as an argument.
 */
export const POSTNL_SELECTORS = {
  email: "input#username",
  password: "input#password",
  submit: "button[type='submit'][name='action'][data-action-button-primary='true']",
};

/** Returns "both", "email", "password-only" or null. */
export function detectPostNLForm(selectors) {
  const email = document.querySelector(selectors.email);
  const password = document.querySelector(selectors.password);
  if (email && password) return "both";
  if (email) return "email";
  if (password) return "password-only";
  return null;
}

/** Fill whichever fields are present and submit. */
export function fillPostNLForm(email, password, selectors) {
  const fill = (selector, value) => {
    const input = document.querySelector(selector);
    if (!input) return false;
    input.value = value;
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  };
  const hasEmail = fill(selectors.email, email);
  const hasPassword = fill(selectors.password, password);
  document.querySelector(selectors.submit)?.click();
  return { hasEmail, hasPassword };
}
