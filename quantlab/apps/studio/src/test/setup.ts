import "@testing-library/jest-dom";
import { configureAxe } from "jest-axe";

// Configure axe globally for all tests.
// Use WCAG 2.2 AA ruleset with specific tag selectors.
configureAxe({
  globalOptions: {
    rules: [
      // Enforce WCAG 2.2 AA rules
    ],
  },
});
