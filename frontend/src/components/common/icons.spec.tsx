import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { ICON_NAMES, Icon } from "./icons";

const EMOJI_RE =
  /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}\u{2B00}-\u{2BFF}\u{FE0F}\u{200D}\u{20E3}]/u;

describe("Icon set", () => {
  for (const name of ICON_NAMES) {
    it(`${name} renders an inline svg with no emoji`, () => {
      const html = renderToStaticMarkup(<Icon name={name} />);
      expect(html).toContain("<svg");
      expect(html).toContain('stroke="currentColor"');
      expect(html).toContain(`icon-${name}`);
      expect(html).not.toMatch(EMOJI_RE);
    });
  }

  it("respects the size prop", () => {
    const html = renderToStaticMarkup(<Icon name="help" size={24} />);
    expect(html).toContain('width="24"');
    expect(html).toContain('height="24"');
  });
});
