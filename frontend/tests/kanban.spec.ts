import { expect, test } from "@playwright/test";
import { resetBoard, signIn } from "./helpers";

test.beforeEach(async ({ page }) => {
  await signIn(page);
  await resetBoard(page);
  await page.goto("/");
});

test("loads the kanban board", async ({ page }) => {
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("adds a card to a column", async ({ page }) => {
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill("Playwright card");
  await firstColumn.getByPlaceholder("Details").fill("Added via e2e.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText("Playwright card")).toBeVisible();
});

test("moves a card between columns", async ({ page }) => {
  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-review");
  const cardBox = await card.boundingBox();
  const columnBox = await targetColumn.boundingBox();
  if (!cardBox || !columnBox) {
    throw new Error("Unable to resolve drag coordinates.");
  }

  // Grab the card near its top so the pointer stays within the viewport even when
  // the card is tall (details wrap in the narrow columns).
  await page.mouse.move(cardBox.x + cardBox.width / 2, cardBox.y + 16);
  await page.mouse.down();
  await page.mouse.move(
    columnBox.x + columnBox.width / 2,
    columnBox.y + 120,
    { steps: 12 }
  );
  await page.mouse.up();
  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});

test("persists changes across a reload", async ({ page }) => {
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill("Persisted card");

  const [response] = await Promise.all([
    page.waitForResponse(
      (r) => r.url().endsWith("/api/board") && r.request().method() === "PUT"
    ),
    firstColumn.getByRole("button", { name: /add card/i }).click(),
  ]);
  expect(response.ok()).toBeTruthy();

  await page.reload();
  await expect(page.getByText("Persisted card")).toBeVisible();
});
