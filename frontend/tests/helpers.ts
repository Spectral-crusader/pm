import { expect, type Page } from "@playwright/test";
import { initialData } from "../src/lib/kanban";

export const signIn = async (page: Page) => {
  await page.goto("/");
  await page.getByLabel("Username").fill("user");
  await page.getByLabel("Password").fill("password");
  await page.getByRole("button", { name: /sign in/i }).click();
  await expect(
    page.getByRole("heading", { name: "Kanban Studio" })
  ).toBeVisible();
};

// Restore the seed board so tests start from a known state (the board persists
// server-side across runs).
export const resetBoard = async (page: Page) => {
  const response = await page.request.put("/api/board", { data: initialData });
  expect(response.ok()).toBeTruthy();
};
