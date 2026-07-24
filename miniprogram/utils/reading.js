function parseReading(text, labels) {
  const result = {};
  const escaped = labels.join("|");
  const pattern = new RegExp(
    `(${escaped})[：:]\\s*([\\s\\S]*?)(?=(?:${escaped})[：:]|$)`,
    "g"
  );
  let match;
  while ((match = pattern.exec(text)) !== null) {
    result[match[1]] = match[2].trim();
  }
  return labels.map((label) => ({
    label,
    content: result[label] || "本次解读未给出明确提示。"
  }));
}

module.exports = {
  parseReading
};
