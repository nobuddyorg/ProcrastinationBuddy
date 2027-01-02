import AxeBuilder from "@axe-core/playwright";
import { expect, Page } from "@playwright/test";
import { buddyTest } from "./procrastination-fixture";

// WCAG 2.2 AA
const WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

const expectNoViolations = async (page: Page) => {
  const { violations } = await new AxeBuilder({ page })
    .withTags(WCAG_TAGS)
    .analyze();
  expect(
    violations.map(
      ({ id, help, nodes }) =>
        `${id}: ${help} (${nodes.map((node) => node.target.join(" ")).join(", ")})`,
    ),
  ).toEqual([]);
};

for (const colorScheme of ["light", "dark"] as const) {
  buddyTest.describe(`Accessibility, ${colorScheme}`, () => {
    buddyTest.use({ colorScheme });

    buddyTest("the page and both dialogs", async ({ on, page }) => {
      await page.goto("http://localhost:8501");
      await on(page).main.do.generateTask();
      await expect(on(page).main.locators.tasks).not.toHaveCount(0);
      await expectNoViolations(page);

      await on(page).main.do.openInfo();
      // Both pictures, so the dialog is complete.
      await expect(on(page).modal.info().getByRole("img")).toHaveCount(2);
      await expectNoViolations(page);
      await on(page).modal.info.do.close();
      await expect(on(page).modal.info()).toBeHidden();

      await on(page).main.do.openSettings();
      await expect(
        on(page).modal.settings().getByRole("button", { name: "Save" }),
      ).toBeVisible();
      await expectNoViolations(page);
    });
  });
}
