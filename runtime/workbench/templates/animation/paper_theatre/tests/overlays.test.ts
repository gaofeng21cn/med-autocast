import assert from "node:assert/strict";
import test from "node:test";
import { splitBalancedLines, wordBoundaries } from "../src/kit/overlays.ts";

test("wordBoundaries protects compound Chinese medical terms and ASCII tokens", () => {
  const line = "回家每天坚持自主盆底肌训练才是真正省钱管用的一线主力";
  const bounds = wordBoundaries(line);
  // "才是" (index 13..15) must never allow split between 才 (13) and 是 (14)
  assert.equal(bounds.has(14), false, "must not break inside 才是");
  const lines = splitBalancedLines(line, (s) => s.length * 38, 720, 820);
  assert.equal(lines.length, 2);
  for (const part of lines) {
    assert.equal(part.endsWith("才"), false, `bad break in: ${JSON.stringify(lines)}`);
  }
});

test("splitBalancedLines keeps 骨盆, 骨盆韧带, 维生素D and 抗组胺药 intact", () => {
  const samples = [
    "怀孕时身体分泌松弛素让骨盆韧带微微变软为分娩开路",
    "就算抽血查出特异性免疫球蛋白E加号也不盲戒",
    "每天规律吃抗组胺药并补充维生素D三随餐服用",
  ];
  for (const raw of samples) {
    const lines = splitBalancedLines(raw, (s) => s.length * 38, 620, 800);
    assert.equal(lines.length, 2, `expected 2 lines for ${raw}`);
    const joined = lines.join("\n");
    for (const term of ["骨盆韧带", "骨盆", "免疫球蛋白", "抗组胺药", "维生素D"]) {
      if (raw.includes(term)) {
        assert.equal(joined.includes(term), true, `${term} was split across lines: ${joined}`);
      }
    }
  }
});
