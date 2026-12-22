import { afterEach, describe, expect, it } from "vitest";
import { detectPostNLForm, fillPostNLForm, POSTNL_SELECTORS } from "../lib/postnl-login.js";

// Fields as served by login.postnl.nl/u/login (December 2026).
const EMAIL = '<input id="username" name="username" type="text">';
const PASSWORD = '<input id="password" name="password" type="password">';
const BUTTONS =
  '<button type="button">show</button>' +
  '<button type="submit" name="action" data-action-button-primary="true">Inloggen</button>';

function render(...fields) {
  document.body.innerHTML = `<form><input type="hidden" name="state">${fields.join("")}${BUTTONS}</form>`;
  const submitted = [];
  document.querySelector("form").addEventListener("submit", (event) => {
    event.preventDefault();
    submitted.push(Object.fromEntries(new FormData(event.target)));
  });
  return submitted;
}

afterEach(() => {
  document.body.innerHTML = "";
});

describe("PostNL login form", () => {
  it("fills the email and the password, then submits", () => {
    const submitted = render(EMAIL, PASSWORD);

    expect(detectPostNLForm(POSTNL_SELECTORS)).toBe("both");
    expect(fillPostNLForm("me@example.com", "secret", POSTNL_SELECTORS)).toEqual({
      hasEmail: true,
      hasPassword: true,
    });
    expect(submitted).toEqual([{ state: "", username: "me@example.com", password: "secret" }]);
  });

  it("recognises a two-step form and a page without a form", () => {
    render(EMAIL);
    expect(detectPostNLForm(POSTNL_SELECTORS)).toBe("email");
    render(PASSWORD);
    expect(detectPostNLForm(POSTNL_SELECTORS)).toBe("password-only");
    document.body.innerHTML = "";
    expect(detectPostNLForm(POSTNL_SELECTORS)).toBeNull();
  });
});
