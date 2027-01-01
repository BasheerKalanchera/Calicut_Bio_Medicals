// The only formatting help has: bold and bullets (In-App Help Editor plan D6).
import { describe, expect, it } from "vitest";
import { render } from "@testing-library/react";
import HelpText from "./HelpText";

const draw = (text: string) => render(<HelpText text={text} />).container;

describe("HelpText", () => {
  it("draws two stars each side as bold", () => {
    const box = draw("Press **+ Add** and then **Save**.");
    expect([...box.querySelectorAll("strong")].map((b) => b.textContent)).toEqual(["+ Add", "Save"]);
    expect(box.textContent).toBe("Press + Add and then Save.");
  });

  it("draws lines starting with a dash as bullets, apart from the paragraph before", () => {
    const box = draw("Two ways:\n- the **first**\n- the second\n\nThat is all.");
    expect([...box.querySelectorAll("li")].map((li) => li.textContent)).toEqual(["the first", "the second"]);
    expect(box.querySelectorAll("p")).toHaveLength(2);
  });

  it("draws numbered steps with the typed numbers, bullets sitting under their step", () => {
    const box = draw("**Before**\n1. first\n2. second\n- a\n- b\n\n**After**\n5. fifth");
    const lists = [...box.querySelectorAll("ol")];
    expect(lists).toHaveLength(2);
    expect([...box.querySelectorAll("ol > li")].map((li) => li.getAttribute("value"))).toEqual(["1", "2", "5"]);
    expect([...lists[0].querySelectorAll("li li")].map((li) => li.textContent)).toEqual(["a", "b"]);
  });

  it("shows anything else as typed, and lets no web code through", () => {
    const text = '# A title <img src="x" onerror="alert(1)"> _word_';
    const box = draw(text);
    expect(box.querySelector("img")).toBeNull();
    expect(box.textContent).toBe(text);
  });
});
