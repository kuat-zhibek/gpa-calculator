// Appsmith JS Object "Gpa" (Assignment #06 low-code version).
// Widgets: inpName, inpCredits, inpPercent (Input, Single-line text), selScale (Select: kbtu / us),
// btnAdd (onClick: Gpa.add()), btnReset (onClick: Gpa.reset()),
// txtResult, txtGpa, tblCourses (Table data: {{Gpa.courses()}}).
export default {
  sample: [
    { name: "Calculus", credits: 5, percent: 96 },
    { name: "History", credits: 3, percent: 72 },
  ],
  scales: {
    kbtu: { label: "KBTU 4.0 scale", bands: [[95, 4.0], [90, 3.67], [85, 3.33], [80, 3.0], [75, 2.67], [70, 2.33], [65, 2.0], [60, 1.67], [55, 1.33], [50, 1.0], [0, 0.0]] },
    us: { label: "US 4.0 scale", bands: [[90, 4.0], [80, 3.0], [70, 2.0], [60, 1.0], [0, 0.0]] },
  },

  courses () {
    return appsmith.store.courses || this.sample;
  },

  points (percent, scale) {
    const band = this.scales[scale].bands.find((b) => percent >= b[0]);
    return band ? band[1] : 0;
  },

  gpaText (scale) {
    const list = this.courses();
    if (list.length === 0) return "No courses yet.";
    let total = 0, credits = 0;
    for (const c of list) { total += this.points(c.percent, scale) * c.credits; credits += c.credits; }
    return "GPA (" + this.scales[scale].label + "): " + Math.round((total / credits) * 100) / 100;
  },

  evaluate (courses, nameText, creditsText, percentText) {
    const name = String(nameText || "").trim();
    if (name.length < 1 || name.length > 40) return { code: "INVALID_NAME", message: "Error: course name must be 1-40 characters", courses };
    const c = String(creditsText || "").trim();
    const credits = /^[+-]?\d+$/.test(c) ? parseInt(c, 10) : 0;
    if (credits < 1 || credits > 30) return { code: "INVALID_CREDITS", message: "Error: credits must be between 1 and 30 (whole number), got " + creditsText, courses };
    const p = String(percentText || "").trim();
    const percent = p === "" ? -1 : Number(p);
    if (!(percent >= 0 && percent <= 100)) return { code: "INVALID_PERCENT", message: "Error: percent must be a number between 0 and 100, got " + percentText, courses };
    if (courses.some((x) => x.name.trim().toLowerCase() === name.toLowerCase())) return { code: "DUPLICATE_COURSE", message: "Error: course already added: " + name, courses };
    return { code: "ADDED", message: "Added " + name, courses: courses.concat([{ name, credits, percent }]) };
  },

  async add () {
    const out = this.evaluate(this.courses(), inpName.text, inpCredits.text, inpPercent.text);
    await storeValue("courses", out.courses);
    await storeValue("result", out);
    return out;
  },

  async reset () {
    await storeValue("courses", this.sample);
    await storeValue("result", undefined);
  },
};
