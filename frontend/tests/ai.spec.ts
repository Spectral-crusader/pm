import { expect, test } from "@playwright/test";
import { resetBoard, signIn } from "./helpers";

test.beforeEach(async ({ page }) => {
  await signIn(page);
  await resetBoard(page);
  await page.goto("/");
});

test("the assistant adds a card and the board refreshes without reload", async ({
  page,
}) => {
  const title = "E2E Verify Card";
  await page
    .getByLabel("Message the assistant")
    .fill(`Add a card titled ${title} to the Backlog column`);
  await page.getByRole("button", { name: /send/i }).click();

  // The board (inside <main>, not the sidebar) updates automatically, no reload.
  await expect(page.locator("main").getByText(title)).toBeVisible({
    timeout: 30_000,
  });
});
